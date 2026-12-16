"""🐋 How big does a whale have to be to move the market? (read-only research, 2026-12-16)

Crypto profile (crypto9 cache):
  S. Spot whales: every taker order on Binance USDⓈ-M futures (data.binance.vision aggTrades, last WH_DAYS days, 9 coins).
     One order = all fills with the same millisecond timestamp and side. Size is measured in $ and relative to that
     market's typical minute volume (R = order $ / median $ per minute over the previous hour), so the threshold can be
     carried to Coinbase (whose minute volume is fetched at the end). After each order: the price move in its direction
     at +10 s / +60 s / +5 min (bps and in 1-min σ), how often it spiked ≥ 0.5σ, how often it reversed by 5 min, and
     - joined to Kalshi's 15-min windows - Kalshi's price for that side before vs 1 min after, how often that side won,
     and what following it at Kalshi's ask 1 min later returned after fees.
  K. Kalshi whales (crypto): every Kalshi trade of the last WH_KDAYS days, grouped into orders (same side, ≤1 s apart,
     ≤5 s span), same measurements on Kalshi's own price and the result.
Commodity profile: Kalshi whales from the cached per-minute big-money flow (no raw spot history for commodity perps)."""
import io, math, os, time, zipfile
from datetime import datetime, timedelta, timezone
import numpy as np, pandas as pd, requests, kalshi_whale as K
P = lambda *a: print(*a, flush=True)
fee = lambda a: np.ceil(np.round(7 * np.clip(a, .01, .99) * (1 - np.clip(a, .01, .99)), 6)) / 100
NDAYS, KDAYS = int(os.getenv("WH_DAYS", 4)), int(os.getenv("WH_KDAYS", 4))
T0 = time.time()

# ---------------- Kalshi minute quotes (for the joins) ----------------
kd = pd.concat([K.kcols(K.load_k(m)) for m in K.COMMS], ignore_index=True)
for c in ("ts", "mid", "bid", "ask", "up", "cl", "bf"):
    kd[c] = pd.to_numeric(kd[c], errors="coerce") if c in kd else np.nan
kd = kd.dropna(subset=["ts", "mid", "bid", "ask", "up", "cl"]); kd["c"] = kd.ticker.map(K.comm_of)
KQ = {}
for (c, cl), g in kd.sort_values("ts").groupby(["c", "cl"]):
    KQ[(c, int(cl))] = (g.ts.to_numpy(float), g.mid.to_numpy(float), g.bid.to_numpy(float), g.ask.to_numpy(float), int(g.up.iloc[-1]))
P(f"{K.PROFILE}: Kalshi quotes for {len(KQ):,} windows · {time.time() - T0:.0f}s")


def kjoin(c, t, side, lag=60):
    """Kalshi for this side: prob before (last minute quote ≤ t), after (first quote ≥ t+lag), ask after, won?"""
    cl = int(math.ceil(t / 900) * 900); q = KQ.get((c, cl))
    if q is None: return None
    ts, mid, bid, ask, up = q; tl = (cl - t) / 60
    if not (2 <= tl <= 13): return None
    i = np.searchsorted(ts, t, "right") - 1; j = np.searchsorted(ts, t + lag, "left")
    if i < 0 or j >= len(ts): return None
    pb = mid[i] if side > 0 else 1 - mid[i]; pa = mid[j] if side > 0 else 1 - mid[j]; a = ask[j] if side > 0 else 1 - bid[j]
    if not (0.02 <= a <= 0.98): return None
    return pb, pa, a, float((up == 1) == (side > 0)), tl


def kstats(rows):
    if not rows: return ""
    R = np.array(rows); pb, pa, a, w = R[:, 0], R[:, 1], R[:, 2], R[:, 3]; co = a + fee(a)
    return (f"Kalshi {pb.mean() * 100:4.1f}¢→{pa.mean() * 100:4.1f}¢ ({(pa - pb).mean() * 100:+.1f}) · won {w.mean():5.1%} · "
            f"follow @ask {a.mean() * 100:.0f}¢ {(w - co).sum() / co.sum():+6.1%}/$ (n {len(R)})")


# ================= S. spot whales (Binance futures aggTrades) =================
SPOT_MV = {}
PART = os.getenv("WH_PART", "SK")
if K.CRYPTO and "S" in PART:
    days = [(datetime.now(timezone.utc).date() - timedelta(d)).isoformat() for d in range(1, NDAYS + 1)]
    RB = [(0.25, 0.5), (0.5, 1), (1, 2), (2, 5), (5, 10), (10, 25), (25, 1e9)]
    ALL = []
    for c in K.COMMS:
        for day in days:
            u = f"https://data.binance.vision/data/futures/um/daily/aggTrades/{c}USDT/{c}USDT-aggTrades-{day}.zip"
            d = None
            for _ in range(3):
                try:
                    r = requests.get(u, timeout=300)
                    if r.status_code == 404: break
                    z = zipfile.ZipFile(io.BytesIO(r.content)); f = z.open(z.namelist()[0]); head = f.peek(16)[:16] if hasattr(f, "peek") else b""
                    f = z.open(z.namelist()[0])
                    d = pd.read_csv(f, header=0 if head[:3].isalpha() else None, usecols=[1, 2, 5, 6])
                    d.columns = ["p", "q", "t", "bm"]; break
                except Exception as e: P(f"  {c} {day}: {e}"); time.sleep(3)
            if d is None or not len(d): P(f"  {c} {day}: no file"); continue
            d["t"] = pd.to_numeric(d.t); d["p"] = pd.to_numeric(d.p); d["q"] = pd.to_numeric(d.q)
            if d.t.max() > 1e14: d["t"] = d.t / 1000                        # µs → ms
            d["bm"] = d.bm.astype(str).str.lower().eq("true"); d["usd"] = d.p * d.q; d["sd"] = np.where(d.bm, -1, 1)
            T = d.t.to_numpy(float); Pr = d.p.to_numpy(float)
            mn = (d.t // 60000).astype(np.int64); mv = d.groupby(mn).usd.sum()
            mvm = mv.rolling(60, min_periods=20).median().shift(1)
            lp = d.groupby(mn).p.last(); sg = np.log(lp).diff().rolling(60, min_periods=20).std().shift(1)
            o = d.groupby(["t", "sd"], sort=False).agg(usd=("usd", "sum"), n=("usd", "size")).reset_index()
            o["min"] = (o.t // 60000).astype(np.int64); o["mv"] = o["min"].map(mvm); o["sg"] = o["min"].map(sg)
            o = o.dropna(subset=["mv", "sg"]); o = o[(o.usd >= 0.25 * o.mv) & (o.sg > 0)]
            if not len(o): continue
            t = o.t.to_numpy(float); i0 = np.searchsorted(T, t, "left") - 1; ok = i0 >= 0; o = o[ok]; t = t[ok]; i0 = i0[ok]
            p0 = Pr[i0]
            for h in (10, 60, 300):
                ih = np.searchsorted(T, t + h * 1000, "right") - 1; o[f"m{h}"] = np.log(Pr[ih] / p0) * o.sd.to_numpy() * 1e4
            o["s60"] = o.m60 / 1e4 / o.sg; o["s300"] = o.m300 / 1e4 / o.sg; o["c"] = c; o["R"] = o.usd / o.mv
            ALL.append(o[["c", "t", "sd", "usd", "n", "mv", "sg", "R", "m10", "m60", "m300", "s60", "s300"]])
            SPOT_MV.setdefault(c, []).append(float(mv.median()))
            P(f"  {c} {day}: {len(d):,} prints · {len(o):,} orders ≥ 0.25× minute volume · median minute ${mv.median():,.0f} · {time.time() - T0:.0f}s")
            del d
    W = pd.concat(ALL, ignore_index=True) if ALL else pd.DataFrame()
    if len(W):
        P(f"\n════ S · spot whales · {len(W):,} orders · {W.c.nunique()} coins · {NDAYS} days (Binance futures; R = order ÷ typical minute volume)")
        P("  size R          orders/day/coin   move in its direction: +10s   +60s    +5min  | ≥0.5σ by 60s | reversed by 5m | Kalshi (2-13 min left, quote 1 min later)")
        for lo, hi in RB:
            G = W[(W.R >= lo) & (W.R < hi)]
            if len(G) < 20: continue
            kj = [x for x in (kjoin(r.c, r.t / 1000, r.sd) for r in G.itertuples()) if x]
            P(f"  R {lo:>4}-{hi if hi < 1e8 else '∞':<4} n={len(G):7,d} {len(G) / NDAYS / W.c.nunique():8.1f}/day    "
              f"{G.m10.mean():+6.1f}bp {G.m60.mean():+6.1f}bp {G.m300.mean():+6.1f}bp ({G.s60.mean():+.2f}σ/{G.s300.mean():+.2f}σ) | "
              f"{(G.s60 >= 0.5).mean():5.1%} | {((G.m300 < 0) & (G.m60 > 0)).mean() / max((G.m60 > 0).mean(), 1e-9):5.1%} | {kstats(kj)}")
        P("\n  by coin (R ≥ 5): orders/day · +60s move · Kalshi follow")
        for c, G in W[W.R >= 5].groupby("c"):
            kj = [x for x in (kjoin(r.c, r.t / 1000, r.sd) for r in G.itertuples()) if x]
            P(f"    {c:5s} n={len(G):5d} {len(G) / NDAYS:6.1f}/day · median ${G.usd.median():,.0f} · +60s {G.m60.mean():+.1f}bp ({G.s60.mean():+.2f}σ) · {kstats(kj)}")
        P("\n  Kalshi reaction by when it hit (R ≥ 5):")
        G = W[W.R >= 5]; kj = [x for x in (kjoin(r.c, r.t / 1000, r.sd) for r in G.itertuples()) if x]
        for lo, hi in ((10, 13.01), (6, 10), (2, 6)):
            P(f"    {lo:>4}-{hi:<5} min left: {kstats([x for x in kj if lo <= x[4] < hi])}")
        P("\n  half check (R ≥ 5, older vs newer days):")
        mid_t = W.t.median()
        for nm, G in (("older", W[(W.R >= 5) & (W.t < mid_t)]), ("newer", W[(W.R >= 5) & (W.t >= mid_t)])):
            kj = [x for x in (kjoin(r.c, r.t / 1000, r.sd) for r in G.itertuples()) if x]
            P(f"    {nm}: +60s {G.m60.mean():+.1f}bp ({G.s60.mean():+.2f}σ) · {kstats(kj)}")
    # carry R to Coinbase $: Coinbase's typical minute volume now
    P("\n  Coinbase equivalent of R (typical $ per minute, last 5 h):")
    CB = {}
    for c in K.COMMS:
        try:
            j = requests.get(f"https://api.exchange.coinbase.com/products/{c}-USD/candles", params=dict(granularity=60), timeout=15).json()
            v = np.array([x[4] * x[5] for x in j]) if isinstance(j, list) and j else None
            if v is not None and len(v): CB[c] = float(np.median(v))
        except Exception as e: P(f"    {c}: {e}")
        if c in CB:
            P(f"    {c:5s} Coinbase ${CB[c]:>10,.0f}/min (Binance fut ${np.median(SPOT_MV.get(c, [np.nan])):>12,.0f}/min) → R 5 = ${5 * CB[c]:>10,.0f} · R 10 = ${10 * CB[c]:>10,.0f} · R 25 = ${25 * CB[c]:>10,.0f}")

# ================= K. Kalshi whales =================
KB = [(100, 250), (250, 500), (500, 1000), (1000, 2000), (2000, 5000), (5000, 1e9)]


def kreport(O, title):
    P(f"\n════ {title} · {len(O):,} orders")
    P("  order $         orders/day   Kalshi for its side: before → +1 min → +3 min | won | follow at the ask 1 min later")
    nd = max((O.t.max() - O.t.min()) / 86400, 1)
    for lo, hi in KB:
        G = O[(O.usd >= lo) & (O.usd < hi)]
        if len(G) < 15: continue
        r1 = [x for x in (kjoin(r.c, r.t, r.sd, 60) for r in G.itertuples()) if x]
        r3 = [x for x in (kjoin(r.c, r.t, r.sd, 180) for r in G.itertuples()) if x]
        m3 = (np.array(r3)[:, 1] - np.array(r3)[:, 0]).mean() * 100 if r3 else float("nan")
        P(f"  ${lo:>5,.0f}-{('$' + format(hi, ',.0f')) if hi < 1e8 else '+':<7} {len(G) / nd:7.1f}/day   +3min {m3:+.1f}¢ · {kstats(r1)}")
        if lo >= 1000 and r1:
            pr = np.array(r1); fav = pr[:, 0] >= 0.5
            dd = np.array([datetime.fromtimestamp(r.t, timezone.utc).date().isoformat() for r in G.itertuples() if kjoin(r.c, r.t, r.sd, 60)])
            for day in sorted(set(dd)):
                m_ = (dd == day) & fav
                if m_.sum() >= 10: P(f"      {day} with favourite: {kstats(pr[m_].tolist())}")
            if fav.sum() >= 10 and (~fav).sum() >= 10:
                P(f"      with Kalshi's favourite: {kstats(pr[fav].tolist())}")
                P(f"      against it            : {kstats(pr[~fav].tolist())}")


if K.CRYPTO and "K" in PART:
    rows = []; since = time.time() - KDAYS * 86400
    for m_ in K.COMMS:
        c = m_; ws = K.settled_windows(m_, since)
        for w in ws:
            t1 = K.ts_of(w["close_time"]); tr = sorted(K.ticker_trades(w["ticker"], t1 - 900, t1))
            cur = None
            for ts, _, _, sd, yp, n, usd in tr:
                if cur and cur[1] == sd and ts - cur[3] <= 1 and ts - cur[0] <= 5: cur[2] += usd; cur[3] = ts; continue
                if cur: rows.append((c, cur[0], cur[1], cur[2]))
                cur = [ts, sd, usd, ts]
            if cur: rows.append((c, cur[0], cur[1], cur[2]))
        P(f"  Kalshi {c}: {len(ws)} windows · {time.time() - T0:.0f}s")
    O = pd.DataFrame(rows, columns=["c", "t", "sd", "usd"])
    if len(O): kreport(O, f"K · Kalshi crypto whales · last {KDAYS} days (orders = same-side fills ≤1 s apart)")
elif not K.CRYPTO:
    X = kd[kd.bf.abs() > 0].copy(); X["sd"] = np.sign(X.bf); X["usd"] = X.bf.abs(); X["t"] = X.ts - 60     # flow inside the minute ending at ts
    kreport(X[["c", "t", "sd", "usd"]], "K · Kalshi commodity big-money flow per minute (trades ≥ $100, summed by side within the minute)")
P(f"\nWHALES DONE · {time.time() - T0:.0f}s")
