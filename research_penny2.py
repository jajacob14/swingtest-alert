"""🪙 1¢ bounce odds by time left (read-only), from the order-book ticks (~2 s): the first time a side can be bought at ≤1¢,
at ANY point in the window — how often does its BID later reach 3/5/10/15/20¢ before the close (how it settles doesn't
matter), how fast, and what selling at each target makes per $ (buy at the ask + taker fee; target not reached → hold to
the close). Falls back to minute data when there aren't enough ticks (commodities), which misses brief spikes.
Prints the table the live bots show on the 🪙 line."""
import json
import numpy as np, pandas as pd, kalshi_whale as K
P = lambda *a: print(*a, flush=True)
tf = lambda a: 0.07 * np.clip(a, .01, .99) * (1 - np.clip(a, .01, .99))
TG = (0.03, 0.05, 0.10, 0.15, 0.20); TB = ((0.25, 1), (1, 3), (3, 6), (6, 9), (9, 15))
res = {}
for m in K.COMMS:
    d = K.load_k(m)
    if len(d): res.update(d.dropna(subset=["up"]).groupby("ticker").agg(up=("up", "first"), close=("close", "first")).to_dict("index"))
def sides(ts, yb, ya, c0, upw, tk, src):
    out = []; tl = (c0 - ts) / 60
    for up in (True, False):
        sa = ya if up else 1 - yb; sb = yb if up else 1 - ya
        i = np.flatnonzero((sa <= 0.01 + 1e-9) & (sa > 0) & (tl >= 0.25) & (tl <= 14.8))
        if not len(i): continue
        i = i[0]; j = np.searchsorted(ts, c0 - 2); fut, ft = sb[i + 1:j], ts[i + 1:j]; best = float(fut.max()) if len(fut) else 0.0
        r = dict(tk=tk, src=src, tl=tl[i], ask=sa[i], best=best, won=float(up == upw))
        for t in TG:
            k = np.flatnonzero(fut >= t - 1e-9); r[f"h{int(t * 100)}"] = float(len(k) > 0); r[f"s{int(t * 100)}"] = (ft[k[0]] - ts[i]) if len(k) else np.nan
        out.append(r)
    return out
T = K.read_gz(f"{K.DATA}/ticks.csv.gz", ["ts", "c", "tk", "yb", "ya"])
for c in ("ts", "yb", "ya"): T[c] = pd.to_numeric(T[c], errors="coerce")
T = T.dropna().sort_values(["tk", "ts"]); T = T[T.tk.isin(res)]
rows = []
for tk, g in T.groupby("tk"):
    r = res[tk]; rows += sides(g.ts.to_numpy(), g.yb.to_numpy(), g.ya.to_numpy(), K.ts_of(r["close"]), float(r["up"]) == 1, tk, "ticks")
X = pd.DataFrame(rows)
if len(X) < 300:
    P(f"only {len(X)} tick sides: using minute data (misses brief spikes, so these odds are LOW)")
    kd = pd.concat([K.kcols(K.load_k(m)) for m in K.COMMS], ignore_index=True)
    for c in ("ts", "bid", "ask", "up"): kd[c] = pd.to_numeric(kd[c], errors="coerce")
    kd = kd.dropna(subset=["ts", "bid", "ask", "up"]).sort_values(["ticker", "ts"]); rows = []
    for tk, g in kd.groupby("ticker"): rows += sides(g.ts.to_numpy(float), g.bid.to_numpy(), g.ask.to_numpy(), float(g.cl.iloc[0]), g.up.iloc[0] == 1, tk, "minutes")
    X = pd.DataFrame(rows)
src = X.src.iloc[0]
def roi(G, t): co = G.ask + tf(G.ask); ex = np.where(G[f"h{int(t * 100)}"] == 1, t, G.won); return (ex - co).sum() / max(co.sum(), 1e-9)
P(f"{K.PROFILE}: {len(X):,} sides that hit ≤1¢ ({src}) · paid {X.ask.mean() * 100:.2f}¢ on average")
P("break-even from 1¢: 3¢ needs 1 in 3 · 5¢ 1 in 5 · 10¢ 1 in 10 · 15¢ 1 in 15 · 20¢ 1 in 20")
tab = {}
for lo, hi in ((0.25, 15),) + TB:
    G = X[(X.tl >= lo) & (X.tl < hi)]
    if len(G) < 30: continue
    P(f"\n  {lo:g}-{hi:g} min left: n {len(G):,}")
    for t in TG:
        h = G[f"h{int(t * 100)}"].mean(); sp = G[f"s{int(t * 100)}"].median()
        P(f"    reached {t * 100:.0f}¢: {h:.1%} (~1 in {1 / h:.0f}) · median {sp:.0f} s after hitting 1¢ · ROI selling there {roi(G, t):+.0%}" if h > 0 else f"    reached {t * 100:.0f}¢: never")
    if (lo, hi) in TB: tab[f"{lo:g}-{hi:g}"] = dict(n=int(len(G)), **{str(int(t * 100)): round(float(G[f"h{int(t * 100)}"].mean()), 4) for t in TG})
P("PENNY2 " + json.dumps(dict(src=src, n=int(len(X)), t=tab), separators=(",", ":")))
