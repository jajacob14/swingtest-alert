"""Dell LAG rule (DOWN · 4-8 min left · ask 40-70¢ · model − ask ≥ 5¢, first pick per window) per coin, from pred_log."""
import os, sys, math
import numpy as np, pandas as pd
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); import kalshi_whale as K
P = lambda *a: print(*a, flush=True)
fee = lambda a: np.ceil(np.round(7 * np.clip(a, .01, .99) * (1 - np.clip(a, .01, .99)), 6)) / 100
q = K.read_gz(f"{K.DATA}/pred_log.csv.gz", list(K.PRED_COLS))
for k in ("t", "t1", "tl", "up", "p", "mid", "px", "won"): q[k] = pd.to_numeric(q[k], errors="coerce")
q = q.dropna(subset=["won", "up", "px", "p"]); q = q[~q.st.astype(str).str.startswith(("holding", "flipped", "lock"))]
q["fs"] = np.where(q.up == 1, q.p, 1 - q.p); q["disc"] = q.fs - q.px
X = q[(q.up == 0) & (q.tl >= 4) & (q.tl <= 8) & (q.px >= .40) & (q.px <= .70)]
X["day"] = pd.to_datetime(X.t, unit="s").dt.date; days = sorted(q.assign(day=pd.to_datetime(q.t, unit="s").dt.date).day.unique()); half = days[len(days) // 2]
P(f"{K.PROFILE}: {len(days)} days {days[0]} → {days[-1]}, split at {half}")
def r(G):
    if not len(G): return "n 0"
    co = G.px + fee(G.px); return f"n {len(G):3d} right {G.won.mean():5.1%} paid {G.px.mean() * 100:3.0f}¢ {((G.won - co).sum() / co.sum()):+6.1%}/$"
for th in (0.05, 0.10):
    Y = X[X.disc >= th].sort_values("t").groupby("tk").head(1)
    P(f"\n── gap ≥ {th * 100:.0f}¢ · all coins: {r(Y)} | older {r(Y[Y.day < half])} | newer {r(Y[Y.day >= half])}")
    for c, g in Y.groupby("c"): P(f"  {c:5s} {r(g)} | older {r(g[g.day < half])} | newer {r(g[g.day >= half])}")
P("LAGCOIN DONE")
