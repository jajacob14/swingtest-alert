"""🎯 Deep-bounce model (read-only): the rare cheap side (3-15¢) that snaps back hard. From the live order-book ticks,
every ~10 s: does the side's BID later reach +20¢ (or +30¢) before the close, or does it win outright? Features are what
the bot knows at that instant, including how far the side has fallen from its recent high (the "bounce back" setup).
Train on the older 70% of days, test on the newest 30%, one pick per window like a live alert. P&L per $ after the
taker fee on the buy (exit with a resting limit sell = no fee): sell at +20¢ / +30¢ if reached, else hold to settlement."""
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
        rows.append(dict(tk=tk, c=g.c.iloc[0], t=ts[i], tl=tl, ask=ask, spread=ya[i] - yb[i], d10=back(10), d30=back(30), d60=back(60),
                         d120=back(120), fall5=hi5 - side[i], rise5=side[i] - lo5, churn=churn, imb=imb, zd=zd,
                         best=best, won=float(up == upw)))
X = pd.DataFrame(rows)
if len(X) < 2000: P(f"only {len(X)} samples"); raise SystemExit
X["day"] = pd.to_datetime(X.t, unit="s").dt.date; days = sorted(X.day.unique()); cut = days[int(len(days) * .7)]
for j in (10, 20, 30): X[f"b{j}"] = (X.best >= X.ask + j / 100 - 1e-9).astype(int)
TR, TE = X[X.day < cut], X[X.day >= cut]
F = ["ask", "tl", "spread", "d10", "d30", "d60", "d120", "fall5", "rise5", "churn", "imb"] + (["zd"] if K.CRYPTO else [])
P(f"cheap-side samples {len(X):,} · windows {X.tk.nunique():,} · test from {cut} ({len(TE):,} samples, {TE.tk.nunique():,} windows)")
P(f"base rates (test): +10¢ {TE.b10.mean():.0%} · +20¢ {TE.b20.mean():.0%} · +30¢ {TE.b30.mean():.0%} · won outright {TE.won.mean():.1%}")
def pnl(D_, j):   # sell at +j¢ with a resting limit if reached, else hold to settlement
    co = D_.ask + tf(D_.ask); ex = np.where(D_[f"b{j}"] == 1, D_.ask + j / 100, D_.won) if j else D_.won
    return (ex - co).sum() / co.sum()
out = {}
for tgt in (20, 30):
    m = HistGradientBoostingClassifier(max_iter=300, learning_rate=0.05, max_leaf_nodes=31, min_samples_leaf=150, random_state=0).fit(TR[F], TR[f"b{tgt}"])
    p = m.predict_proba(TE[F])[:, 1]; TE_ = TE.assign(p=p)
    P(f"\n== model for +{tgt}¢: AUC {roc_auc_score(TE[f'b{tgt}'], p):.3f} ==")
    P(f"  everything (one per window, first sighting): " + " · ".join(f"{'sell +' + str(j) + '¢' if j else 'hold'} {pnl(TE.sort_values('t').groupby('tk').head(1), j):+.1%}" for j in (10, 20, 30, 0)))
    for q in (0.80, 0.90, 0.95, 0.98):
        thr = np.quantile(p, q); g_ = TE_[TE_.p >= thr].sort_values("t").groupby("tk").head(1)
        if len(g_) < 20: continue
        P(f"  top {100 - q * 100:.0f}% (p ≥ {thr:.0%}): {len(g_)} picks ({len(g_) / TE.tk.nunique():.1%} of windows, ~{len(g_) / max(len(set(TE.day)), 1):.0f}/day) · "
          f"paid {g_.ask.mean() * 100:.0f}¢ · hit +20¢ {g_.b20.mean():.0%} · +30¢ {g_.b30.mean():.0%} · won {g_.won.mean():.0%} · P&L: "
          + " · ".join(f"{'sell +' + str(j) + '¢' if j else 'hold'} {pnl(g_, j):+.0%}" for j in (20, 30, 0)))
        out[(tgt, q)] = (pnl(g_, tgt), len(g_), float(thr))
best = max(out.items(), key=lambda kv: kv[1][0]) if out else None
if best: P(f"\nBEST {K.PROFILE}: model +{best[0][0]}¢, top {100 - best[0][1] * 100:.0f}% → P&L {best[1][0]:+.1%} on {best[1][1]} picks (p ≥ {best[1][2]:.0%})")
