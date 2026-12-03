"""🔐 Later-half lock test (read-only). Every minute with 3-8 min left, the side that's ahead (60-97¢): how often it
actually wins at the close, and whether buying it makes money after the taker fee. Then, walk-forward on unseen days:
can the trend (Kalshi's 1/3/5-min moves, how wild it is, order flow, big orders, and for crypto the coin's own moves and
how far it is from flipping in volatility units) pick out windows where the leader wins MORE often than its price says?
One pick per window (the first minute it qualifies), held to the close. Also: the same picks bought 1¢ cheaper with a
resting order (no fee; assumes it fills, so it's an upper bound)."""
import numpy as np, pandas as pd, kalshi_whale as K
P = lambda *a: print(*a, flush=True)
tf = lambda a: 0.07 * np.clip(a, .01, .99) * (1 - np.clip(a, .01, .99))
kd = pd.concat([K.kcols(K.load_k(m)) for m in K.COMMS], ignore_index=True)
for c in ("up", "mid", "tl", "bid", "ask", "dmid1", "dmid3", "dmid5", "kvol", "ofi3", "bigc", "spx", "ssv", "strike", "sr1", "sr3", "sr5", "svz", "sgap"):
    kd[c] = pd.to_numeric(kd[c], errors="coerce") if c in kd else np.nan
kd = kd.dropna(subset=["up", "mid", "tl", "bid", "ask"]).sort_values(["ticker", "ts"])
kd = kd[(kd.tl >= 0.5) & (kd.tl <= 14.6)].copy(); kd["mkt"] = kd.ticker.map(K.comm_of)
a = kd.dmid1.abs().fillna(0); g = kd.groupby("ticker")
kd["churn3"] = a + a.groupby(kd.ticker).shift(1).fillna(0) + a.groupby(kd.ticker).shift(2).fillna(0)
kd["kvz"] = kd.groupby("mkt").kvol.transform(lambda v: (v - v.median()) / (v.std() + 1e-9))
h = np.sqrt((kd.tl - 0.5).clip(lower=0.25))
kd["zd"] = (np.log(kd.spx / kd.strike) / (kd.ssv.clip(lower=1e-5) * h)).replace([np.inf, -np.inf], np.nan)
L = kd[(kd.tl >= 3) & (kd.tl <= 8)].copy()
up = L.mid >= 0.5; s = np.where(up, 1, -1)
X = pd.DataFrame(dict(tk=L.ticker, mkt=L.mkt, cl=L.cl, tl=L.tl, px=np.where(up, L.ask, 1 - L.bid), spread=L.ask - L.bid,
                      m1=L.dmid1 * s, m3=L.dmid3 * s, m5=L.dmid5 * s, churn=L.churn3, kvz=L.kvz, ofi=L.ofi3 * s, bigc=L.bigc * s,
                      s1=L.sr1 * s, s3=L.sr3 * s, s5=L.sr5 * s, svz=L.svz, sg=L.sgap * s, zd=L.zd * s,
                      won=(up == (L.up == 1)).astype(float))).reset_index(drop=True)
X = X[(X.px >= 0.60) & (X.px <= 0.97)].copy()
X["day"] = pd.to_datetime(X.cl, unit="s").dt.date; days = sorted(X.day.unique())
roi = lambda G: (G.won - G.px - tf(G.px)).sum() / max((G.px + tf(G.px)).sum(), 1e-9)
roim = lambda G: (G.won - (G.px - 0.01)).sum() / max((G.px - 0.01).sum(), 1e-9)
P(f"{K.PROFILE}: {len(X):,} later-half minutes (3-8 min left, leader 60-97¢) · {X.tk.nunique():,} windows · {len(days)} days ({days[0]} → {days[-1]})")

P("\n== 1. the leader, held to the close (every window's first minute in each band) ==")
for lo, hi in ((.60, .70), (.70, .80), (.80, .85), (.85, .90), (.90, .93), (.93, .95), (.95, .97)):
    for tlo, thi in ((5, 8), (3, 5)):
        G = X[(X.px >= lo) & (X.px < hi) & (X.tl >= tlo) & (X.tl <= thi)].sort_values("tl", ascending=False).groupby("tk").head(1)
        if len(G) >= 50:
            P(f"  {lo * 100:.0f}-{hi * 100:.0f}¢, {tlo}-{thi} min left: n {len(G):5,} · won {G.won.mean():.1%} vs paid {G.px.mean():.1%} · "
              f"ROI {roi(G):+.1%} (fee) · {roim(G):+.1%} (1¢ cheaper, no fee) · lost {int((1 - G.won).sum())} times")

F = ["px", "tl", "spread", "m1", "m3", "m5", "churn", "kvz", "ofi", "bigc"] + (["s1", "s3", "s5", "svz", "sg", "zd"] if K.CRYPTO else [])
X[F] = X[F].astype(float).fillna(0)
def fit(D_):
    mu, sd = D_[F].mean().to_numpy(), D_[F].std().replace(0, 1).to_numpy(); Z = lambda E: np.clip((E[F].to_numpy(float) - mu) / sd, -6, 6)
    off = lambda E: np.log(E.px.clip(.01, .99) / (1 - E.px.clip(.01, .99))).to_numpy()   # learns only what the price misses
    w = np.zeros(len(F) + 1); Xt = np.column_stack([np.ones(len(D_)), Z(D_)]); y = D_.won.to_numpy(); o = off(D_)
    for _ in range(30):
        p_ = 1 / (1 + np.exp(-(o + Xt @ w))); Wt = p_ * (1 - p_) + 1e-9
        w -= np.linalg.solve((Xt * Wt[:, None]).T @ Xt + 5.0 * np.eye(len(w)), Xt.T @ (p_ - y) + 5.0 * w)
    return w, (lambda E: 1 / (1 + np.exp(-(off(E) + np.column_stack([np.ones(len(E)), Z(E)]) @ w))))
P("\n== 2. walk-forward: model trained only on earlier days, picks where it says the leader wins ≥ M pts more than its price + fee ==")
cuts = [days[int(len(days) * f)] for f in (0.4, 0.5, 0.6, 0.7, 0.8, 0.9)] + [days[-1] + pd.Timedelta(days=1)]
MS = (0.0, 0.02, 0.04, 0.06); agg = {m: [] for m in MS}; brier = []
for a_, b_ in zip(cuts[:-1], cuts[1:]):
    TR, TE = X[X.day < a_], X[(X.day >= a_) & (X.day < b_)]
    if len(TE) < 200 or len(TR) < 2000: continue
    w, pr = fit(TR); TE = TE.assign(p=pr(TE)); brier.append((((TE.p - TE.won) ** 2).mean(), ((TE.px - TE.won) ** 2).mean(), len(TE)))
    line = f"  {a_} → {b_ - pd.Timedelta(days=1)}:"
    for m in MS:
        G = TE[TE.p - TE.px - tf(TE.px) >= m].sort_values("tl", ascending=False).groupby("tk").head(1); agg[m].append(G)
        line += f" · ≥{m * 100:.0f}pts: {len(G)} won {G.won.mean() if len(G) else float('nan'):.0%} ROI {roi(G) if len(G) else float('nan'):+.1%}"
    P(line)
if brier:
    bm, bk, n = np.array(brier).T; P(f"  accuracy on unseen days (Brier, lower is better): model {np.average(bm, weights=n):.4f} vs the price alone {np.average(bk, weights=n):.4f}")
P("\n== all unseen periods together ==")
for m in MS:
    G = pd.concat(agg[m]) if agg[m] else pd.DataFrame()
    if not len(G): continue
    per = G.groupby("day").apply(roi)
    P(f"  ≥{m * 100:.0f} pts: {len(G):,} picks (~{len(G) / max(G.day.nunique(), 1):.1f}/day) · paid {G.px.mean() * 100:.0f}¢ · won {G.won.mean():.1%} · "
      f"ROI {roi(G):+.2%} (fee) · {roim(G):+.2%} (1¢ cheaper, no fee) · days positive {(per > 0).mean():.0%} · worst day {per.min():+.0%}")
    P("      by market: " + ", ".join(f"{k} {roi(x):+.1%} (n {len(x)})" for k, x in G.groupby("mkt")))

if K.CRYPTO:
    P("\n== 3. crypto 'far from flipping': the coin is ≥ Z volatility-moves past the strike on the leader's side ==")
    for z in (1.5, 2.0, 2.5, 3.0, 4.0):
        for tlo, thi in ((5, 8), (3, 5)):
            G = X[(X.zd >= z) & (X.tl >= tlo) & (X.tl <= thi)].sort_values("tl", ascending=False).groupby("tk").head(1)
            if len(G) >= 50:
                P(f"  z ≥ {z}, {tlo}-{thi} min left: n {len(G):,} · won {G.won.mean():.2%} vs paid {G.px.mean():.1%} · ROI {roi(G):+.2%} · "
                  f"{roim(G):+.2%} (1¢ cheaper) · lost {int((1 - G.won).sum())}")
