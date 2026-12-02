"""🎯 Deep bounce at second resolution with the order book (incl. sell-side size at the ask), rolling one-day walk-forward over every day of logged ticks; checks whether a $20 buy would fill."""

import json, math
import numpy as np, pandas as pd, kalshi_whale as K
from sklearn.ensemble import HistGradientBoostingClassifier
from sklearn.metrics import roc_auc_score
P = lambda *a: print(*a, flush=True)
tf = lambda a: 0.07 * np.clip(a, .01, .99) * (1 - np.clip(a, .01, .99))
T = K.read_gz(f"{K.DATA}/ticks.csv.gz", ["ts", "c", "tk", "yb", "ya", "qb", "qa", "spot"])
for c in ("ts", "yb", "ya", "qb", "qa", "spot"): T[c] = pd.to_numeric(T[c], errors="coerce")
T = T.dropna(subset=["ts", "yb", "ya"]).sort_values(["tk", "ts"])
res = {}
for m in K.COMMS:
    d = K.load_k(m)
    if len(d): res.update(d.dropna(subset=["up"]).groupby("ticker").agg(up=("up", "first"), close=("close", "first"), strike=("strike", "first")).to_dict("index"))
T = T[T.tk.isin(res)]
P(f"{K.PROFILE}: {len(T):,} ticks · {T.tk.nunique():,} settled windows")
rows = []
for tk, g in T.groupby("tk"):
    r = res[tk]; c0 = K.ts_of(r["close"]); upw = float(r["up"]) == 1
    try: strike = float(r["strike"])
    except (TypeError, ValueError): strike = float("nan")
    ts, yb, ya, qb, qa, sp = (g[k].to_numpy(float) for k in ("ts", "yb", "ya", "qb", "qa", "spot")); mid = (yb + ya) / 2
    nxt = -1e9
    for i in range(len(ts)):
        if ts[i] < nxt: continue
        tl = (c0 - ts[i]) / 60
        if not 1 <= tl <= 14: continue
        up = ya[i] <= 1 - yb[i]; ask = ya[i] if up else 1 - yb[i]
        if not 0.03 <= ask <= 0.15: continue
        nxt = ts[i] + 10; s = 1 if up else -1
        side = mid * s + (0 if up else 1)                                   # the cheap side's mid over the window
        def back(sec):
            j = np.searchsorted(ts, ts[i] - sec); return float(side[i] - side[j]) if j < i else 0.0
        j5 = np.searchsorted(ts, ts[i] - 300); hi5 = float(side[j5:i + 1].max()); lo5 = float(side[j5:i + 1].min())
        j60 = np.searchsorted(ts, ts[i] - 60); w = side[j60:i + 1]; churn = float(np.abs(np.diff(w)).sum()) if len(w) > 1 else 0.0
        bsz, asz = (qb[i], qa[i]) if up else (qa[i], qb[i]); imb = (bsz - asz) / (bsz + asz + 1) if bsz == bsz and asz == asz else 0.0
        zd = 0.0
        if K.CRYPTO and sp[i] == sp[i] and strike == strike and strike > 0:
            jv = (ts >= ts[i] - 300) & (ts <= ts[i]) & np.isfinite(sp)
            vol = np.std(np.diff(np.log(sp[jv]))) if jv.sum() > 10 else np.nan
            if vol == vol and vol > 0: zd = math.log(sp[i] / strike) * s / (vol * math.sqrt(max(tl * 60 / 2.5, 1)))   # how far from flipping, in moves
        bid = yb if up else 1 - ya
        fut = bid[i + 1:np.searchsorted(ts, c0 - 5, side="right")]; best = float(fut.max()) if len(fut) else float(bid[i])
        rows.append(dict(tk=tk, c=g.c.iloc[0], t=ts[i], tl=tl, ask=ask, askq=float(asz) if asz == asz else 0.0, bidq=float(bsz) if bsz == bsz else 0.0, spread=ya[i] - yb[i], d10=back(10), d30=back(30), d60=back(60),
                         d120=back(120), fall5=hi5 - side[i], rise5=side[i] - lo5, churn=churn, imb=imb, zd=zd,
                         best=best, won=float(up == upw)))
X = pd.DataFrame(rows)
if len(X) < 2000: P(f"only {len(X)} samples"); raise SystemExit

X["day"] = pd.to_datetime(X.t, unit="s").dt.date; days = sorted(X.day.unique())
X["laq"], X["lbq"] = np.log1p(X.askq), np.log1p(X.bidq)
F = ["ask", "tl", "spread", "d10", "d30", "d60", "d120", "fall5", "rise5", "churn", "imb", "laq", "lbq"] + (["zd"] if K.CRYPTO else [])
P(f"cheap-side samples {len(X):,} · windows {X.tk.nunique():,} · days {days[0]} → {days[-1]} ({len(days)})")
roi = lambda G: (G.won - G.ask - tf(G.ask)).sum() / max((G.ask + tf(G.ask)).sum(), 1e-9)
QS = (0.99, 0.995, 0.998); agg = {q: [] for q in QS}
P("\n== rolling one-day walk-forward (train on all earlier days, test the next day), one pick per window, held to the close ==")
for d in days[3:]:
    TR, TE = X[X.day < d], X[X.day == d]
    if len(TR) < 3000 or len(TE) < 100: continue
    m = HistGradientBoostingClassifier(max_iter=250, learning_rate=0.05, max_leaf_nodes=31, min_samples_leaf=150, random_state=0).fit(TR[F], TR.won)
    ptr = m.predict_proba(TR[F])[:, 1]; TE = TE.assign(p=m.predict_proba(TE[F])[:, 1])
    line = f"  {d}: all {roi(TE.sort_values('t').groupby('tk').head(1)):+.0%}"
    for q in QS:
        G = TE[TE.p >= np.quantile(ptr, q)].sort_values("t").groupby("tk").head(1); agg[q].append(G)
        line += f" · top {100 - q * 100:.1f}%: {len(G)} won {G.won.mean() if len(G) else float('nan'):.0%} ROI {roi(G) if len(G) else float('nan'):+.0%}"
    P(line)
P("\n== all test days together ==")
for q in QS:
    G = pd.concat(agg[q]) if agg[q] else pd.DataFrame()
    if not len(G): continue
    per = G.groupby("day").apply(roi); need = 20 / G.ask; fill = G.askq >= need
    P(f"  top {100 - q * 100:.1f}%: {len(G)} picks (~{len(G) / G.day.nunique():.0f}/day) · paid {G.ask.mean() * 100:.0f}¢ · won {G.won.mean():.1%} · ROI {roi(G):+.1%} · days positive {(per > 0).mean():.0%} ({(per > 0).sum()}/{len(per)})")
    P(f"      sell side at the ask: median {G.askq.median():.0f} contracts offered · a $20 buy fully fills {fill.mean():.0%} of the time · ROI on those {roi(G[fill]) if fill.any() else float('nan'):+.0%} (n {fill.sum()})")
    P("      by market: " + ", ".join(f"{k} {roi(x):+.0%} (n {len(x)})" for k, x in G.groupby("c")) + " · by minutes left: "
      + ", ".join(f"{k} {roi(x):+.0%} (n {len(x)})" for k, x in G.groupby(pd.cut(G.tl, [0, 3, 6, 9, 12, 15], labels=["0-3", "3-6", "6-9", "9-12", "12-15"]), observed=True)))

# portable model for the live bots (logistic, no strike distance): rolling check + model trained on every day
FL = [f for f in F if f != "zd"]
def fitL(D_):
    mu, sd = D_[FL].mean().to_numpy(), D_[FL].std().replace(0, 1).to_numpy(); Z = lambda E: np.clip((E[FL].to_numpy(float) - mu) / sd, -6, 6)
    w = np.zeros(len(FL) + 1); Xt = np.column_stack([np.ones(len(D_)), Z(D_)]); y = D_.won.to_numpy()
    for _ in range(30):
        p_ = 1 / (1 + np.exp(-Xt @ w)); Wt = p_ * (1 - p_) + 1e-9
        w -= np.linalg.solve((Xt * Wt[:, None]).T @ Xt + 1.0 * np.eye(len(w)), Xt.T @ (p_ - y))
    return mu, sd, w, (lambda E: 1 / (1 + np.exp(-np.column_stack([np.ones(len(E)), Z(E)]) @ w)))
GL = []
for d in days[3:]:
    TR, TE = X[X.day < d], X[X.day == d]
    if len(TR) < 3000 or len(TE) < 100: continue
    *_, pr = fitL(TR); thr = np.quantile(pr(TR), 0.995); TE = TE.assign(p=pr(TE))
    G = TE[(TE.p >= thr) & (TE.askq >= 20 / TE.ask)].sort_values("t").groupby("tk").head(1); GL.append(G)
GL = pd.concat(GL) if GL else pd.DataFrame()
if len(GL):
    per = GL.groupby("day").apply(roi)
    P(f"\nportable logistic, top 0.5% AND $20 fills: {len(GL)} picks · won {GL.won.mean():.1%} · paid {GL.ask.mean() * 100:.0f}¢ · ROI {roi(GL):+.1%} · days positive {(per > 0).sum()}/{len(per)}")
mu, sd, w, pr = fitL(X); pa = pr(X)
P("BOUNCE_TICK " + json.dumps(dict(F=FL, mu=[round(float(x), 6) for x in mu], sd=[round(float(x), 6) for x in sd], w=[round(float(x), 5) for x in w],
                                   T=round(float(np.quantile(pa, .995)), 4), fill_usd=20), separators=(",", ":")))
