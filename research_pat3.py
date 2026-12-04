"""⏰ Time-pattern picks, sharpened (read-only). User 2026-12-04: pattern picks feel like coin flips — when one is sent it
should be well above 50/50. Every stored window (months): for each pattern cell (market × start hour × side, the live
ones and the strongest candidates), WHEN to buy and WHEN to skip:
  entry at 12 / 10 / 8 / 6 min left (later = Kalshi has seen more, but the price is higher),
  and only if Kalshi already leans the pattern's way at entry (side ≥ 50¢), or it has moved its way over the last
  3 min, or both; also weekday vs weekend.
Each rule is scored separately on the older 60% of days and the newer 40% (must hold in both): how often the side won,
average price, and P&L per $ at the ask + taker fee held to the close. A rule only helps if it wins MORE often than
its price in both halves AND makes money in both."""
import numpy as np, pandas as pd, kalshi_whale as K
P = lambda *a: print(*a, flush=True)
fee = lambda a: np.ceil(7 * np.clip(a, .01, .99) * (1 - np.clip(a, .01, .99)) - 1e-9) / 100
D = pd.concat([K.kcols(K.load_k(m)) for m in K.COMMS], ignore_index=True)
for c in ("tl", "mid", "bid", "ask", "up", "cl", "dmid3"): D[c] = pd.to_numeric(D[c], errors="coerce")
D = D.dropna(subset=["tl", "mid", "bid", "ask", "up", "cl"]); D = D[(D.tl >= 4) & (D.tl <= 14.6)].copy()
D["mkt"] = D.ticker.map(K.comm_of); D["tlr"] = D.tl.round().astype(int)
st = pd.to_datetime(D.cl - 900, unit="s", utc=True).dt.tz_convert("America/New_York")
D["hour"], D["wd"], D["day"] = st.dt.hour, st.dt.dayofweek < 5, st.dt.date
days = sorted(D.day.unique()); cut = days[int(len(days) * 0.6)]; D["half"] = np.where(D.day < cut, "old", "new")
P(f"{K.PROFILE}: {D.ticker.nunique():,} windows · {len(days)} days ({days[0]} → {days[-1]}) · halves split at {cut}")
CELLS = ([("BTC", 9, 0), ("ETH", 9, 0), ("SOL", 9, 0), ("XRP", 9, 0), ("DOGE", 9, 0), ("ALL", 9, 0)] if K.CRYPTO else
         [("PLATINUM", 2, 0), ("PLATINUM", 19, 0), ("PALLADIUM", 10, 0), ("PALLADIUM", 9, 0), ("ALL", 17, 1), ("WTI", 17, 1), ("BRENT", 17, 1),
          ("GOLD", 17, 1), ("SILVER", 17, 1), ("NATGAS", 17, 1), ("COPPER", 17, 1)])
RULES = {"any": lambda x: np.ones(len(x), bool), "leans its way": lambda x: x.px >= 0.50, "moving its way (3m)": lambda x: x.mom > 0,
         "leans + moving": lambda x: (x.px >= 0.50) & (x.mom > 0), "against it (fade)": lambda x: x.px < 0.45, "≤60¢": lambda x: x.px <= 0.60}
def stats(x):
    if not len(x): return None
    co = x.px + fee(x.px); return len(x), x.won.mean(), x.px.mean(), (x.won - co).sum() / co.sum()
best = []
for mkt, h, side_up in CELLS:
    base = D[(D.hour == h) & ((D.mkt == mkt) | (mkt == "ALL"))]
    if K.CRYPTO: base = base[base.wd]                         # live crypto pattern is weekdays only
    P(f"\n== {mkt} {h}:00 ET windows · buy {'UP' if side_up else 'DOWN'} ==")
    for e in (12, 10, 8, 6):
        x = base[base.tlr == e].sort_values("tl").groupby("ticker").head(1).copy()
        if len(x) < 40: continue
        s = 1 if side_up else -1
        x["px"] = x.ask if side_up else 1 - x.bid; x["won"] = (x.up == (1 if side_up else 0)).astype(float); x["mom"] = x.dmid3.fillna(0) * s
        for nm, f in RULES.items():
            y = x[f(x)]; a, b = stats(y[y.half == "old"]), stats(y[y.half == "new"])
            if not a or not b or a[0] < 25 or b[0] < 15: continue
            ok = a[3] > 0 and b[3] > 0 and a[1] > a[2] and b[1] > b[2]
            P(f"  {e:2d} min left · {nm:20s} old n {a[0]:4d} won {a[1]:.0%} @ {a[2] * 100:.0f}¢ {a[3]:+6.1%} | new n {b[0]:4d} won {b[1]:.0%} @ {b[2] * 100:.0f}¢ {b[3]:+6.1%}" + ("  ✅" if ok else ""))
            if ok: best.append((min(a[3], b[3]), mkt, h, e, nm, a, b))
P("\n== rules that win more than their price AND make money in both halves (sorted by the weaker half) ==")
for r in sorted(best, key=lambda z: -z[0])[:25]:
    _, mkt, h, e, nm, a, b = r
    P(f"  {mkt} {h}:00 · {e} min left · {nm}: won {a[1]:.0%}/{b[1]:.0%} at {a[2] * 100:.0f}/{b[2] * 100:.0f}¢ · P&L {a[3]:+.1%}/{b[3]:+.1%} · n {a[0]}/{b[0]}")
