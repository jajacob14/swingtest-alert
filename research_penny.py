"""🪙 Penny spikes (read-only): a side that can be bought at ≤1¢ (or ≤2¢) — how often does its BID later reach 10/15/20¢
before the close, when, and in which markets? One pick per window per side: the first minute it's that cheap. P&L per $:
buy at the ask + taker fee (unrounded: at 1¢ Kalshi rounds the fee UP to 1¢ per ORDER, so buy many contracts in one order),
sell with a resting limit at the target (no fee), else hold to the close (pays $1 if it flips, usually 0).
A. Whole history, minute snapshots (misses spikes that happen and fade inside one minute → a lower bound).
B. Recent order-book ticks (every ~2 s) on the same rule, to see how much the minute data misses.
C. Walk-forward: can minutes left, volatility, trend, flow and (crypto) the distance to flipping pick the good ones?"""
import numpy as np, pandas as pd, kalshi_whale as K
from sklearn.metrics import roc_auc_score
P = lambda *a: print(*a, flush=True)
tf = lambda a: 0.07 * np.clip(a, .01, .99) * (1 - np.clip(a, .01, .99))
TG = (0.10, 0.15, 0.20)
kd = pd.concat([K.kcols(K.load_k(m)) for m in K.COMMS], ignore_index=True)
for c in ("up", "mid", "tl", "bid", "ask", "dmid1", "dmid3", "dmid5", "kvol", "ofi3", "bigc", "spx", "ssv", "strike", "svz", "sr3"):
    kd[c] = pd.to_numeric(kd[c], errors="coerce") if c in kd else np.nan
kd = kd.dropna(subset=["up", "tl", "bid", "ask"]).sort_values(["ticker", "ts"])
kd = kd[(kd.tl >= 0.3) & (kd.tl <= 14.8)].copy(); kd["mkt"] = kd.ticker.map(K.comm_of)
kd["kvz"] = kd.groupby("mkt").kvol.transform(lambda v: (v - v.median()) / (v.std() + 1e-9))
kd["zd"] = (np.log(kd.spx / kd.strike) / (kd.ssv.clip(lower=1e-5) * np.sqrt((kd.tl - 0.5).clip(lower=0.25)))).replace([np.inf, -np.inf], np.nan)
kd["hr"] = pd.to_datetime(kd.cl - 900, unit="s").dt.tz_localize("UTC").dt.tz_convert("America/New_York").dt.hour
rows = []
for tk, g in kd.groupby("ticker", sort=False):
    tl, bid, ask = g.tl.to_numpy(), g.bid.to_numpy(), g.ask.to_numpy(); upw = g.up.iloc[0] == 1
    for up in (True, False):
        sa = ask if up else 1 - bid; sb = bid if up else 1 - ask
        for A in (0.01, 0.02):
            i = np.flatnonzero((sa <= A + 1e-9) & (sa > 0) & (tl >= 0.5))
            if not len(i): continue
            i = i[0]; fut = sb[i + 1:]; s = 1 if up else -1; r = g.iloc[i]
            best = float(fut.max()) if len(fut) else 0.0
            jt = {t: (int(np.argmax(fut >= t - 1e-9)) + 1 if len(fut) and best >= t - 1e-9 else None) for t in TG}
            rows.append(dict(tk=tk, mkt=r.mkt, cl=r.cl, A=A, tl=tl[i], ask=sa[i], best=best, won=float(up == upw), hr=r.hr,
                             spread=r.ask - r.bid, m3=(r.dmid3 or 0) * s, kvz=r.kvz, ofi=(r.ofi3 or 0) * s, bigc=(r.bigc or 0) * s,
                             zd=abs(r.zd) if r.zd == r.zd else np.nan, svz=r.svz, **{f"h{int(t * 100)}": float(jt[t] is not None) for t in TG},
                             **{f"m{int(t * 100)}": jt[t] for t in TG}))
X = pd.DataFrame(rows)
X["day"] = pd.to_datetime(X.cl, unit="s").dt.date; days = sorted(X.day.unique())
def pnl(G, t):
    co = G.ask + tf(G.ask); ex = np.where(G[f"h{int(t * 100)}"] == 1, t, G.won); return (ex - co).sum() / max(co.sum(), 1e-9)
def line(G, lab):
    return (f"{lab}: n {len(G):,} (~{len(G) / max(len(days), 1):.1f}/day) · paid {G.ask.mean() * 100:.1f}¢ · reached 10¢ {G.h10.mean():.1%} · 15¢ {G.h15.mean():.1%} · "
            f"20¢ {G.h20.mean():.1%} · flipped & won {G.won.mean():.1%} · ROI sell@15¢ {pnl(G, .15):+.0%} · sell@20¢ {pnl(G, .20):+.0%} · hold {((G.won - G.ask - tf(G.ask)).sum() / (G.ask + tf(G.ask)).sum()):+.0%}")
P(f"{K.PROFILE}: {len(days)} days ({days[0]} → {days[-1]}) · {kd.ticker.nunique():,} windows")
P("break-even: at 1¢ you need the 15¢ target hit ~1 in 15 (6.7%), the 20¢ target ~1 in 20 (5%)")
for A in (0.01, 0.02):
    Y = X[X.A == A]
    if not len(Y): continue
    P(f"\n== A. side buyable at ≤{A * 100:.0f}¢ (first time per window), minute data ==")
    P("  " + line(Y, "all"))
    P(f"  when it hits 15¢: median {Y.m15.median():.0f} min after the buy" if Y.h15.any() else "")
    for lo, hi in ((0.5, 3), (3, 6), (6, 9), (9, 12), (12, 15)):
        Z = Y[(Y.tl >= lo) & (Y.tl < hi)]
        if len(Z) >= 30: P("  " + line(Z, f"{lo:g}-{hi:g} min left"))
    for m, Z in Y.groupby("mkt"):
        if len(Z) >= 30: P("  " + line(Z, m))
    hb = Y.groupby("hr").apply(lambda Z: pd.Series(dict(n=len(Z), h15=Z.h15.mean(), roi=pnl(Z, .15))))
    P("  by hour ET (15¢ hit · ROI): " + " · ".join(f"{int(h)}:00 {r.h15:.0%} {r.roi:+.0%} (n {int(r.n)})" for h, r in hb.iterrows() if r.n >= 20))
    if K.CRYPTO and Y.zd.notna().any():
        for lo, hi in ((0, 2), (2, 3), (3, 4), (4, 6), (6, 99)):
            Z = Y[(Y.zd >= lo) & (Y.zd < hi)]
            if len(Z) >= 30: P("  " + line(Z, f"coin {lo}-{hi} moves from flipping"))

# B. ticks: the same rule at ~2 s resolution
T = K.read_gz(f"{K.DATA}/ticks.csv.gz", ["ts", "c", "tk", "yb", "ya"])
for c in ("ts", "yb", "ya"): T[c] = pd.to_numeric(T[c], errors="coerce")
T = T.dropna().sort_values(["tk", "ts"]); res = kd.groupby("ticker").agg(up=("up", "first"), cl=("cl", "first"))
T = T[T.tk.isin(res.index)]
tr = []
for tk, g in T.groupby("tk"):
    c0 = res.cl[tk]; upw = res.up[tk] == 1; ts, yb, ya = g.ts.to_numpy(), g.yb.to_numpy(), g.ya.to_numpy(); tl = (c0 - ts) / 60
    for up in (True, False):
        sa = ya if up else 1 - yb; sb = yb if up else 1 - ya
        i = np.flatnonzero((sa <= 0.01 + 1e-9) & (sa > 0) & (tl >= 0.5) & (tl <= 14.8))
        if not len(i): continue
        i = i[0]; fut = sb[i + 1:np.searchsorted(ts, c0 - 3)]; best = float(fut.max()) if len(fut) else 0.0
        mn = (sb[i + 1:] if len(sb) > i + 1 else np.array([0.0]))
        tr.append(dict(tk=tk, tl=tl[i], ask=sa[i], best=best, won=float(up == upw), **{f"h{int(t * 100)}": float(best >= t - 1e-9) for t in TG}))
TR = pd.DataFrame(tr)
if len(TR):
    M = X[(X.A == 0.01) & X.tk.isin(TR.tk)]
    P(f"\n== B. order-book ticks (~2 s), ≤1¢, {TR.tk.nunique():,} windows ({len(TR):,} sides) ==")
    P(f"  ticks: reached 10¢ {TR.h10.mean():.1%} · 15¢ {TR.h15.mean():.1%} · 20¢ {TR.h20.mean():.1%} · ROI sell@15¢ {pnl(TR, .15):+.0%}")
    if len(M): P(f"  minute data on the same windows: 10¢ {M.h10.mean():.1%} · 15¢ {M.h15.mean():.1%} · 20¢ {M.h20.mean():.1%} (the gap = spikes inside a minute)")
else: P("\n== B. no order-book ticks with ≤1¢ sides yet ==")

# C. walk-forward selection on the ≤2¢ set (target: bid reaches 15¢)
Y = X[X.A == 0.02].copy()
F = ["tl", "ask", "spread", "m3", "kvz", "ofi", "bigc", "hs", "hc"] + (["zd", "svz"] if K.CRYPTO else [])
Y["hs"], Y["hc"] = np.sin(Y.hr / 24 * 2 * np.pi), np.cos(Y.hr / 24 * 2 * np.pi)
Y[F] = Y[F].astype(float).fillna(Y[F].astype(float).median()).fillna(0)
def fit(D_):
    mu, sd = D_[F].mean().to_numpy(), D_[F].std().replace(0, 1).to_numpy(); Z = lambda E: np.clip((E[F].to_numpy(float) - mu) / sd, -6, 6)
    w = np.zeros(len(F) + 1); Xt = np.column_stack([np.ones(len(D_)), Z(D_)]); y = D_.h15.to_numpy()
    for _ in range(30):
        p_ = 1 / (1 + np.exp(-Xt @ w)); Wt = p_ * (1 - p_) + 1e-9
        w -= np.linalg.solve((Xt * Wt[:, None]).T @ Xt + 2.0 * np.eye(len(w)), Xt.T @ (p_ - y) + 2.0 * np.r_[0, w[1:]])
    return mu, sd, w, (lambda E: 1 / (1 + np.exp(-np.column_stack([np.ones(len(E)), Z(E)]) @ w)))
cuts = [days[int(len(days) * f)] for f in (0.4, 0.5, 0.6, 0.7, 0.8, 0.9)] + [days[-1] + pd.Timedelta(days=1)]
agg = {q: [] for q in (0.5, 0.75, 0.9)}
P("\n== C. walk-forward (trained only on earlier days), ≤2¢ sides, target 15¢ ==")
for a_, b_ in zip(cuts[:-1], cuts[1:]):
    TR_, TE = Y[Y.day < a_], Y[(Y.day >= a_) & (Y.day < b_)]
    if len(TE) < 50 or TR_.h15.sum() < 30: continue
    *_, pr = fit(TR_); ptr, pte = pr(TR_), pr(TE); TE = TE.assign(p=pte)
    ln = f"  {a_} → {b_ - pd.Timedelta(days=1)} (AUC {roc_auc_score(TE.h15, pte) if TE.h15.nunique() > 1 else float('nan'):.2f}): all {pnl(TE, .15):+.0%}"
    for q in agg:
        G = TE[TE.p >= np.quantile(ptr, q)]; agg[q].append(G); ln += f" · top {100 - q * 100:.0f}%: {len(G)} hit {G.h15.mean() if len(G) else float('nan'):.0%} ROI {pnl(G, .15) if len(G) else float('nan'):+.0%}"
    P(ln)
for q, Gs in agg.items():
    if Gs:
        G = pd.concat(Gs); per = G.groupby("day").apply(lambda Z: pnl(Z, .15))
        P(f"  top {100 - q * 100:.0f}% all periods: {len(G):,} picks (~{len(G) / max(G.day.nunique(), 1):.1f}/day) · hit 15¢ {G.h15.mean():.1%} · ROI {pnl(G, .15):+.0%} · days positive {(per > 0).mean():.0%}")
mu, sd, w, pr = fit(Y)
import json
P("PENNY " + json.dumps(dict(F=F, mu=[round(float(x), 5) for x in mu], sd=[round(float(x), 5) for x in sd], w=[round(float(x), 5) for x in w],
                             q50=round(float(np.quantile(pr(Y), .5)), 4), q75=round(float(np.quantile(pr(Y), .75)), 4), q90=round(float(np.quantile(pr(Y), .9)), 4)), separators=(",", ":")))
