"""Order-book depth vs the 15-min close, over the full Kalshi history the bots have (~2.5 months) (2026-12-14).

Book: Binance USDⓈ-M futures depth snapshots (data.binance.vision, public, every 30 s): notional resting within ±0.2 %,
±1 %, ±2 % ... of the price, bids (−) and asks (+). The live dashboard measures the same bands on Coinbase's full book
(Binance's live API is blocked in the US). Kalshi side: every minute of every window (research_engine.build()).

Book features (UP direction):
  i02, i1, i2   depth imbalance (bids − asks)/(bids + asks) within 0.2 %, 1 %, 2 %
  d1_5          change of i1 over the last 5 min;  pull_a/pull_b  % change of ask/bid depth within 1 % over 2 min
Tests, model fitted on the OLDER half of the days, judged on the NEWER half (never used for fitting):
  1. forecast quality (log-loss): Kalshi price alone · + time/spot · + order book
  2. buying the side the model prices ≥ edge over the ask: calls/day, % right, profit per $ after fees (BOOK vs BASE)
  3. the favourite split by book agreeing / against
Prints OBOOKJSON (weights + chosen rule) for the dashboard."""
import io, json, math, os, time, zipfile
from concurrent.futures import ThreadPoolExecutor
import numpy as np, pandas as pd, requests
import kalshi_whale as K
import research_engine as RE
from sklearn.linear_model import LogisticRegression

t0 = time.time()
SYM = {c: f"{c}USDT" for c in ("BTC", "ETH", "SOL", "XRP", "DOGE", "BNB", "HYPE", "ZEC", "NEAR")}
F = RE.build()
F = F[(F.tl >= 2) & (F.tl <= 10)].copy()
print(f"{K.PROFILE}: {len(F):,} Kalshi minutes · {F.ticker.nunique():,} windows · {F.c.nunique()} coins · "
      f"{time.strftime('%m-%d', time.gmtime(F.ts.min()))} → {time.strftime('%m-%d', time.gmtime(F.ts.max()))} · {time.time() - t0:.0f}s", flush=True)

def one(c, day):
    u = f"https://data.binance.vision/data/futures/um/daily/bookDepth/{SYM[c]}/{SYM[c]}-bookDepth-{day}.zip"
    for _ in range(3):
        try:
            r = requests.get(u, timeout=40)
            if r.status_code == 404: return None
            z = zipfile.ZipFile(io.BytesIO(r.content)); d = pd.read_csv(z.open(z.namelist()[0])); d["c"] = c; return d
        except Exception: time.sleep(2)
    return None
days = pd.date_range(pd.to_datetime(F.ts.min() - 86400, unit="s").normalize(), pd.to_datetime(F.ts.max(), unit="s").normalize(), freq="D").strftime("%Y-%m-%d")
jobs = [(c, d) for c in sorted(F.c.unique()) if c in SYM for d in days]
with ThreadPoolExecutor(12) as ex: raw = [x for x in ex.map(lambda a: one(*a), jobs) if x is not None]
B = pd.concat(raw, ignore_index=True)
print(f"book snapshots: {len(B):,} rows from {len(raw)} of {len(jobs)} coin-days · {time.time() - t0:.0f}s", flush=True)
B["ts"] = ((pd.to_datetime(B.timestamp) - pd.Timestamp("1970-01-01")) // pd.Timedelta("1s")).astype(float)   # unit-safe (pandas may parse to µs)
print(f"book time range {time.strftime('%m-%d %H:%M', time.gmtime(B.ts.min()))} → {time.strftime('%m-%d %H:%M', time.gmtime(B.ts.max()))} · Kalshi {time.strftime('%m-%d %H:%M', time.gmtime(F.ts.min()))} → {time.strftime('%m-%d %H:%M', time.gmtime(F.ts.max()))}", flush=True)
W = B.pivot_table(index=["c", "ts"], columns="percentage", values="notional", aggfunc="last").reset_index()
W.columns = [str(x) for x in W.columns]
def imb(lo, hi): return (W[lo] - W[hi]) / (W[lo] + W[hi])
W["i02"], W["i1"], W["i2"] = imb("-0.2", "0.2"), imb("-1.0", "1.0"), imb("-2.0", "2.0")
W = W.sort_values(["c", "ts"]).reset_index(drop=True)
g = W.groupby("c")
W["i1_5"] = W.i1 - g.i1.shift(10)                                         # 10 snapshots = 5 min
W["pull_a"] = W["1.0"] / g["1.0"].shift(4) - 1; W["pull_b"] = W["-1.0"] / g["-1.0"].shift(4) - 1   # 2 min
W = W[["c", "ts", "i02", "i1", "i2", "i1_5", "pull_a", "pull_b"]].replace([np.inf, -np.inf], np.nan)

F = F.sort_values("ts"); F["ts"] = F.ts.astype(float)
F = pd.merge_asof(F, W.sort_values("ts"), on="ts", by="c", tolerance=60, direction="backward")
print(f"matched book rows: {F.i1.notna().sum():,} of {len(F):,}", flush=True)
F = F.dropna(subset=["i1", "i02"]).copy()
F["res"] = F.up.astype(int)
dd = sorted(F.day.unique()); cut = dd[len(dd) // 2]
F["half"] = np.where(F.day < cut, "older", "newer")
O, N = F[F.half == "older"], F[F.half == "newer"]
if os.getenv("OB_REV") == "1": O, N = N, O; print("REVERSED: fit on the NEWER half, judged on the OLDER half", flush=True)
print(f"joined: {len(F):,} minutes · {F.ticker.nunique():,} windows · {len(dd)} days (older {sum(F.half == 'older'):,} / newer {sum(F.half == 'newer'):,})", flush=True)

lg = lambda p: np.log(np.clip(p, .02, .98) / (1 - np.clip(p, .02, .98)))
def X(d, kind):
    late = (10 - d.tl) / 8
    cols = [lg(d.mid), lg(d.mid) * late]
    if kind in ("spot", "book"): cols += [np.clip(d.z, -6, 6), np.clip(d.r15.fillna(0), -6, 6), np.clip(d.r60.fillna(0), -6, 6), d.tr1, d.tr4]
    if kind == "book": cols += [d.i02, d.i1, d.i2, d.i1_5.fillna(0), np.clip(d.pull_a.fillna(0), -1, 1), np.clip(d.pull_b.fillna(0), -1, 1),
                                d.i1 * late, d.i02 * late]
    return np.nan_to_num(np.column_stack(cols), nan=0.0)
NAMES = ["logit_mid", "logit_mid_late", "z", "r15", "r60", "tr1", "tr4", "i02", "i1", "i2", "i1_5", "pull_a", "pull_b", "i1_late", "i02_late"]
ll = lambda p, y: -np.mean(y * np.log(np.clip(p, 1e-4, 1)) + (1 - y) * np.log(np.clip(1 - p, 1e-4, 1)))
M = {}
for kind in ("price", "spot", "book"):
    M[kind] = LogisticRegression(max_iter=3000).fit(X(O, kind), O.res)
P = {k: M[k].predict_proba(X(N, k))[:, 1] for k in M}
print("\n1. forecast quality on the NEWER half (log-loss, lower = better):")
print(f"   Kalshi price as-is {ll(N.mid.clip(.01, .99).values, N.res.values):.4f} · Kalshi price + time {ll(P['price'], N.res.values):.4f} · "
      f"+ spot/trend {ll(P['spot'], N.res.values):.4f} · + ORDER BOOK {ll(P['book'], N.res.values):.4f}")
print("   book weights: " + " · ".join(f"{n} {w:+.2f}" for n, w in zip(NAMES[7:], M["book"].coef_[0][7:])))

def trade(d, pu, e, lo=0.0, hi=0.96, tlr=(2, 10), sides=(0, 1)):
    d = d.assign(pu=pu); d = d[(d.tl >= tlr[0]) & (d.tl <= tlr[1])]
    eu, ed = d.pu - d.ask, (1 - d.pu) - (1 - d.bid)
    side = np.where(eu >= ed, 1, 0); ask = np.where(side == 1, d.ask, 1 - d.bid); edge = np.maximum(eu, ed)
    d = d.assign(side=side, pask=ask, edge=edge)
    d = d[(d.edge >= e) & (d.pask >= lo) & (d.pask <= hi) & d.side.isin(sides)].sort_values("ts").groupby("ticker").head(1)
    if not len(d): return None
    win = (d.side == d.res).astype(int); cost = d.pask + K.feev(d.pask); pnl = np.where(win == 1, 1 - d.pask, -d.pask) - K.feev(d.pask)
    nd = max(d.day.nunique(), 1)
    wk = d.assign(pnl=pnl, cost=cost).groupby(d.day // 7).apply(lambda x: x.pnl.sum() / x.cost.sum(), include_groups=False)
    return dict(n=len(d), perday=len(d) / max(N.day.nunique(), 1), right=win.mean(), ask=d.pask.mean(), per=pnl.sum() / cost.sum(),
                weeks=" ".join(f"{v:+.0%}" for v in wk.values))
print("\n2. buy the side the model prices above the ask, first time per window, NEWER half only:")
rows = []
for e in (0.02, 0.03, 0.05, 0.08):
    for lo, hi, lab in ((0.0, 0.96, "any price"), (0.40, 0.70, "40-70¢"), (0.70, 0.96, "≥70¢"), (0.80, 0.96, "≥80¢")):
        for tlr in ((2, 10), (4, 8)):
            for kind in ("book", "spot", "price"):
                r = trade(N, P[kind], e, lo, hi, tlr)
                if r and r["n"] >= 20:
                    rows.append((kind, e, lab, tlr, r))
                    print(f"   {kind.upper():<5} edge ≥{e * 100:.0f}¢ · {lab:<9} · {tlr[0]}-{tlr[1]} min · n {r['n']:5} ({r['perday']:5.1f}/day) · right {r['right']:.1%} · "
                          f"ask {r['ask'] * 100:3.0f}¢ · {r['per']:+.1%}/$ · by week {r['weeks']}", flush=True)

print("\n3. favourite (60-96¢, first per window per 3-min band) split by the 1 % depth imbalance, both halves:")
F["fup"] = (F.mid >= .5).astype(int); F["fask"] = np.where(F.fup == 1, F.ask, 1 - F.bid)
F["fi1"] = np.where(F.fup == 1, F.i1, -F.i1); F["fi02"] = np.where(F.fup == 1, F.i02, -F.i02); F["fwin"] = (F.res == F.fup).astype(int)
G = F[(F.fask >= .6) & (F.fask <= .96)].assign(tb=(F.tl // 3)).sort_values("ts").groupby(["ticker", "tb"]).head(1)
def row(d):
    if not len(d): return "n     0"
    pnl = np.where(d.fwin == 1, 1 - d.fask, -d.fask) - K.feev(d.fask); cost = d.fask + K.feev(d.fask)
    return f"n {len(d):6} · right {d.fwin.mean():5.1%} · ask {d.fask.mean() * 100:3.0f}¢ · {pnl.sum() / cost.sum():+5.1%}/$"
for nm, col, th in (("1 % depth", "fi1", 0.10), ("0.2 % depth", "fi02", 0.15)):
    for h in ("older", "newer"):
        x = G[G.half == h]
        print(f"   {nm:<11} {h}: backs favourite {row(x[x[col] > th])}  |  against {row(x[x[col] < -th])}")

# rule for the dashboard: best BOOK rule on the newer half with ≥ 8 calls/day that beats both BASE models at the same setting
best = None
for kind, e, lab, tlr, r in rows:
    if kind != "book" or r["perday"] < 8: continue
    alt = [x[4] for x in rows if x[0] != "book" and x[1:4] == (e, lab, tlr)]
    if r["per"] > 0 and all(r["per"] > a["per"] for a in alt) and (best is None or r["per"] * math.sqrt(r["n"]) > best[4]["per"] * math.sqrt(best[4]["n"])):
        best = (kind, e, lab, tlr, r)
r = trade(N, P["book"], 0.03, 0.80, 0.96, (4, 8)); rs = trade(N, P["spot"], 0.03, 0.80, 0.96, (4, 8))
print(f"\nRULE book ≥3¢ · ≥80¢ · 4-8 min: {r}\n     spot-only same rule: {rs}")
d = N.assign(pu=P["book"]); d = d[(d.tl >= 4) & (d.tl <= 8)]
eu, ed = d.pu - d.ask, (1 - d.pu) - (1 - d.bid); d = d.assign(side=np.where(eu >= ed, 1, 0), edge=np.maximum(eu, ed))
d = d.assign(pask=np.where(d.side == 1, d.ask, 1 - d.bid)); d = d[(d.edge >= .03) & (d.pask >= .8) & (d.pask <= .96)].sort_values("ts").groupby("ticker").head(1)
for c_, x in d.groupby("c"):
    w = (x.side == x.res); pnl = np.where(w, 1 - x.pask, -x.pask) - K.feev(x.pask)
    print(f"   {c_:<5} n {len(x):4} · right {w.mean():.1%} · {pnl.sum() / (x.pask + K.feev(x.pask)).sum():+.1%}/$ · UP calls {int(x.side.sum())} / DOWN {int((1 - x.side).sum())}")
print("\nBEST " + (f"edge ≥{best[1] * 100:.0f}¢ · {best[2]} · {best[3][0]}-{best[3][1]} min: {best[4]}" if best else "none: no book rule beat the price-only models with ≥8 calls/day"))
print("OBOOKJSON " + json.dumps(dict(names=NAMES, coef=[round(float(w), 5) for w in M["book"].coef_[0]], icept=round(float(M["book"].intercept_[0]), 5),
                                       best=dict(edge=best[1], band=best[2], tl=best[3], **{k: (round(v, 4) if isinstance(v, float) else v) for k, v in best[4].items()}) if best else None,
                                       days=len(dd))))
print(f"OBOOK DONE · {time.time() - t0:.0f}s")
