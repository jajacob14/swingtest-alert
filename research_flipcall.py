"""🔄 Projected flip (read-only, 2026-12-05). User: push outside the call sheets only for necessary quick / projected FLIP
calls (and locks). Kalshi lags the coin's own price by ~1-2 min, so: the coin has crossed the strike AGAINST Kalshi's
current leader (it's ≥ Zc typical moves on the other side) while Kalshi still prices the leader at 55-80¢. Buy the
other (cheap) side at its ask + taker fee, hold to the close. One pick per window (first such minute, 3-12 min left).
Also: how often Kalshi's lean actually flipped within 3 min. Older vs newer half of days must both make money."""
import numpy as np, pandas as pd, kalshi_whale as K
P = lambda *a: print(*a, flush=True)
tf = lambda a: 0.07 * np.clip(a, .01, .99) * (1 - np.clip(a, .01, .99))
kd = pd.concat([K.kcols(K.load_k(m)) for m in K.COMMS], ignore_index=True)
for c in ("up", "mid", "tl", "bid", "ask", "spx", "ssv", "strike"): kd[c] = pd.to_numeric(kd[c], errors="coerce") if c in kd else np.nan
kd = kd.dropna(subset=["up", "mid", "tl", "bid", "ask"]); kd["mkt"] = kd.ticker.map(K.comm_of)
kd["zd"] = (np.log(kd.spx / kd.strike) / (kd.ssv.clip(lower=1e-5) * np.sqrt((kd.tl - 0.5).clip(lower=0.25)))).replace([np.inf, -np.inf], np.nan)
kd = kd.dropna(subset=["zd"]).sort_values(["ticker", "tl"], ascending=[True, False])
g = kd.groupby("ticker"); kd["m3"] = g["mid"].shift(-3)               # Kalshi mid 3 minutes later
lead_up = kd["mid"] >= 0.5; s = np.where(lead_up, 1, -1); kd["lm"] = np.where(lead_up, kd["mid"], 1 - kd["mid"])
kd["zo"] = -kd.zd * s                                                    # how far the coin is on the OTHER side (+ = against the leader)
kd["px"] = np.where(lead_up, 1 - kd.bid, kd.ask)                         # ask of the other side
kd["won"] = (lead_up != (kd.up == 1)).astype(float); kd["fl3"] = ((kd.m3 >= 0.5) != lead_up).astype(float)
kd["day"] = pd.to_datetime(kd.cl, unit="s").dt.tz_localize("UTC").dt.tz_convert("America/New_York").dt.date
days = sorted(kd.day.unique()); half = days[len(days) // 2]
roi = lambda G: float((G.won - G.px - tf(G.px)).sum() / max((G.px + tf(G.px)).sum(), 1e-9))
P(f"{K.PROFILE}: {kd.ticker.nunique():,} windows with spot · {len(days)} days")
for zc in (0.5, 1.0, 1.5, 2.0):
    for lo, hi in ((0.55, 0.70), (0.55, 0.80), (0.70, 0.80)):
        for tlo, thi in ((3, 6), (6, 9), (9, 12), (3, 12)):
            G = kd[(kd.tl >= tlo) & (kd.tl <= thi) & (kd.zo >= zc) & (kd.lm >= lo) & (kd.lm <= hi)].groupby("ticker").head(1)
            if len(G) < 60: continue
            a, b = G[G.day < half], G[G.day >= half]
            ok = roi(a) > 0 and roi(b) > 0 and len(a) >= 30 and len(b) >= 30
            P(f"  coin ≥{zc} moves past the strike against a {lo * 100:.0f}-{hi * 100:.0f}¢ leader, {tlo}-{thi} min left: n {len(G):,} ({len(G) / len(days):.1f}/day) · "
              f"other side won {G.won.mean():.1%} @ {G.px.mean() * 100:.1f}¢ · {roi(G):+.1%}/$ · older {roi(a):+.1%} newer {roi(b):+.1%} · Kalshi flipped ≤3 min {G.fl3.mean():.0%}" + ("  ✅" if ok else ""))
