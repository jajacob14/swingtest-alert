"""🚀 The live swing trial rule, replayed over every month on file (read-only). Uses the exact model the bots run
(kcrypto9/swing2.json, fitted on the 9-coin data from 2026-09-27) and the exact live rule: cheap side 15-40¢, 6-13 min
left, model edge (chance − price − fee) ≥ T, first qualifying minute per window, bought at the ask + fee.
On the 5-coin profile, days before 2026-09-27 were NEVER seen by the model = a clean out-of-sample month.
Months after that overlap the model's own training data (flattering), shown for the trend only."""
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
F = json.load(open("kcrypto9/swing2.json"))["F"]
M = json.load(open("kcrypto9/swing2.json"))
X[F] = X[F].astype(float).replace([np.inf, -np.inf], np.nan).fillna(0)
X["kvz"] = 0.0                                                     # the live bot can't compute it either (weight ~0)
Z = np.clip((X[F].to_numpy(float) - np.array(M["mu"])) / np.where(np.array(M["sd"]) == 0, 1, np.array(M["sd"])), -6, 6)
lg = np.log(X.ask.clip(.01, .99) / (1 - X.ask.clip(.01, .99))) + M["w"][0] + Z @ np.array(M["w"][1:])
X["p"] = 1 / (1 + np.exp(-lg)); X["edge"] = X.p - X.ask - tf(X.ask)
def hold(G): co = G.ask + tf(G.ask); return (G.won - co).sum() / max(co.sum(), 1e-9)
def sell20(G):
    co = G.ask + tf(G.ask); hit = G.best >= G.ask + 0.20 - 1e-9
    return (np.where(hit, G.ask + 0.20 - tf(G.ask + 0.20), G.won) - co).sum() / max(co.sum(), 1e-9)
R = X[(X.tl >= 6) & (X.tl <= 13) & (X.edge >= M["T"])].sort_values("tl", ascending=False).groupby("tk").head(1)
B = X[(X.tl >= 6) & (X.tl <= 13)].sort_values("tl", ascending=False).groupby("tk").head(1)
P(f"{K.PROFILE}: {len(R):,} picks from {len(B):,} windows ({len(R) / max(len(B), 1):.1%}) · rule = edge ≥ {M['T']}, 6-13 min left, 15-40¢")
R["mo"] = pd.to_datetime(R.cl, unit="s").dt.strftime("%Y-%m"); B["mo"] = pd.to_datetime(B.cl, unit="s").dt.strftime("%Y-%m")
cut = pd.Timestamp("2026-09-27").date()
for nm, G, Bb in (("NEVER SEEN (before 09-27)", R[R.day < cut], B[B.day < cut]), ("overlaps training (09-27 on)", R[R.day >= cut], B[B.day >= cut])):
    if len(G): P(f"  {nm}: {len(G):,} picks · paid {G.ask.mean() * 100:.0f}¢ · won {G.won.mean():.1%} · held {hold(G):+.1%} · sell+20¢ {sell20(G):+.1%} · "
                 f"days + {(G.groupby('day').apply(hold, include_groups=False) > 0).mean():.0%}   | every cheap side same period: held {hold(Bb):+.1%}")
P("  by month: " + " · ".join(f"{m} {len(g)} picks {g.won.mean():.0%} won held {hold(g):+.0%}" for m, g in R.groupby("mo")))
P("  by week:  " + " · ".join(f"{w} {len(g)} {hold(g):+.0%}" for w, g in R.groupby(pd.to_datetime(R.cl, unit="s").dt.to_period("W").dt.start_time.dt.strftime("%m-%d"))))
P("  by coin:  " + " · ".join(f"{c} {len(g)} {hold(g):+.0%}" for c, g in R.groupby("c")))
