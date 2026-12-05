"""⏱ When inside each 15-min window do prices swing and flip? (read-only, 2026-12-05). User: only push extra when it's a
necessary quick call / projected flip / lock, and put the call-sheet times just BEFORE the moments markets usually change
or flip, so there's time to jump in. From every stored window's minute quotes (Kalshi mid), by minutes left:
  leader flips (the side ≥50¢ changes from one minute to the next) · big moves (|Δmid| ≥ 15¢ in a minute) ·
  mean |Δmid| · a ≥80¢ favorite falling under 50¢ within the next 3 min · concurrent: ≥3 coins flipping the same minute.
Also by ET hour of day and window start (:00/:15/:30/:45): which windows swing most. Halves (older/newer days) must agree."""
import numpy as np, pandas as pd, kalshi_whale as K
P = lambda *a: print(*a, flush=True)
D = pd.concat([K.load_k(m).assign(c=m) for m in K.COMMS], ignore_index=True)
for k in ("ts", "bid", "ask"): D[k] = pd.to_numeric(D[k], errors="coerce")
D = D.dropna(subset=["ts", "bid", "ask", "close"]); D["cl"] = D.close.map(K.ts_of)
D["tl"] = ((D.cl - D.ts) / 60).round().astype(int); D = D[(D.tl >= 0) & (D.tl <= 14)]
D = D.sort_values(["ticker", "ts"]).drop_duplicates(["ticker", "tl"], keep="last"); D["mid"] = (D.bid + D.ask) / 2
st = pd.to_datetime(D.cl - 900, unit="s", utc=True).dt.tz_convert("America/New_York")
D["hour"], D["qm"], D["day"] = st.dt.hour, st.dt.minute, st.dt.date
days = sorted(D.day.unique()); cut = days[len(days) // 2]; D["half"] = np.where(D.day < cut, "old", "new")
g = D.groupby("ticker")
D["pm"] = g["mid"].shift(1); D["ptl"] = g["tl"].shift(1)
D = D[D.ptl == D.tl + 1].copy()                                     # consecutive minutes only
D["dm"] = (D["mid"] - D.pm).abs(); D["flip"] = ((D["mid"] >= .5) != (D.pm >= .5)).astype(int); D["big"] = (D.dm >= .15).astype(int)
# favorite ≥80¢ at minute tl that is under 50¢ at any of the next 3 minutes
W = D.pivot_table(index="ticker", columns="tl", values="mid")
fav = []
for t in range(14, 3, -1):
    if t not in W or t - 3 not in W: continue
    a = W[t]; side_up = a >= .5; s = np.where(side_up, a, 1 - a)
    nxt = W[[x for x in (t - 1, t - 2, t - 3) if x in W]]; ns = np.where(side_up.to_numpy()[:, None], nxt, 1 - nxt)
    m = (s >= .8) & ~np.isnan(ns).all(1); fav.append((t, int(m.sum()), float(np.nanmin(ns[m], 1).__lt__(.5).mean()) if m.sum() else np.nan))
P(f"{K.PROFILE}: {D.ticker.nunique():,} windows · {len(days)} days ({days[0]} → {days[-1]})")
P("\n== by minutes left (the minute ENDING at that mark): flips / big moves / mean move — old half | new half")
for t in range(13, -1, -1):
    r = []
    for h in ("old", "new"):
        x = D[(D.tl == t) & (D.half == h)]
        r.append(f"flip {x.flip.mean():5.1%} big {x.big.mean():5.1%} |Δ| {x.dm.mean() * 100:4.1f}¢")
    P(f"  {t + 1:2d}→{t:2d} min left: " + " | ".join(r))
P("\n== a ≥80¢ favorite falls under 50¢ within the next 3 min, by minutes left when it was ≥80¢")
for t, n, r in fav: P(f"  {t:2d} min left: {r:5.1%} of {n:,}")
# concurrent flips: same window close, how many coins flipped in the same minute
cc = D.groupby(["cl", "tl"]).agg(n=("flip", "size"), f=("flip", "sum")).reset_index(); cc = cc[cc.n >= 4]
P("\n== concurrent: share of (window, minute) where ≥3 coins flipped together · avg coins flipping")
P("  " + " · ".join(f"{t + 1}→{t}: {(x.f >= 3).mean():.1%} ({x.f.mean():.2f})" for t in range(13, -1, -1) if len(x := cc[cc.tl == t])))
P("\n== swingiest windows by ET start (mean |Δmid| per minute, 13→3 min left; flips per window) — old | new")
x = D[(D.tl >= 3) & (D.tl <= 12)]
H = x.groupby(["hour", "half"]).agg(dm=("dm", "mean"), fl=("flip", "sum"), w=("ticker", "nunique")).reset_index(); H["fpw"] = H.fl / H.w
hv = H.pivot(index="hour", columns="half", values=["dm", "fpw"])
for h in hv.index:
    P(f"  {h:2d}:00 ET  |Δ| {hv.loc[h, ('dm', 'old')] * 100:4.2f}¢ / {hv.loc[h, ('dm', 'new')] * 100:4.2f}¢ · flips/window {hv.loc[h, ('fpw', 'old')]:.2f} / {hv.loc[h, ('fpw', 'new')]:.2f}")
Q = x.groupby(["qm", "half"]).agg(dm=("dm", "mean"), fl=("flip", "sum"), w=("ticker", "nunique")).reset_index(); Q["fpw"] = Q.fl / Q.w
P("  by quarter: " + " · ".join(f":{int(r.qm):02d} {r.half} |Δ| {r.dm * 100:.2f}¢ flips {r.fpw:.2f}" for r in Q.itertuples()))
