"""🎯 Deep bounce over the WHOLE history the bot has (minute data, ~3 months) and the WHOLE 15-min window (14.5 → 0.5 min
left). Every minute, the cheap side (3-15¢): does it come back and WIN at the close? Features known at that minute:
price, spread, time left, the side's 1/3/5-min moves, how far it fell from / rose off its last-5-min high / low, Kalshi
volume vs normal, order-flow imbalance (buyers vs sellers), big-order flow, and for crypto the coin's own moves, its
volatility and how far it is from flipping the window. Rolling walk-forward: for each later period, train only on what
came before it, test on that period; one pick per window (the first minute it qualifies), held to the close.
Prints the portable model trained on everything, with very-high-confidence thresholds, for the live bot."""
import json, math
import numpy as np, pandas as pd, kalshi_whale as K
from sklearn.metrics import roc_auc_score
P = lambda *a: print(*a, flush=True)
tf = lambda a: 0.07 * np.clip(a, .01, .99) * (1 - np.clip(a, .01, .99))
kd = pd.concat([K.kcols(K.load_k(m)) for m in K.COMMS], ignore_index=True)
kd["up"] = pd.to_numeric(kd.up, errors="coerce"); kd = kd.dropna(subset=["up"]).sort_values(["ticker", "ts"])
kd = kd[(kd.tl >= 0.5) & (kd.tl <= 14.6)].copy(); kd["mkt"] = kd.ticker.map(K.comm_of)
kd["kvz"] = kd.groupby("mkt").kvol.transform(lambda v: (v - v.median()) / (v.std() + 1e-9))
for c in ("spx", "ssv", "strike", "sr1", "sr3", "sr5", "svz", "sgap"):
    if c not in kd: kd[c] = np.nan
g = kd.groupby("ticker"); kd["hi5"] = g.mid.transform(lambda v: v.rolling(5, min_periods=1).max()); kd["lo5"] = g.mid.transform(lambda v: v.rolling(5, min_periods=1).min())
h = np.sqrt((kd.tl - 0.5).clip(lower=0.25)); kst = pd.to_numeric(kd.strike, errors="coerce")
kd["zd"] = (np.log(kd.spx.astype(float) / kst) / (kd.ssv.astype(float).clip(lower=1e-5) * h)).replace([np.inf, -np.inf], np.nan)
out = []
for up in (True, False):
    s = 1 if up else -1; ask = kd.ask if up else 1 - kd.bid; side = kd.mid if up else 1 - kd.mid
    hi5 = kd.hi5 if up else 1 - kd.lo5; lo5 = kd.lo5 if up else 1 - kd.hi5
    d = pd.DataFrame(dict(tk=kd.ticker, mkt=kd.mkt, cl=kd.cl, tl=kd.tl, ask=ask, spread=kd.ask - kd.bid, m1=kd.dmid1 * s, m3=kd.dmid3 * s, m5=kd.dmid5 * s,
                          fall5=hi5 - side, rise5=side - lo5, kvz=kd.kvz, ofi=kd.ofi3 * s, bigc=kd.bigc * s,
                          s1=kd.sr1 * s, s3=kd.sr3 * s, s5=kd.sr5 * s, svz=kd.svz, sg=kd.sgap * s, zd=kd.zd * s,
                          won=(kd.up == (1 if up else 0)).astype(float)))
    out.append(d[(d.ask >= 0.03) & (d.ask <= 0.15)])
X = pd.concat(out).reset_index(drop=True)
F = ["ask", "tl", "spread", "m1", "m3", "m5", "fall5", "rise5", "kvz", "ofi", "bigc"] + (["s1", "s3", "s5", "svz", "sg", "zd"] if K.CRYPTO else [])
X[F] = X[F].astype(float).fillna(0)
X["day"] = pd.to_datetime(X.cl, unit="s").dt.date; days = sorted(X.day.unique())
P(f"{K.PROFILE}: {len(X):,} cheap-side minutes · {X.tk.nunique():,} windows · {len(days)} days ({days[0]} → {days[-1]}) · markets {sorted(X.mkt.unique())}")
P(f"all cheap sides held to the close: won {X.won.mean():.1%} · paid {X.ask.mean() * 100:.1f}¢ · ROI {(X.won - X.ask - tf(X.ask)).sum() / (X.ask + tf(X.ask)).sum():+.1%} per $")
def fit(D_):
    mu, sd = D_[F].mean().to_numpy(), D_[F].std().replace(0, 1).to_numpy(); Z = lambda E: np.clip((E[F].to_numpy(float) - mu) / sd, -6, 6)
    w = np.zeros(len(F) + 1); Xt = np.column_stack([np.ones(len(D_)), Z(D_)]); y = D_.won.to_numpy()
    for _ in range(30):
        p_ = 1 / (1 + np.exp(-Xt @ w)); Wt = p_ * (1 - p_) + 1e-9
        w -= np.linalg.solve((Xt * Wt[:, None]).T @ Xt + 1.0 * np.eye(len(w)), Xt.T @ (p_ - y))
    return mu, sd, w, (lambda E: 1 / (1 + np.exp(-np.column_stack([np.ones(len(E)), Z(E)]) @ w)))
roi = lambda G: (G.won - G.ask - tf(G.ask)).sum() / max((G.ask + tf(G.ask)).sum(), 1e-9)
# rolling walk-forward: ~6 test periods over the newest 60% of days, each trained only on the days before it
cuts = [days[int(len(days) * f)] for f in (0.4, 0.5, 0.6, 0.7, 0.8, 0.9)] + [days[-1] + pd.Timedelta(days=1)]
QS = (0.99, 0.995, 0.998); agg = {q: [] for q in QS}
P("\n== rolling walk-forward: one pick per window (first qualifying minute), held to the close ==")
for a, b in zip(cuts[:-1], cuts[1:]):
    TR, TE = X[X.day < a], X[(X.day >= a) & (X.day < b)]
    if len(TE) < 200 or len(TR) < 2000: continue
    *_, pr = fit(TR); ptr = pr(TR); pte = pr(TE); TE = TE.assign(p=pte)
    line = f"  {a} → {b - pd.Timedelta(days=1)} (AUC {roc_auc_score(TE.won, pte):.3f}): all {roi(TE.sort_values('tl', ascending=False).groupby('tk').head(1)):+.0%}"
    for q in QS:
        thr = np.quantile(ptr, q); G = TE[TE.p >= thr].sort_values("tl", ascending=False).groupby("tk").head(1); agg[q].append(G)
        line += f" · top {100 - q * 100:.1f}%: {len(G)} picks won {G.won.mean() if len(G) else float('nan'):.0%} ROI {roi(G) if len(G) else float('nan'):+.0%}"
    P(line)
P("\n== all walk-forward periods together ==")
for q in QS:
    G = pd.concat(agg[q]) if agg[q] else pd.DataFrame()
    if not len(G): continue
    per = G.groupby("day").apply(roi); pos = (per > 0).mean()
    P(f"  top {100 - q * 100:.1f}%: {len(G)} picks (~{len(G) / max(G.day.nunique(), 1):.1f}/day) · paid {G.ask.mean() * 100:.0f}¢ · won {G.won.mean():.1%} · "
      f"ROI {roi(G):+.1%} per $ · days positive {pos:.0%} · by market: " + ", ".join(f"{m} {roi(x):+.0%} (n {len(x)})" for m, x in G.groupby("mkt")))
    tb = pd.cut(G.tl, [0, 3, 6, 9, 12, 15], labels=["0-3", "3-6", "6-9", "9-12", "12-15"])
    P("      by minutes left: " + ", ".join(f"{k} {roi(x):+.0%} (n {len(x)})" for k, x in G.groupby(tb, observed=True)))
mu, sd, w, pr = fit(X); pall = pr(X)
P("BOUNCE_LONG " + json.dumps(dict(F=F, mu=[round(float(x), 6) for x in mu], sd=[round(float(x), 6) for x in sd], w=[round(float(x), 5) for x in w],
                                   q99=round(float(np.quantile(pall, .99)), 4), q995=round(float(np.quantile(pall, .995)), 4), q998=round(float(np.quantile(pall, .998)), 4)), separators=(",", ":")))
