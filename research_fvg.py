"""Fair value gaps, wick closes and candle trends vs the 15-min close, over the full Kalshi history (2026-12-15).

Candles: Binance USDⓈ-M futures 1-min klines (data.binance.vision, public) → also built into 5-min and 15-min candles.
Only candles that had CLOSED before each Kalshi minute are used (no peeking).
Signals (UP direction, +1 bullish / −1 bearish / 0 none), per timeframe tf ∈ 1m, 5m, 15m:
  fvg_tf    newest fair value gap formed in the last 6 candles: bullish (low[i] > high[i-2]) / bearish (high[i] < low[i-2])
  infvg_tf  price inside an unfilled gap formed in the last 12 candles: in a bearish gap = −1 (resistance overhead), bullish = +1
  wick_tf   last closed candle: long upper wick (≥ 55 % of range) closing in the lower half = −1 (bearish rejection); mirror = +1
  run_tf    last 3 closed candles all green = +1 / all red = −1
  ema_tf    close above / below its 20-candle EMA
Tests (model / choices fitted on the OLDER half of days, judged on the NEWER half; then the reverse):
  A. the favourite split by each signal agreeing / against: % right AND profit after fees (does Kalshi's price already have it?)
  B. forecast quality (log-loss): Kalshi price + time, + spot, + patterns
  C. buying where the pattern model beats the ask, by price band
  D. the Dell model's LAG calls (bot model DOWN ≥5¢ over the ask) split by bearish gap / bearish wick / red run"""
import io, json, math, os, time, zipfile
from concurrent.futures import ThreadPoolExecutor
import numpy as np, pandas as pd, requests
import kalshi_whale as K
import research_engine as RE
from sklearn.linear_model import LogisticRegression

t0 = time.time()
REV = os.getenv("FVG_REV") == "1"
SYM = {c: f"{c}USDT" for c in ("BTC", "ETH", "SOL", "XRP", "DOGE", "BNB", "HYPE", "ZEC", "NEAR")}
F = RE.build(); F = F[(F.tl >= 2) & (F.tl <= 10)].copy(); F["ts"] = F.ts.astype(float)
print(f"{K.PROFILE}: {len(F):,} Kalshi minutes · {F.ticker.nunique():,} windows · {F.c.nunique()} coins · {time.time() - t0:.0f}s", flush=True)

def one(c, day):
    u = f"https://data.binance.vision/data/futures/um/daily/klines/{SYM[c]}/1m/{SYM[c]}-1m-{day}.zip"
    for _ in range(3):
        try:
            r = requests.get(u, timeout=40)
            if r.status_code == 404: return None
            z = zipfile.ZipFile(io.BytesIO(r.content)); d = pd.read_csv(z.open(z.namelist()[0]), header=None)
            if not str(d.iloc[0, 0]).isdigit(): d = d.iloc[1:]
            d = d.iloc[:, :5].astype(float); d.columns = ["t", "o", "h", "l", "c"]
            d["t"] = np.where(d.t > 1e14, d.t / 1e6, np.where(d.t > 1e11, d.t / 1e3, d.t)); d["coin"] = c; return d
        except Exception: time.sleep(2)
    return None
days = pd.date_range(pd.to_datetime(F.ts.min() - 2 * 86400, unit="s").normalize(), pd.to_datetime(F.ts.max(), unit="s").normalize(), freq="D").strftime("%Y-%m-%d")
jobs = [(c, d) for c in sorted(F.c.unique()) if c in SYM for d in days]
with ThreadPoolExecutor(12) as ex: raw = [x for x in ex.map(lambda a: one(*a), jobs) if x is not None]
C1 = pd.concat(raw, ignore_index=True).drop_duplicates(["coin", "t"]).sort_values(["coin", "t"])
print(f"candles: {len(C1):,} 1-min from {len(raw)} of {len(jobs)} coin-days · {time.time() - t0:.0f}s", flush=True)

def signals(d, mins):
    """d: one coin's candles of `mins` minutes, sorted. Returns per-candle signals keyed by the time the candle CLOSED."""
    o, h, l, c = d.o.values, d.h.values, d.l.values, d.c.values; n = len(d)
    bull = np.r_[False, False, l[2:] > h[:-2]]; bear = np.r_[False, False, h[2:] < l[:-2]]
    fvg = np.zeros(n); last = 0; age = 99
    for i in range(n):
        if bull[i]: last, age = 1, 0
        elif bear[i]: last, age = -1, 0
        else: age += 1
        fvg[i] = last if age < 6 else 0
    # inside an unfilled gap formed in the last 12 candles (bearish gap: between high[i] and low[i-2]; filled once a high reaches its top)
    infvg = np.zeros(n); gaps = []
    for i in range(n):
        if bear[i]: gaps.append([i, h[i], l[i - 2], -1])
        if bull[i]: gaps.append([i, h[i - 2], l[i], 1])
        gaps = [g for g in gaps if i - g[0] <= 12 and not ((g[3] < 0 and h[i] >= g[2]) or (g[3] > 0 and l[i] <= g[1]))]
        inside = [g[3] for g in gaps if g[1] <= c[i] <= g[2] or (g[3] < 0 and c[i] < g[1] and c[i] > g[1] * 0.999) or (g[3] > 0 and c[i] > g[2] and c[i] < g[2] * 1.001)]
        infvg[i] = inside[-1] if inside else 0
    rng = np.maximum(h - l, 1e-12); uw = (h - np.maximum(o, c)) / rng; lw = (np.minimum(o, c) - l) / rng; pos = (c - l) / rng
    wick = np.where((uw >= .55) & (pos <= .5), -1, np.where((lw >= .55) & (pos >= .5), 1, 0))
    sg = np.sign(c - o); run = pd.Series(sg).rolling(3).sum().values; run = np.where(run == 3, 1, np.where(run == -3, -1, 0))
    ema = pd.Series(c).ewm(span=20, adjust=False).mean().values; em = np.sign(c - ema)
    tf = f"{mins}m"
    return pd.DataFrame({"coin": d.coin.values, "ts": d.t.values + mins * 60, f"fvg_{tf}": fvg, f"infvg_{tf}": infvg, f"wick_{tf}": wick,
                         f"run_{tf}": run, f"ema_{tf}": em})
SIG = []
for coin, d in C1.groupby("coin"):
    d = d.reset_index(drop=True); parts = [signals(d, 1)]
    for m in (5, 15):
        g = d.assign(b=(d.t // (m * 60)) * (m * 60)).groupby("b").agg(o=("o", "first"), h=("h", "max"), l=("l", "min"), c=("c", "last"), n=("o", "size"))
        g = g[g.n >= m - 1].reset_index().rename(columns={"b": "t"}); g["coin"] = coin; parts.append(signals(g, m))
    m = parts[0]
    for p in parts[1:]: m = pd.merge_asof(m.sort_values("ts"), p.drop(columns="coin").sort_values("ts"), on="ts", direction="backward")
    SIG.append(m)
SIG = pd.concat(SIG, ignore_index=True).sort_values("ts")
COLS = [c for c in SIG.columns if c not in ("coin", "ts")]
F = pd.merge_asof(F.sort_values("ts"), SIG.rename(columns={"coin": "c"}).sort_values("ts"), on="ts", by="c", tolerance=180, direction="backward")
F = F.dropna(subset=["fvg_1m", "wick_5m"]).copy(); F["res"] = F.up.astype(int)
dd = sorted(F.day.unique()); cut = dd[len(dd) // 2]; F["half"] = np.where(F.day < cut, "older", "newer")
FIT, TEST = ("newer", "older") if REV else ("older", "newer")
print(f"joined {len(F):,} minutes · {len(dd)} days · fit on {FIT} half, judged on {TEST} half · {time.time() - t0:.0f}s", flush=True)

print("\nA. favourite (60-96¢, first sample per window per 3-min band) when each signal AGREES vs is AGAINST it:")
F["fup"] = (F.mid >= .5).astype(int); F["fask"] = np.where(F.fup == 1, F.ask, 1 - F.bid); F["fwin"] = (F.res == F.fup).astype(int)
G = F[(F.fask >= .6) & (F.fask <= .96) & (F.tl >= 3) & (F.tl <= 9)].assign(tb=F.tl // 3).sort_values("ts").groupby(["ticker", "tb"]).head(1)
def row(d):
    if len(d) < 30: return f"n {len(d):5}  (too few)"
    pnl = np.where(d.fwin == 1, 1 - d.fask, -d.fask) - K.feev(d.fask); cost = d.fask + K.feev(d.fask)
    return f"n {len(d):5} · right {d.fwin.mean():5.1%} · ask {d.fask.mean() * 100:3.0f}¢ · {pnl.sum() / cost.sum():+5.1%}/$"
for col in COLS:
    s = np.where(G.fup == 1, G[col], -G[col])
    for h in ("older", "newer"):
        m = G.half == h
        print(f"  {col:<10} {h}:  agrees {row(G[m & (s > 0)])}  |  against {row(G[m & (s < 0)])}  |  none {row(G[m & (s == 0)])}", flush=True)
print("  (all, for reference)", " · ".join(f"{h} {row(G[G.half == h])}" for h in ("older", "newer")))

lg = lambda p: np.log(np.clip(p, .02, .98) / (1 - np.clip(p, .02, .98)))
def X(d, kind):
    late = (10 - d.tl) / 8; cols = [lg(d.mid), lg(d.mid) * late]
    if kind in ("spot", "pat"): cols += [np.clip(d.z, -6, 6), np.clip(d.r15.fillna(0), -6, 6), np.clip(d.r60.fillna(0), -6, 6), d.tr1, d.tr4]
    if kind == "pat": cols += [d[c] for c in COLS] + [d[c] * late for c in COLS if c.startswith(("fvg", "infvg", "wick"))]
    return np.nan_to_num(np.column_stack(cols), nan=0.0)
O, N = F[F.half == FIT], F[F.half == TEST]
ll = lambda p, y: -np.mean(y * np.log(np.clip(p, 1e-4, 1)) + (1 - y) * np.log(np.clip(1 - p, 1e-4, 1)))
M = {k: LogisticRegression(max_iter=4000).fit(X(O, k), O.res) for k in ("price", "spot", "pat")}
P = {k: M[k].predict_proba(X(N, k))[:, 1] for k in M}
print(f"\nB. forecast quality on the {TEST} half (log-loss, lower = better): Kalshi price as-is {ll(N.mid.clip(.01, .99).values, N.res.values):.4f} · "
      f"+ time {ll(P['price'], N.res.values):.4f} · + spot/trend {ll(P['spot'], N.res.values):.4f} · + FVG/wicks/runs {ll(P['pat'], N.res.values):.4f}")
print("   pattern weights: " + " · ".join(f"{c} {w:+.2f}" for c, w in zip(COLS, M["pat"].coef_[0][7:7 + len(COLS)])))

def trade(d, pu, e, lo, hi, tlr=(4, 8)):
    d = d.assign(pu=pu); d = d[(d.tl >= tlr[0]) & (d.tl <= tlr[1])]
    eu, ed = d.pu - d.ask, (1 - d.pu) - (1 - d.bid)
    d = d.assign(side=np.where(eu >= ed, 1, 0), edge=np.maximum(eu, ed)); d = d.assign(pask=np.where(d.side == 1, d.ask, 1 - d.bid))
    d = d[(d.edge >= e) & (d.pask >= lo) & (d.pask <= hi)].sort_values("ts").groupby("ticker").head(1)
    if len(d) < 20: return None
    w = (d.side == d.res); pnl = np.where(w, 1 - d.pask, -d.pask) - K.feev(d.pask); cost = d.pask + K.feev(d.pask)
    wk = pd.Series(pnl).groupby((d.day.values // 7)).sum() / pd.Series(cost.values).groupby((d.day.values // 7)).sum()
    return f"n {len(d):5} ({len(d) / max(N.day.nunique(), 1):5.1f}/day) · right {w.mean():5.1%} · ask {d.pask.mean() * 100:3.0f}¢ · {pnl.sum() / cost.sum():+5.1%}/$ · weeks " + " ".join(f"{v:+.0%}" for v in wk.values)
print(f"\nC. buy where the model beats the ask by ≥ edge, first per window, 4-8 min left, {TEST} half (PAT = with patterns, SPOT = without):")
for e in (0.02, 0.03, 0.05, 0.08):
    for lo, hi in ((0.30, 0.70), (0.40, 0.70), (0.70, 0.96), (0.80, 0.96)):
        for k in ("pat", "spot"):
            r = trade(N, P[k], e, lo, hi)
            if r: print(f"   {k.upper():<4} ≥{e * 100:.0f}¢ · {lo * 100:.0f}-{hi * 100:.0f}¢ · {r}", flush=True)

print("\nD. Dell-model LAG calls (bot model DOWN ≥5¢ over the ask, 4-8 min, 40-70¢) split by the patterns at that moment")
q = K.read_gz(f"{K.DATA}/pred_log.csv.gz", list(K.PRED_COLS))
for k in ("t", "t1", "tl", "up", "p", "px", "won"): q[k] = pd.to_numeric(q[k], errors="coerce")
q = q.dropna(subset=["p", "px", "up", "won", "tl"]); q = q[~q.st.astype(str).str.startswith(("holding", "flipped", "lock"))]
q = q[(q.up == 0) & (q.tl >= 4) & (q.tl <= 8) & (q.px >= .40) & (q.px <= .70) & ((1 - q.p) - q.px >= 0.05 - 1e-9)]
q = q.sort_values("t").groupby("tk").head(1).astype({"t": float}).rename(columns={"t": "ts"})
if len(q):
    m = pd.merge_asof(q.sort_values("ts"), SIG.rename(columns={"coin": "c"}).sort_values("ts"), on="ts", by="c", tolerance=180, direction="backward")
    m["pnl"] = np.where(m.won == 1, 1 - m.px, -m.px) - K.feev(m.px); m["cost"] = m.px + K.feev(m.px)
    f = lambda d: f"n {len(d):4} · right {d.won.mean():5.1%} · {d.pnl.sum() / max(d.cost.sum(), 1e-9):+6.1%}/$" if len(d) else "n    0"
    print(f"  all: {f(m.dropna(subset=['fvg_1m']))}")
    for col in COLS: print(f"  {col:<10} bearish (agrees with DOWN): {f(m[m[col] < 0])}  |  bullish (against): {f(m[m[col] > 0])}  |  none: {f(m[m[col] == 0])}")
print(f"FVG DONE · {time.time() - t0:.0f}s")
