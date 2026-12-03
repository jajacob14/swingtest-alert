"""🚀 Before-the-swing test (read-only). Every minute with 3-13 min left, the CHEAP side at 15-40¢: can we tell, before it
happens, which ones swing back — (a) all the way to win at the close, (b) up +20¢ so it can be sold? The model learns
only what the price misses (Kalshi's price is the starting point), from: Kalshi's 1/3/5-min moves, how wild it is,
order flow and big orders, and for crypto the coin itself (fair value from the coin's price vs Kalshi's = sgap, the
coin's 1/3/5-min moves toward the cheap side, its volatility, how far it is from flipping) plus 📍 zones (a demand/supply
level right behind the price = support, or one between the price and the strike = a wall it must break).
Walk-forward: trained only on earlier days, tested on the next block, 6 blocks. One pick per window (first minute it
qualifies). Buy at the ask + taker fee. P&L both ways: hold to the close, or sell at +20¢ if the bid gets there."""
import json
import numpy as np, pandas as pd, kalshi_whale as K
P = lambda *a: print(*a, flush=True)
tf = lambda a: np.ceil(7 * np.clip(a, .01, .99) * (1 - np.clip(a, .01, .99)) - 1e-9) / 100
kd = pd.concat([K.kcols(K.load_k(m)) for m in K.COMMS], ignore_index=True)
for c in ("up", "mid", "tl", "bid", "ask", "ts", "cl", "dmid1", "dmid3", "dmid5", "kvol", "ofi3", "bigc", "spx", "ssv", "strike", "sr1", "sr3", "sr5", "svz", "sgap"):
    kd[c] = pd.to_numeric(kd[c], errors="coerce") if c in kd else np.nan
kd = kd.dropna(subset=["up", "mid", "tl", "bid", "ask"]).sort_values(["ticker", "ts"]).reset_index(drop=True)
kd["c"] = kd.ticker.map(K.comm_of); g = kd.groupby("ticker")
a = kd.dmid1.abs().fillna(0); kd["churn"] = a + a.groupby(kd.ticker).shift(1).fillna(0) + a.groupby(kd.ticker).shift(2).fillna(0)
kd["kvz"] = kd.groupby("c").kvol.transform(lambda v: (v - v.median()) / (v.std() + 1e-9))
# best bid each side reaches after this minute (minute data = a lower bound on spikes)
kd["fmaxb"] = g.bid.transform(lambda v: v[::-1].cummax()[::-1].shift(-1)); kd["fmina"] = g.ask.transform(lambda v: v[::-1].cummin()[::-1].shift(-1))
kd = kd[(kd.tl >= 3) & (kd.tl <= 13)].copy()
up = kd.mid < 0.5                               # the cheap side: UP when UP is under 50¢
s = np.where(up, 1, -1)
X = pd.DataFrame(dict(tk=kd.ticker, c=kd.c, cl=kd.cl, ts=kd.ts, tl=kd.tl, up=up,
                      ask=np.where(up, kd.ask, 1 - kd.bid), spread=kd.ask - kd.bid,
                      best=np.where(up, kd.fmaxb, 1 - kd.fmina),
                      m1=kd.dmid1 * s, m3=kd.dmid3 * s, m5=kd.dmid5 * s, churn=kd.churn, kvz=kd.kvz, ofi=kd.ofi3 * s, bigc=kd.bigc * s,
                      won=(up == (kd.up == 1)).astype(float))).reset_index(drop=True)
if K.CRYPTO:
    h = np.sqrt((kd.tl - 0.5).clip(lower=0.25)).to_numpy()
    zd = (np.log(kd.spx / kd.strike) / (kd.ssv.clip(lower=1e-5) * h)).to_numpy() * s
    X = X.assign(sg=kd.sgap.to_numpy() * s, s1=kd.sr1.to_numpy() * s, s3=kd.sr3.to_numpy() * s, s5=kd.sr5.to_numpy() * s,
                 svz=kd.svz.to_numpy(), zd=zd, spx=kd.spx.to_numpy(), strike=kd.strike.to_numpy(), ssv=kd.ssv.to_numpy())
    # 📍 zones (same as research_zones.py): swing lows/highs of the coin's minute price, 6 h, ±15 min, known 15 min later
    def pivots(c):
        sp = K.read_gz(f"{K.DATA}/spot_{c}.csv.gz", ["ts", "px"])
        sp["ts"] = pd.to_numeric(sp.ts, errors="coerce"); sp["px"] = pd.to_numeric(sp.px, errors="coerce")
        sp = sp.dropna().sort_values("ts").drop_duplicates("ts").set_index("ts").px
        if not len(sp): return np.array([]), np.array([]), np.array([])
        sp = sp.reindex(np.arange(sp.index.min(), sp.index.max() + 60, 60)).interpolate(limit=5)
        lo = sp.rolling(31, center=True, min_periods=31).min(); hi = sp.rolling(31, center=True, min_periods=31).max()
        pl, ph = sp[sp == lo].dropna(), sp[sp == hi].dropna()
        t = np.concatenate([pl.index + 900, ph.index + 900]); lv = np.concatenate([pl.values, ph.values]); ty = np.concatenate([np.ones(len(pl)), -np.ones(len(ph))])
        o = np.argsort(t); return t[o], lv[o], ty[o]
    sup = np.full(len(X), 9.0); wall = np.zeros(len(X))
    for c, G in X.groupby("c"):
        t, lv, ty = pivots(c)
        if not len(t): continue
        i0 = np.searchsorted(t, G.ts.to_numpy() - 6 * 3600); i1 = np.searchsorted(t, G.ts.to_numpy(), side="right")
        for r, a_, b_, px, st, u, sv in zip(G.index, i0, i1, G.spx.to_numpy(), G.strike.to_numpy(), G.up.to_numpy(), G.ssv.to_numpy()):
            if not (px > 0 and st > 0 and sv > 0): continue
            L, T = lv[a_:b_], ty[a_:b_]
            back = L[(T == 1) & (L < px)] if u else L[(T == -1) & (L > px)]          # support behind the cheap side's direction
            if len(back): sup[r] = min(np.abs(np.log(back / px)).min() / sv, 9.0)
            wall[r] = ((T == -1) & (L > px) & (L < st)).sum() if u else ((T == 1) & (L < px) & (L > st)).sum()   # walls before the strike
    X["sup"] = sup; X["wall"] = wall
X = X[(X.ask >= 0.15) & (X.ask <= 0.40)].copy()
X["day"] = pd.to_datetime(X.cl, unit="s").dt.date; days = sorted(X.day.unique())
F = ["ask", "tl", "spread", "m1", "m3", "m5", "churn", "kvz", "ofi", "bigc"] + (["sg", "s1", "s3", "s5", "svz", "zd", "sup", "wall"] if K.CRYPTO else [])
X[F] = X[F].astype(float).replace([np.inf, -np.inf], np.nan).fillna(0)
P(f"{K.PROFILE}: {len(X):,} cheap-side minutes (15-40¢, 3-13 min left) · {X.tk.nunique():,} windows · {len(days)} days ({days[0]} → {days[-1]})")
P(f"base: won at close {X.won.mean():.1%} vs paid {X.ask.mean():.1%} · reached +20¢ {(X.best >= X.ask + 0.20).mean():.1%}")

def hold(G): co = G.ask + tf(G.ask); return (G.won - co).sum() / max(co.sum(), 1e-9)
def sell20(G):
    co = G.ask + tf(G.ask); hit = G.best >= G.ask + 0.20 - 1e-9
    ex = np.where(hit, G.ask + 0.20 - tf(G.ask + 0.20), G.won); return (ex - co).sum() / max(co.sum(), 1e-9)
def fit(D_, y):
    mu, sd = D_[F].mean().to_numpy(), D_[F].std().replace(0, 1).to_numpy(); Z = lambda E: np.clip((E[F].to_numpy(float) - mu) / sd, -6, 6)
    off = lambda E: np.log(E.ask.clip(.01, .99) / (1 - E.ask.clip(.01, .99))).to_numpy()
    w = np.zeros(len(F) + 1); Xt = np.column_stack([np.ones(len(D_)), Z(D_)]); yy = y.to_numpy(); o = off(D_)
    for _ in range(30):
        p_ = 1 / (1 + np.exp(-(o + Xt @ w))); Wt = p_ * (1 - p_) + 1e-9
        w -= np.linalg.solve((Xt * Wt[:, None]).T @ Xt + 5.0 * np.eye(len(w)), Xt.T @ (p_ - yy) + 5.0 * w)
    return w, mu, sd, (lambda E: 1 / (1 + np.exp(-(off(E) + np.column_stack([np.ones(len(E)), Z(E)]) @ w))))

cuts = [days[int(len(days) * f)] for f in (0.4, 0.5, 0.6, 0.7, 0.8, 0.9)] + [days[-1] + pd.Timedelta(days=1)]
for target in ("won", "r20"):
    X["y"] = X.won if target == "won" else (X.best >= X.ask + 0.20 - 1e-9).astype(float)
    P(f"\n== model for {'WINS at the close' if target == 'won' else 'swings +20¢'} — walk-forward, picks where it beats the price by ≥ M ==")
    allp = []; br = []
    for a_, b_ in zip(cuts[:-1], cuts[1:]):
        TR, TE = X[X.day < a_], X[(X.day >= a_) & (X.day < b_)]
        if len(TE) < 300 or len(TR) < 3000: continue
        *_, pr = fit(TR, TR.y); TE = TE.assign(p=pr(TE)); allp.append(TE)
        br.append((((TE.p - TE.y) ** 2).mean(), ((TE.ask - TE.y) ** 2).mean() if target == "won" else np.nan, len(TE)))
    if not allp: continue
    T = pd.concat(allp)
    if target == "won":
        bm, bk, n = np.array(br).T; P(f"  accuracy on unseen days (Brier): model {np.average(bm, weights=n):.4f} vs price {np.average(bk, weights=n):.4f}")
        T["edge"] = T.p - T.ask - tf(T.ask)
    else:
        T["edge"] = T.p                                            # chance of a +20¢ swing
    for q in (0.90, 0.95, 0.98, 0.99):
        thr = T.edge.quantile(q); G = T[T.edge >= thr].sort_values("tl", ascending=False).groupby("tk").head(1)
        if len(G) < 30: continue
        per = G.groupby("day").apply(hold, include_groups=False); half = G.day >= days[int(len(days) * 0.7)]
        P(f"  top {100 - q * 100:.0f}% (score ≥ {thr:.3f}): {len(G):,} picks (~{len(G) / max(G.day.nunique(), 1):.0f}/day) · paid {G.ask.mean() * 100:.0f}¢ · "
          f"won {G.won.mean():.1%} · swung +20¢ {(G.best >= G.ask + .2).mean():.0%} · hold {hold(G):+.1%} · sell+20¢ {sell20(G):+.1%} · "
          f"early/late {hold(G[~half]):+.0%}/{hold(G[half]):+.0%} · days + {(per > 0).mean():.0%}")
        if q == 0.98:
            P("      by price: " + ", ".join(f"{lo * 100:.0f}-{hi * 100:.0f}¢ n {len(x)} won {x.won.mean():.0%} hold {hold(x):+.0%}"
                                          for lo, hi in ((.15, .25), (.25, .33), (.33, .41)) if len(x := G[(G.ask >= lo) & (G.ask < hi)])))
            P("      by min left: " + ", ".join(f"{lo}-{hi} n {len(x)} hold {hold(x):+.0%}" for lo, hi in ((3, 6), (6, 9), (9, 13.1)) if len(x := G[(G.tl >= lo) & (G.tl < hi)])))
    if target == "won":
        w, mu, sd, _ = fit(X, X.y)
        P("  weights (standardized, + = more comebacks than the price says): " + ", ".join(f"{f} {v:+.2f}" for f, v in sorted(zip(F, w[1:]), key=lambda z: -abs(z[1]))[:10]))
        thr = float(T.edge.quantile(0.98))
        P("SWING_MODEL " + json.dumps(dict(F=F, mu=[round(float(v), 6) for v in mu], sd=[round(float(v), 6) for v in sd], w=[round(float(v), 5) for v in w],
                                         T=round(thr, 4), T99=round(float(T.edge.quantile(0.99)), 4)), separators=(",", ":")))
