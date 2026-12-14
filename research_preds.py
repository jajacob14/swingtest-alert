"""📝 Every lean the sheets showed, graded (read-only, 2026-12-09). User: "even if the window is skipped include … the
indications or calls predicted … for further backtesting and improving models". pred_log.csv.gz has one row per market
per sheet minute: status (call / holding / lock / in play / skip: why), predicted side, model %, Kalshi mid, the ask
for that side, minutes left, and whether the side won. Tables: how often each status was right, and the P&L per $ if
you had bought the predicted side at that moment (ask + taker fee, held to the close), by minutes left, by model % and
by Kalshi price — the raw material for choosing where calls should (and shouldn't) come from."""
import time, numpy as np, pandas as pd, kalshi_whale as K
P = lambda *a: print(*a, flush=True)
d = K.read_gz(f"{K.DATA}/pred_log.csv.gz", list(K.PRED_COLS))
for k in ("t", "t1", "tl", "up", "p", "mid", "px", "won"): d[k] = pd.to_numeric(d[k], errors="coerce")
d = d.dropna(subset=["won", "up"])
if not len(d): P(f"{K.PROFILE}: no graded predictions yet (pred_log.csv.gz starts 2026-12-09)"); raise SystemExit
d["ps"] = np.where(d.up == 1, d.p, 1 - d.p); d["ms"] = np.where(d.up == 1, d["mid"], 1 - d["mid"])
d["st0"] = d.st.astype(str).str.split(":").str[0]; now = time.time()
P(f"{K.PROFILE}: {len(d):,} graded predictions · {d.tk.nunique():,} market-windows · since "
  f"{pd.to_datetime(d.t.min(), unit='s', utc=True).tz_convert('America/New_York'):%m-%d %H:%M} ET")
def row(nm, g):
    b = g.dropna(subset=["px"]); co = b.px + K.feev(b.px)
    pl = f" · bought at the ask: paid {b.px.mean() * 100:.0f}¢, P&L {(b.won - co).sum() / co.sum():+.1%}/$" if len(b) else ""
    return f"  {nm:34s} n={len(g):5d} · right {g.won.mean():5.1%} · model said {g.ps.mean():.0%} · Kalshi {g.ms.mean() * 100:.0f}¢{pl}"
R = lambda nm, g: P(row(nm, g)) if len(g) else None
for days in (1, 7):
    x = d[d.t > now - days * 86400]
    if not len(x): continue
    P(f"\n── last {days}d by status")
    for k, g in x.groupby("st"): R(k, g)
    R("ALL", x)
    P(f"\n── last {days}d · in play + skipped only, by minutes left")
    y = x[x.st0.isin(["in play", "skip"])]
    for lo, hi in ((0, 5), (5, 7), (7, 10), (10, 12.5), (12.5, 16)): R(f"{lo}-{hi} min left", y[(y.tl >= lo) & (y.tl < hi)])
    P(f"── last {days}d · in play + skipped, by model %")
    for lo, hi in ((.5, .6), (.6, .7), (.7, .8), (.8, .85), (.85, .9), (.9, .95), (.95, 1.01)): R(f"model {lo:.0%}-{hi:.0%}", y[(y.ps >= lo) & (y.ps < hi)])
    P(f"── last {days}d · in play + skipped, by Kalshi price for the side")
    for lo, hi in ((0, .6), (.6, .7), (.7, .8), (.8, .86), (.86, .9), (.9, .95), (.95, 1.01)): R(f"Kalshi {lo * 100:.0f}-{hi * 100:.0f}¢", y[(y.ms >= lo) & (y.ms < hi)])
    P(f"── last {days}d · model vs Kalshi disagree (model ≥10 pts more sure than the price)")
    R("model ≥ Kalshi + 10 pts", y[y.ps >= y.ms + 0.10]); R("otherwise", y[y.ps < y.ms + 0.10])

# 📈 2026-12-14: every graded lean split by the CLOSED 4h/1h chart trend at that moment (trend.py), so the chart reads the
# sheets now show get tabulated the same way as everything else.
try:
    import trend as T
    x = d[d.t > now - 7 * 86400].copy(); parts = []
    for c, g in x.groupby("c"):
        a, b = g.t.min() - 600 * 3600, g.t.max() + 3600
        h = T.hourly_coinbase(K.SPOT[c], a, b) if K.CRYPTO and K.SPOT.get(c) else T.hourly_yahoo(T.YF[c], days=60) if c in T.YF else None
        if h is None or len(h) < 220: continue
        g = g.sort_values("t")
        for tf, cd in (("4h", T.to_4h(h, K.CRYPTO)), ("1h", T.to_1h(h))):
            cd = T.indicators(cd); i = np.searchsorted(cd.te.values, g.t.values, side="right") - 1
            g[f"{tf}_tr"] = np.where(i >= 50, cd.trend.values[np.clip(i, 0, len(cd) - 1)], None)
        parts.append(g)
    if parts:
        x = pd.concat(parts, ignore_index=True)
        for tf in ("4h", "1h"):
            tr = x[f"{tf}_tr"].map({"bullish": 1, "bearish": -1}).fillna(0); sd = np.where(x.up == 1, 1, -1)
            x[f"{tf}_rel"] = np.where(tr == 0, "mixed", np.where(tr == sd, "WITH", "AGAINST"))
        P("\n── last 7d · by the closed-candle chart trend at that moment (WITH = trend points the predicted side's way)")
        for st_nm, y in (("calls/holds/locks", x[x.st0.isin(["call", "holding", "lock", "flipped"])]), ("in play + skipped", x[x.st0.isin(["in play", "skip"])])):
            for tf in ("4h", "1h"):
                for rel in ("WITH", "AGAINST", "mixed"): R(f"{st_nm} · {tf} {rel}", y[y[f"{tf}_rel"] == rel])
except Exception as e: P(f"\n(chart-trend split skipped: {e})")
