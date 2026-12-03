"""🔐 Crypto 'far from flipping' rule, stability check (read-only). One pick per window: the first minute with 3-8 min
left where the leading side's coin is ≥ Z volatility-moves past the strike and the leader costs ≤ CAP. Held to the
close, taker fee. Broken down by month, by first/second half of days, by coin, by price; daily P&L, worst day, longest
losing run, and the running total for 1 contract per pick."""
import numpy as np, pandas as pd, kalshi_whale as K
P = lambda *a: print(*a, flush=True)
tf = lambda a: 0.07 * np.clip(a, .01, .99) * (1 - np.clip(a, .01, .99))
kd = pd.concat([K.kcols(K.load_k(m)) for m in K.COMMS], ignore_index=True)
for c in ("up", "mid", "tl", "bid", "ask", "spx", "ssv", "strike", "dmid3", "sr3"): kd[c] = pd.to_numeric(kd[c], errors="coerce") if c in kd else np.nan
kd = kd.dropna(subset=["up", "mid", "tl", "bid", "ask"]); kd["mkt"] = kd.ticker.map(K.comm_of)
kd["zd"] = (np.log(kd.spx / kd.strike) / (kd.ssv.clip(lower=1e-5) * np.sqrt((kd.tl - 0.5).clip(lower=0.25)))).replace([np.inf, -np.inf], np.nan)
L = kd[(kd.tl >= 3) & (kd.tl <= 8)].copy(); up = L.mid >= 0.5; s = np.where(up, 1, -1)
X = pd.DataFrame(dict(tk=L.ticker, mkt=L.mkt, cl=L.cl, tl=L.tl, px=np.where(up, L.ask, 1 - L.bid), z=L.zd * s, kt=L.dmid3 * s, st=L.sr3 * s,
                      won=(up == (L.up == 1)).astype(float))).dropna(subset=["z"])
X["day"] = pd.to_datetime(X.cl, unit="s").dt.tz_localize("UTC").dt.tz_convert("America/New_York").dt.date
X["mon"] = pd.to_datetime(X.cl, unit="s").dt.strftime("%Y-%m"); days = sorted(X.day.unique()); half = days[len(days) // 2]
pl = lambda G: G.won - G.px - tf(G.px); roi = lambda G: pl(G).sum() / max((G.px + tf(G.px)).sum(), 1e-9)
def run(G):
    lose = (G.sort_values("cl").won == 0).astype(int).to_numpy(); r = m = 0
    for v in (G.sort_values("cl").won.to_numpy()):
        r = r + 1 if v == 0 else 0; m = max(m, r)
    return m
P(f"{K.PROFILE}: {X.tk.nunique():,} windows with spot data · {len(days)} days ({days[0]} → {days[-1]})")
for z in (2.0, 2.5):
    for cap in (0.97, 0.96, 0.95):
        G = X[(X.z >= z) & (X.px <= cap) & (X.px >= 0.80)].sort_values("tl", ascending=False).groupby("tk").head(1)
        if len(G) < 40: continue
        d = G.groupby("day").apply(lambda x: pl(x).sum())
        cum = d.cumsum(); dd = (cum.cummax() - cum).max()
        P(f"\n== z ≥ {z}, leader 80-{cap * 100:.0f}¢, 3-8 min left: {len(G):,} picks (~{len(G) / len(days):.1f}/day) · won {G.won.mean():.2%} vs paid {G.px.mean():.2%} · "
          f"ROI {roi(G):+.2%} · lost {int((1 - G.won).sum())} · total {pl(G).sum():+.2f}$/contract ==")
        P(f"  first half {roi(G[G.day < half]):+.2%} (n {int((G.day < half).sum())}) · second half {roi(G[G.day >= half]):+.2%} (n {int((G.day >= half).sum())})")
        P("  by month: " + " · ".join(f"{k} {roi(x):+.1%} won {x.won.mean():.1%} (n {len(x)})" for k, x in G.groupby("mon")))
        P("  by coin: " + " · ".join(f"{k} {roi(x):+.1%} (n {len(x)}, lost {int((1 - x.won).sum())})" for k, x in G.groupby("mkt")))
        P("  by price: " + " · ".join(f"{k} {roi(x):+.1%} won {x.won.mean():.1%} (n {len(x)})" for k, x in G.groupby(pd.cut(G.px, [0, .9, .93, .95, .97]), observed=True)))
        P("  trend agrees (Kalshi 3-min move toward the leader): " + " · ".join(f"{nm} {roi(x):+.1%} won {x.won.mean():.1%} (n {len(x)})"
                                                                              for nm, x in (("yes", G[G.kt > 0]), ("flat/against", G[G.kt <= 0])) if len(x)))
        P(f"  days positive {(d > 0).mean():.0%} · worst day {d.min():+.2f}$ · best {d.max():+.2f}$ · worst drawdown {dd:.2f}$ per contract · longest losing run {run(G)}")
