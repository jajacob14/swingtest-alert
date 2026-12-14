"""Does the Kalshi order book forecast the 15-min close beyond Kalshi's own price? (2026-12-14)

Data: ticks.csv.gz (every ~2 s per market: best YES bid/ask, size resting at each, Coinbase spot) and the window results
(from pred_log: every shown window graded at its close). Sampled once per minute with 2-10 min left.

Book features, all in the UP direction:
  imb    top-of-book size imbalance: YES-bid size / (YES-bid size + NO-bid size)   (>0.5 = more resting UP buyers)
  imb60  imb averaged over the last 60 s
  dm30/60/120  Kalshi mid change over 30/60/120 s (book momentum)
  ds60/180     Coinbase spot change over 60/180 s, in bp
  spr    spread
Tests (older half of days = fit / choose, newer half = unseen):
  A. how often the favourite wins by price band x minutes left, and split by each book signal agreeing / disagreeing
  B. logistic P(UP) from Kalshi mid + book features, fitted on the older half: calibration and buy-the-edge results on the newer
  C. the same model restricted to confident prices (favourite >= 70c)
  D. the tested LAG calls (bot model % vs ask) split by the book signals
Prints BOOKJSON with the fitted model so the dashboard can use it only if it holds up on the newer half."""
import json, os, time
import numpy as np, pandas as pd, kalshi_whale as K
from sklearn.linear_model import LogisticRegression

t0 = time.time()
T = K.read_gz(f"{K.DATA}/ticks.csv.gz", ["ts", "c", "tk", "yb", "ya", "qb", "qa", "spot"])
for k in ("ts", "yb", "ya", "qb", "qa", "spot"): T[k] = pd.to_numeric(T[k], errors="coerce")
T = T.dropna(subset=["ts", "yb", "ya"]).sort_values("ts")
T = T[(T.ya > T.yb) & (T.yb > 0) & (T.ya < 1)]
q = K.read_gz(f"{K.DATA}/pred_log.csv.gz", list(K.PRED_COLS))
for k in ("t", "t1", "tl", "up", "p", "mid", "px", "won"): q[k] = pd.to_numeric(q[k], errors="coerce")
g = q.dropna(subset=["won", "up", "t1"])
RES = pd.DataFrame({"res": (g.up == g.won).astype(int), "t1": g.t1, "tk": g.tk}).groupby("tk").first()
T = T[T.tk.isin(RES.index)]
print(f"{K.PROFILE}: {len(T):,} book ticks · {T.tk.nunique()} graded windows · {T.c.nunique()} markets · "
      f"{(T.ts.max() - T.ts.min()) / 86400:.1f} days ({time.strftime('%m-%d', time.gmtime(T.ts.min()))} → {time.strftime('%m-%d', time.gmtime(T.ts.max()))})", flush=True)
if T.tk.nunique() < 200: print("not enough book history yet"); print("BOOK DONE"); raise SystemExit

T["mid"] = (T.yb + T.ya) / 2; T["spr"] = T.ya - T.yb
T["imb"] = T.qb / (T.qb + T.qa).replace(0, np.nan)
T["dt"] = pd.to_datetime(T.ts, unit="s")
parts = []
for tk, d in T.groupby("tk", sort=False):
    d = d.set_index("dt"); d["imb60"] = d.imb.rolling("60s").mean(); parts.append(d.reset_index())
T = pd.concat(parts, ignore_index=True).sort_values("ts")

# one sample per window per minute, 2-10 min left
S = []
for tk, r in RES.iterrows():
    for tl in range(2, 11): S.append((tk, r.t1 - tl * 60, tl, r.res, r.t1))
S = pd.DataFrame(S, columns=["tk", "ts", "tl", "res", "t1"]).astype({"ts": float}).sort_values("ts")
def at(lag, cols):
    x = S[["tk", "ts"]].copy(); x["ts"] = x.ts - lag
    m = pd.merge_asof(x.sort_values("ts"), T[["tk", "ts"] + cols].sort_values("ts"), on="ts", by="tk", tolerance=12, direction="backward")
    m.index = x.sort_values("ts").index
    return m.reindex(x.index)[cols]
now_ = at(0, ["c", "yb", "ya", "mid", "spr", "imb", "imb60", "qb", "qa", "spot"])
S = pd.concat([S, now_], axis=1)
for lag in (30, 60, 120): S[f"m{lag}"] = at(lag, ["mid"])["mid"].values
for lag in (60, 180): S[f"s{lag}"] = at(lag, ["spot"])["spot"].values
S = S.dropna(subset=["yb", "ya", "imb", "m60"])
S["dm30"], S["dm60"], S["dm120"] = S.mid - S.m30, S.mid - S.m60, S.mid - S.m120
S["ds60"] = (S.spot / S.s60 - 1) * 1e4; S["ds180"] = (S.spot / S.s180 - 1) * 1e4
S["day"] = (S.t1 // 86400).astype(int)
days = sorted(S.day.unique()); cut = days[len(days) // 2]
S["half"] = np.where(S.day < cut, "older", "newer")
print(f"samples {len(S):,} · days {len(days)} · older half {sum(S.half == 'older'):,} / newer {sum(S.half == 'newer'):,} · {time.time() - t0:.0f}s", flush=True)

# favourite orientation
S["fup"] = (S.mid >= 0.5).astype(int)
S["fask"] = np.where(S.fup == 1, S.ya, 1 - S.yb)
S["fwin"] = (S.res == S.fup).astype(int)
sg = np.where(S.fup == 1, 1, -1)
S["f_imb"] = np.where(S.fup == 1, S.imb, 1 - S.imb); S["f_imb60"] = np.where(S.fup == 1, S.imb60, 1 - S.imb60)
S["f_dm60"] = S.dm60 * sg; S["f_ds60"] = S.ds60 * sg
S["pnl"] = np.where(S.fwin == 1, 1 - S.fask, -S.fask) - K.feev(S.fask)
S["cost"] = S.fask + K.feev(S.fask)
def row(d): return f"n {len(d):5} · right {d.fwin.mean():6.1%} · ask {d.fask.mean() * 100:4.0f}¢ · {d.pnl.sum() / max(d.cost.sum(), 1e-9):+6.1%}/$"

print("\nA. favourite at each price × minutes left (first sample per window per cell), both halves")
S["pb"] = pd.cut(S.fask, [0.5, 0.6, 0.7, 0.8, 0.9, 0.96], labels=["50-60", "60-70", "70-80", "80-90", "90-96"])
S["tb"] = pd.cut(S.tl, [1, 4, 7, 10], labels=["2-4", "5-7", "8-10"])
F = S.dropna(subset=["pb", "tb"]).sort_values("ts").groupby(["tk", "pb", "tb"], observed=True).head(1)
for (pb, tb), d in F.groupby(["pb", "tb"], observed=True):
    o, n = d[d.half == "older"], d[d.half == "newer"]
    if len(d) >= 60: print(f"  {pb}¢ · {tb} min left   older: {row(o)}   newer: {row(n)}")
print("\n   split by each book signal agreeing with the favourite (A=agrees, X=against), pooled 60-96¢:")
G = F[F.fask >= 0.6]
for nm, ok in (("top-of-book size  (imb > .55 / < .45)", (G.f_imb > .55, G.f_imb < .45)),
               ("size, 60 s average (imb60 > .55 / < .45)", (G.f_imb60 > .55, G.f_imb60 < .45)),
               ("Kalshi mid last 60 s (rising / falling)", (G.f_dm60 > 0.005, G.f_dm60 < -0.005)),
               ("Coinbase price last 60 s (with / against)", (G.f_ds60 > 1, G.f_ds60 < -1))):
    for h in ("older", "newer"):
        a, x = G[ok[0] & (G.half == h)], G[ok[1] & (G.half == h)]
        print(f"  {nm:<42} {h}:  A {row(a)}  |  X {row(x)}")

ONLY_D = os.getenv("BOOK_ONLY_D") == "1"
print("\nB. logistic P(UP) from Kalshi mid + book (fit older half, test newer half)")
lg = lambda p: np.log(np.clip(p, .02, .98) / (1 - np.clip(p, .02, .98)))
def feats(d):
    return np.nan_to_num(_feats(d), nan=0.0)
def _feats(d):
    return np.column_stack([lg(d.mid), d.imb.fillna(.5) - .5, d.imb60.fillna(.5) - .5, d.dm30 * 10, d.dm60 * 10, d.dm120 * 10,
                            np.tanh(d.ds60.fillna(0) / 10), np.tanh(d.ds180.fillna(0) / 20), d.spr * 10, lg(d.mid) * (10 - d.tl) / 10])
NAMES = ["logit_mid", "imb", "imb60", "dm30", "dm60", "dm120", "ds60", "ds180", "spr", "logit_mid_x_late"]
O, N = S[S.half == "older"], S[S.half == "newer"]
lr = LogisticRegression(max_iter=2000).fit(feats(O), O.res)
base = LogisticRegression(max_iter=2000).fit(feats(O)[:, [0, 9]], O.res)
pu, pb_ = lr.predict_proba(feats(N))[:, 1], base.predict_proba(feats(N)[:, [0, 9]])[:, 1]
ll = lambda p, y: -np.mean(y * np.log(np.clip(p, 1e-4, 1)) + (1 - y) * np.log(np.clip(1 - p, 1e-4, 1)))
print(f"  newer-half log-loss: Kalshi mid alone {ll(N.mid.clip(.01, .99).values, N.res.values):.4f} · mid+time {ll(pb_, N.res.values):.4f} · "
      f"mid+time+book {ll(pu, N.res.values):.4f}  (lower = better forecast)")
print("  weights:", " · ".join(f"{n} {w:+.2f}" for n, w in zip(NAMES, lr.coef_[0])))
N = N.assign(pu=pu)
for lo, hi in ((.0, .1), (.1, .3), (.3, .5), (.5, .7), (.7, .9), (.9, 1.0)):
    d = N[(N.pu >= lo) & (N.pu < hi)]
    if len(d): print(f"  model says UP {lo:.0%}-{hi:.0%}: n {len(d):5} · actually UP {d.res.mean():.1%} · Kalshi mid {d.mid.mean():.1%}")

def trade(d, e, minp=0.0, maxp=0.96, tlr=(2, 10)):
    d = d[(d.tl >= tlr[0]) & (d.tl <= tlr[1])].copy()
    d["eu"], d["ed"] = d.pu - d.ya, (1 - d.pu) - (1 - d.yb)
    d["side"] = np.where(d.eu >= d.ed, 1, 0); d["ask"] = np.where(d.side == 1, d.ya, 1 - d.yb); d["edge"] = np.maximum(d.eu, d.ed)
    d = d[(d.edge >= e) & (d.ask >= minp) & (d.ask <= maxp)].sort_values("ts").groupby("tk").head(1)
    if not len(d): return None
    win = (d.side == d.res).astype(int); cost = d.ask + K.feev(d.ask); pnl = np.where(win == 1, 1 - d.ask, -d.ask) - K.feev(d.ask)
    return dict(n=len(d), right=win.mean(), ask=d.ask.mean(), per=pnl.sum() / cost.sum(), perday=len(d) / max(N.day.nunique(), 1))
print("\n  buy the side the model prices above the ask (first time per window), NEWER half only · BOOK = mid+time+book, BASE = mid+time only:")
NB = N.assign(pu=pb_)
for e in (0.02, 0.04, 0.06, 0.08, 0.10):
    for minp, lab in ((0.0, "any price"), (0.70, "≥70¢ (confident)"), (0.80, "≥80¢")):
        for nm, d in (("BOOK", N), ("BASE", NB)):
            r = trade(d, e, minp)
            if r: print(f"    {nm} edge ≥{e * 100:.0f}¢ · {lab:<17} n {r['n']:4} ({r['perday']:.0f}/day) · right {r['right']:.1%} · ask {r['ask'] * 100:.0f}¢ · {r['per']:+.1%}/$")

print("\nC. same, but the model refit with the older half only for 4-8 min left (the call window)")
O8, N8 = O[(O.tl >= 4) & (O.tl <= 8)], N[(N.tl >= 4) & (N.tl <= 8)]
lr8 = LogisticRegression(max_iter=2000).fit(feats(O8), O8.res); N8 = N8.assign(pu=lr8.predict_proba(feats(N8))[:, 1])
for e in (0.03, 0.05, 0.08):
    for minp in (0.0, 0.70):
        r = trade(N8, e, minp, tlr=(4, 8))
        if r: print(f"    edge ≥{e * 100:.0f}¢ · ≥{minp * 100:.0f}¢ · n {r['n']:4} · right {r['right']:.1%} · ask {r['ask'] * 100:.0f}¢ · {r['per']:+.1%}/$")

print("\nD. tested LAG calls (bot model DOWN ≥10¢ over ask, 4-8 min, 40-70¢) split by the book at that moment")
L = q.dropna(subset=["p", "px", "up", "won", "tl"]).copy()
L = L[(L.up == 0) & (L.tl >= 4) & (L.tl <= 8) & (L.px >= .40) & (L.px <= .70) & ((1 - L.p) - L.px >= K.LAG_MIN)]
L = L.sort_values("t").groupby("tk").head(1).astype({"t": float}).drop(columns=["mid"])
if len(L):
    m = pd.merge_asof(L.sort_values("t").rename(columns={"t": "ts"}), T[["tk", "ts", "imb", "imb60", "mid", "spot"]].sort_values("ts"),
                      on="ts", by="tk", tolerance=12, direction="backward")
    m = m.sort_values("ts").reset_index(drop=True)
    mm = pd.merge_asof(m.assign(ts=m.ts - 60), T[["tk", "ts", "mid", "spot"]].rename(columns={"mid": "m60", "spot": "s60"}).sort_values("ts"),
                       on="ts", by="tk", tolerance=12, direction="backward")
    m["dm60"] = m.mid.values - mm.m60.values; m["ds60"] = (m.spot.values / mm.s60.values - 1) * 1e4
    m["pnl"] = np.where(m.won == 1, 1 - m.px, -m.px) - K.feev(m.px); m["cost"] = m.px + K.feev(m.px)
    f = lambda d: f"n {len(d):3} · right {d.won.mean():5.1%} · ask {d.px.mean() * 100:3.0f}¢ · {d.pnl.sum() / max(d.cost.sum(), 1e-9):+6.1%}/$" if len(d) else "n   0"
    print(f"  all LAG calls with book data: {f(m.dropna(subset=['imb']))}")
    print(f"  book backs DOWN (imb < .45):  {f(m[m.imb < .45])}   |  book backs UP (imb > .55): {f(m[m.imb > .55])}")
    print(f"  Kalshi mid falling 60 s:      {f(m[m.dm60 < -0.005])}   |  rising: {f(m[m.dm60 > 0.005])}")
    print(f"  Coinbase falling 60 s:        {f(m[m.ds60 < -1])}   |  rising: {f(m[m.ds60 > 1])}")
    print(f"  60 s size average backs DOWN: {f(m[m.imb60 < .45])}   |  backs UP: {f(m[m.imb60 > .55])}")
print("\nBOOKJSON " + json.dumps(dict(names=NAMES, coef=[round(float(w), 5) for w in lr.coef_[0]], icept=round(float(lr.intercept_[0]), 5),
                                      coef8=[round(float(w), 5) for w in lr8.coef_[0]], icept8=round(float(lr8.intercept_[0]), 5),
                                      days=len(days), profile=K.PROFILE)))
print(f"BOOK DONE · {time.time() - t0:.0f}s")
