"""📍 Demand/supply zones and 'trend confirmed' timing (read-only, crypto: needs the coin's own minute prices).

1. Confirmed: the first minute in a window the coin is ≥ Z volatility-moves past the strike (zd), by when that happens
   (12-14 / 10-12 / 8-10 / 5-8 / 3-5 min left): buy the leading side at the ask + taker fee, hold to the close.
   Does it win more often than its price? (= is buying the moment it 'turns' worth it, and from how early.)
2. Zones: swing lows (demand) and swing highs (supply) of the coin's minute price over the last 6 h, a swing being the
   lowest/highest price within ±15 min (only known 15 min later, so no peeking). A protective zone sits between the
   price and the strike (UP: a demand level under the price but above the strike; DOWN: a supply level above the price
   but below the strike) — the price must break through it to flip. Does the leader win more when protected?
Each window counted once per rule (its first qualifying minute). Halves = older vs newer days (must hold in both)."""
import numpy as np, pandas as pd, kalshi_whale as K
P = lambda *a: print(*a, flush=True)
tf = lambda a: np.ceil(7 * np.clip(a, .01, .99) * (1 - np.clip(a, .01, .99)) - 1e-9) / 100
assert K.CRYPTO, "crypto only (zones need the coin's own price)"
kd = pd.concat([K.kcols(K.load_k(m)) for m in K.COMMS], ignore_index=True)
for c in ("up", "mid", "tl", "bid", "ask", "spx", "ssv", "strike", "ts", "cl"): kd[c] = pd.to_numeric(kd[c], errors="coerce")
kd = kd.dropna(subset=["up", "mid", "tl", "bid", "ask", "spx", "ssv", "strike"]).sort_values(["ticker", "ts"])
kd = kd[(kd.tl >= 1) & (kd.tl <= 14.6) & (kd.strike > 0) & (kd.spx > 0)].copy(); kd["c"] = kd.ticker.map(K.comm_of)
lead = kd.mid >= 0.5; kd["lup"] = lead
kd["px"] = np.where(lead, kd.ask, 1 - kd.bid); kd["won"] = (lead == (kd.up == 1)).astype(float)
kd["zd"] = (np.log(kd.spx / kd.strike) / (kd.ssv.clip(lower=1e-5) * np.sqrt((kd.tl - 0.5).clip(lower=0.25)))) * np.where(lead, 1, -1)
kd["day"] = pd.to_datetime(kd.cl, unit="s").dt.date; days = sorted(kd.day.unique()); half = days[len(days) // 2]
P(f"{K.PROFILE}: {kd.ticker.nunique():,} windows · {len(days)} days ({days[0]} → {days[-1]}) · halves split at {half}")
roi = lambda G: (G.won - G.px - tf(G.px)).sum() / max((G.px + tf(G.px)).sum(), 1e-9)
def line(G, lab):
    if len(G) < 40: return
    a, b = G[G.day < half], G[G.day >= half]; per = G.groupby("day").apply(roi, include_groups=False)
    P(f"  {lab}: n {len(G):5,} · paid {G.px.mean() * 100:4.1f}¢ · won {G.won.mean():6.2%} · ROI {roi(G):+6.2%} · "
      f"halves {roi(a) if len(a) else np.nan:+.1%} / {roi(b) if len(b) else np.nan:+.1%} · days + {(per > 0).mean():.0%} · lost {int((1 - G.won).sum())}")
first = lambda G: G.sort_values("tl", ascending=False).groupby("ticker").head(1)

P("\n== 1. buy the moment it's confirmed (first minute zd ≥ Z in the band; leader ≤ 97¢) ==")
for z in (1.0, 1.5, 2.0, 2.5, 3.0):
    for lo, hi in ((12, 14.6), (10, 12), (8, 10), (5, 8), (3, 5)):
        G = kd[(kd.zd >= z) & (kd.px <= 0.97)]; G = first(G); G = G[(G.tl >= lo) & (G.tl < hi)]
        line(G, f"z ≥ {z:.1f} first reached {lo:g}-{hi:g} min left")

# ---- zones from the coin's own minute prices
def pivots(c):
    s = K.read_gz(f"{K.DATA}/spot_{c}.csv.gz", ["ts", "px"])
    s["ts"] = pd.to_numeric(s.ts, errors="coerce"); s["px"] = pd.to_numeric(s.px, errors="coerce")
    s = s.dropna().sort_values("ts").drop_duplicates("ts").set_index("ts").px
    if not len(s): return np.array([]), np.array([]), np.array([])
    s = s.reindex(np.arange(s.index.min(), s.index.max() + 60, 60)).interpolate(limit=5)
    W = 31; lo = s.rolling(W, center=True, min_periods=W).min(); hi = s.rolling(W, center=True, min_periods=W).max()
    pl = s[(s == lo)].dropna(); ph = s[(s == hi)].dropna()
    t = np.concatenate([pl.index + 15 * 60, ph.index + 15 * 60]); lv = np.concatenate([pl.values, ph.values])
    ty = np.concatenate([np.ones(len(pl)), -np.ones(len(ph))]); o = np.argsort(t)
    return t[o], lv[o], ty[o]
H = 6 * 3600; prot = np.zeros(len(kd)); near = np.full(len(kd), np.nan); kd = kd.reset_index(drop=True)
for c, g in kd.groupby("c"):
    t, lv, ty = pivots(c)
    if not len(t): continue
    i0 = np.searchsorted(t, g.ts.to_numpy() - H); i1 = np.searchsorted(t, g.ts.to_numpy(), side="right")
    for r, a, b, sp, st, up, sv in zip(g.index, i0, i1, g.spx.to_numpy(), g.strike.to_numpy(), g.lup.to_numpy(), g.ssv.to_numpy()):
        L, T = lv[a:b], ty[a:b]
        if up: m = (T == 1) & (L > st) & (L < sp)        # demand between the strike and the price
        else: m = (T == -1) & (L < st) & (L > sp)       # supply between the price and the strike
        prot[r] = m.sum()
        # wrong-side zone right in front: UP with a supply level just above the price (cap), DOWN with demand just below
        w = (T == -1) & (L > sp) if up else (T == 1) & (L < sp)
        if w.any(): near[r] = (np.abs(np.log(L[w] / sp)).min()) / max(sv, 1e-5)
kd["prot"] = prot; kd["cap"] = near
P(f"\nzones: {np.mean(kd.prot > 0):.0%} of minutes have ≥1 protective zone between the price and the strike")

P("\n== 2. leader 60-95¢, 3-12 min left: protected by a zone vs not (first qualifying minute per window) ==")
B = kd[(kd.px >= 0.60) & (kd.px <= 0.95) & (kd.tl >= 3) & (kd.tl <= 12)]
for lo_, hi_ in ((0.60, 0.80), (0.80, 0.95)):
    X = B[(B.px >= lo_) & (B.px < hi_)]
    line(first(X), f"{lo_ * 100:.0f}-{hi_ * 100:.0f}¢ any")
    line(first(X[X.prot == 0]), f"{lo_ * 100:.0f}-{hi_ * 100:.0f}¢ no zone")
    line(first(X[X.prot >= 1]), f"{lo_ * 100:.0f}-{hi_ * 100:.0f}¢ ≥1 zone")
    line(first(X[X.prot >= 2]), f"{lo_ * 100:.0f}-{hi_ * 100:.0f}¢ ≥2 zones")
    line(first(X[X.cap < 0.5]), f"{lo_ * 100:.0f}-{hi_ * 100:.0f}¢ wrong-side zone within 0.5 vol")

P("\n== 3. confirmed + zone: first minute zd ≥ Z with ≥1 protective zone (leader ≤ 97¢) ==")
for z in (1.5, 2.0, 2.5):
    for lo, hi in ((8, 14.6), (5, 8), (3, 5)):
        G = first(kd[(kd.zd >= z) & (kd.px <= 0.97) & (kd.prot >= 1)]); G = G[(G.tl >= lo) & (G.tl < hi)]
        line(G, f"z ≥ {z:.1f} + zone, {lo:g}-{hi:g} min left")
        G = first(kd[(kd.zd >= z) & (kd.px <= 0.97) & (kd.prot == 0)]); G = G[(G.tl >= lo) & (G.tl < hi)]
        line(G, f"z ≥ {z:.1f} no zone, {lo:g}-{hi:g} min left")
P("\n  by coin (z ≥ 2.0 first reached 5-12 min left, ≤97¢):")
G = first(kd[(kd.zd >= 2.0) & (kd.px <= 0.97)]); G = G[(G.tl >= 5) & (G.tl < 12)]
for c, x in G.groupby("c"): line(x, c)
