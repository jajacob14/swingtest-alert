"""🔐 'Lock forming' (read-only, 2026-12-05). User: a market that is a lock or TRENDING to be a lock can be its own push.
The tested 🔐 rule fires with 3-8 min left (coin ≥2.5 typical moves past the strike, leader 80-97¢). Can it be spotted
earlier and cheaper? At 8-11 min left: the leader's coin is ≥ Zf moves past the strike AND further than 2 min ago (pulling
away) AND Kalshi agrees (leader ≥ LO). One pick per window (the first such minute), held to the close, ask + taker fee.
Reported: won vs paid, P&L per $, how many went on to meet the real 🔐 rule, older vs newer half of days, by coin."""
import numpy as np, pandas as pd, kalshi_whale as K
P = lambda *a: print(*a, flush=True)
tf = lambda a: 0.07 * np.clip(a, .01, .99) * (1 - np.clip(a, .01, .99))
kd = pd.concat([K.kcols(K.load_k(m)) for m in K.COMMS], ignore_index=True)
for c in ("up", "mid", "tl", "bid", "ask", "spx", "ssv", "strike", "dmid3"): kd[c] = pd.to_numeric(kd[c], errors="coerce") if c in kd else np.nan
kd = kd.dropna(subset=["up", "mid", "tl", "bid", "ask"]); kd["mkt"] = kd.ticker.map(K.comm_of)
kd["zd"] = (np.log(kd.spx / kd.strike) / (kd.ssv.clip(lower=1e-5) * np.sqrt((kd.tl - 0.5).clip(lower=0.25)))).replace([np.inf, -np.inf], np.nan)
kd = kd.dropna(subset=["zd"]).sort_values(["ticker", "tl"], ascending=[True, False])
kd["z2"] = kd.groupby("ticker").zd.shift(2)                               # 2 minutes earlier
up = kd["mid"] >= 0.5; s = np.where(up, 1, -1)
kd["z"], kd["zp"], kd["px"] = kd.zd * s, kd.z2 * s, np.where(up, kd.ask, 1 - kd.bid); kd["won"] = (up == (kd.up == 1)).astype(float)
kd["day"] = pd.to_datetime(kd.cl, unit="s").dt.tz_localize("UTC").dt.tz_convert("America/New_York").dt.date
days = sorted(kd.day.unique()); half = days[len(days) // 2]
lk = kd[(kd.tl >= 3) & (kd.tl <= 8) & (kd.z >= 2.5) & (kd.px >= .80) & (kd.px <= .97)].groupby("ticker").head(1)
lock_set = set(lk.ticker)
roi = lambda G: float((G.won - G.px - tf(G.px)).sum() / max((G.px + tf(G.px)).sum(), 1e-9))
P(f"{K.PROFILE}: {kd.ticker.nunique():,} windows with spot · {len(days)} days · the real 🔐 rule: {len(lk):,} picks, won {lk.won.mean():.2%} @ {lk.px.mean() * 100:.1f}¢, {roi(lk):+.2%}/$")
for zf in (1.5, 1.8, 2.0, 2.2):
    for lo in (0.70, 0.75, 0.80):
        G = kd[(kd.tl >= 8) & (kd.tl <= 11) & (kd.z >= zf) & (kd.z > kd.zp) & (kd.px >= lo) & (kd.px <= 0.92)].groupby("ticker").head(1)
        if len(G) < 60: continue
        a, b = G[G.day < half], G[G.day >= half]; became = G.ticker.isin(lock_set).mean()
        ok = roi(a) > 0 and roi(b) > 0 and a.won.mean() > (a.px + tf(a.px)).mean() and b.won.mean() > (b.px + tf(b.px)).mean()
        P(f"  z≥{zf} pulling away, leader ≥{lo * 100:.0f}¢ (≤92¢), 8-11 min left: n {len(G):,} ({len(G) / len(days):.1f}/day) · won {G.won.mean():.1%} @ {G.px.mean() * 100:.1f}¢ "
          f"· {roi(G):+.2%}/$ · older {roi(a):+.1%} (won {a.won.mean():.1%}) · newer {roi(b):+.1%} (won {b.won.mean():.1%}) · became a 🔐 {became:.0%}" + ("  ✅" if ok else ""))
        if ok and zf >= 1.8 and lo == 0.80:
            P("     by coin: " + " · ".join(f"{k} {roi(x):+.1%} (n {len(x)}, lost {int((1 - x.won).sum())})" for k, x in G.groupby("mkt")))
