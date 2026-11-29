"""Does the 9 AM ET DOWN pattern hold on weekdays only (US open) or also weekends? Split-half, trading test."""
import numpy as np, pandas as pd, kalshi_whale as K
from datetime import datetime
P = lambda *a: print(*a, flush=True)
fee = lambda a: np.ceil(7 * np.clip(a, .01, .99) * (1 - np.clip(a, .01, .99)) - 1e-9) / 100
D = pd.concat([K.kcols(K.load_k(m)) for m in K.COMMS], ignore_index=True)
D["up"] = pd.to_numeric(D.up, errors="coerce"); D = D.dropna(subset=["up"]); D["tlr"] = D.tl.round().astype(int)
x = D[D.tlr == 12].sort_values("tl").groupby("ticker").first().reset_index()
st = pd.to_datetime(x.cl - 900, unit="s", utc=True).dt.tz_convert("America/New_York")
x["hour"], x["wd"] = st.dt.hour, st.dt.dayofweek < 5; x["mkt"] = x.ticker.map(K.comm_of)
days = np.sort(st.dt.date.unique()); cut = days[int(len(days) * .7)]; x["half"] = np.where(st.dt.date < cut, "old", "new")
x["px"] = (1 - x.bid).clip(.01, .99); x["won"] = (x.up == 0).astype(float); x["pl"] = x.won - x.px - fee(x.px)
for h in sorted(set([9] + ([17] if not K.CRYPTO else []))):
    for wd, nm in ((True, "weekdays"), (False, "weekends")):
        for coin in ([None, "BTC"] if K.CRYPTO else [None]):
            y = x[(x.hour == h) & (x.wd == wd) & ((x.mkt == coin) if coin else True)]
            r = [f"n {len(z):4d} DOWN won {z.won.mean():.0%} paid {z.px.mean() * 100:.0f}¢ ROI {z.pl.sum() / (z.px + fee(z.px)).sum():+.1%}" if len(z) else "n 0"
                 for z in (y[y.half == "old"], y[y.half == "new"])]
            P(f"{K.PROFILE} {h:02d}:00 {nm:8s} {coin or 'all':4s}: {r[0]}  →  {r[1]}")
