"""📈 4h / 1h chart trends vs the 15-min windows (read-only, 2026-12-14).

For every stored 15-min window, reads the CLOSED 1h and 4h candles at the window's start (no peeking) — EMA20/50 trend,
higher-highs/lows structure, RSI, MACD, textbook candles (engulfing, hammer, shooting star, doji, 3 soldiers/crows),
20-candle breakouts, and the current 4h candle so far — and asks three questions, each on the older 70% of days and
again on the newer 30%:
  A. Does the read beat KALSHI'S PRICE? (UP rate minus Kalshi's 12-min-left price; ✅ = same sign, ≥3 pts, z ≥ 1.5 both halves)
  B. Would buying the side the read points to at the 12-min (and 9-min) ask make money after the taker fee?
  C. Do ⭐-style calls (Kalshi ≥80% at the 14/11/8/5 checks) do better WITH the 4h trend than AGAINST it? Same for the
     bot's real calls (calls2_log, setup score ≥ gate).
Crypto candles: Coinbase hourly, 4h on 00/04/../20 UTC. Commodity candles: Yahoo futures hourly, 4h on the CME session."""
import numpy as np, pandas as pd, kalshi_whale as K, trend as T
from datetime import datetime
P = lambda *a: print(*a, flush=True)
fee = lambda a: np.ceil(7 * np.clip(a, .01, .99) * (1 - np.clip(a, .01, .99)) - 1e-9) / 100

D = pd.concat([K.kcols(K.load_k(m)) for m in K.COMMS], ignore_index=True)
D = D[(D.tl >= 0.5) & (D.tl <= 15)].copy(); D["mkt"] = D.ticker.map(K.comm_of)
D["up"] = pd.to_numeric(D.up, errors="coerce"); D = D.dropna(subset=["up"]); D["tlr"] = D.tl.round().astype(int)
W = D.groupby("ticker").agg(mkt=("mkt", "first"), cl=("cl", "first"), up=("up", "first"))
for t in (14, 12, 11, 9, 8, 5):
    r = D[D.tlr == t].sort_values("tl").groupby("ticker")[["mid", "bid", "ask"]].first()
    W = W.join(r.rename(columns=lambda c: f"{c}{t}"))
W = W.dropna(subset=["mid12"]).reset_index()
W["t0"] = W.cl.astype("int64") - 900
days = np.sort(W.cl.map(lambda t: datetime.fromtimestamp(t).date()).unique()); cut = days[int(len(days) * 0.7)]
W["half"] = np.where(W.cl.map(lambda t: datetime.fromtimestamp(t).date()) < cut, "old", "new")
P(f"{K.PROFILE}: {len(W):,} windows · {len(days)} days ({days[0]} → {days[-1]}) · split at {cut}")

# ---- candles + reads at each window start
parts = []
for m, g in W.groupby("mkt"):
    a, b = int(g.t0.min()) - 70 * 86400, int(g.cl.max()) + 3600
    if K.CRYPTO:
        if not K.SPOT.get(m): P(f"  {m}: no Coinbase product, skipped"); continue
        h = T.hourly_coinbase(K.SPOT[m], a, b)
    else:
        if m not in T.YF: continue
        try: h = T.hourly_yahoo(T.YF[m], days=int((b - a) / 86400) + 5)
        except Exception as e: P(f"  {m}: Yahoo failed ({e})"); continue
    if len(h) < 300: P(f"  {m}: only {len(h)} hourly candles, skipped"); continue
    c4, c1 = T.indicators(T.to_4h(h, K.CRYPTO)), T.indicators(T.to_1h(h))
    g = g.copy()
    for tf, cd in (("4h", c4), ("1h", c1)):
        te = cd.te.values; i = np.searchsorted(te, g.t0.values, side="right") - 1; ok = i >= 50
        ii = np.clip(i, 0, len(cd) - 1); R = cd.iloc[ii].reset_index(drop=True)
        for k in ("trend", "struct", "pat", "brk", "col"): g[f"{tf}_{k}"] = np.where(ok, R[k].values, None)
        g[f"{tf}_rsi"] = np.where(ok, R.rsi.values, np.nan); g[f"{tf}_macd"] = np.where(ok, np.sign(R.macd.values), np.nan)
        g[f"{tf}_lean"] = np.where(ok, [T.lean(r) for _, r in R.iterrows()], np.nan)
        g[f"{tf}_age"] = np.where(ok, (g.t0.values - te[ii]) / 60, np.nan)     # minutes since that candle closed
    # the 4h candle in progress, as of the last closed hour: green/red so far
    h4o = T.to_4h(h, K.CRYPTO); hk = h.assign(te=h.ts + 3600)
    j = np.searchsorted(hk.te.values, g.t0.values, side="right") - 1; lastc = hk.c.values[np.clip(j, 0, len(hk) - 1)]
    k4 = np.searchsorted(h4o.ts.values, g.t0.values, side="right") - 1; op4 = h4o.o.values[np.clip(k4, 0, len(h4o) - 1)]
    g["4h_sofar"] = np.where((g.t0.values - h4o.ts.values[np.clip(k4, 0, len(h4o) - 1)]) >= 3600, np.where(lastc >= op4, "green so far", "red so far"), "just opened")
    P(f"  {m}: {len(h):,} hourly candles · {g['4h_trend'].notna().sum():,}/{len(g):,} windows with a 4h read")
    parts.append(g)
W = pd.concat(parts, ignore_index=True) if parts else W.iloc[:0]
W = W.dropna(subset=["4h_trend"])
if not len(W): P("no windows with candle reads"); raise SystemExit
W["4h_rsiz"] = pd.cut(W["4h_rsi"], [0, 30, 45, 55, 70, 101], labels=["≤30 oversold", "30-45", "45-55", "55-70", "≥70 overbought"]).astype(str)
W["1h_rsiz"] = pd.cut(W["1h_rsi"], [0, 30, 45, 55, 70, 101], labels=["≤30 oversold", "30-45", "45-55", "55-70", "≥70 overbought"]).astype(str)
for tf in ("4h", "1h"):
    W[f"{tf}_leanz"] = np.where(W[f"{tf}_lean"] >= 2, "bullish (≥+2)", np.where(W[f"{tf}_lean"] <= -2, "bearish (≤−2)", "neutral"))
    W[f"{tf}_macdz"] = W[f"{tf}_macd"].map({1.0: "MACD +", -1.0: "MACD −"})
W["first_after_4h"] = np.where(W["4h_age"] < 15, "first window after a 4h close: " + W["4h_col"].astype(str), None)
W["both"] = np.where((W["4h_trend"] == W["1h_trend"]) & (W["4h_trend"] != "mixed"), "4h+1h both " + W["4h_trend"].astype(str), "not aligned")
P(f"overall UP {W.up.mean():.1%} · Kalshi's average 12-min price {W.mid12.mean():.1%} · {len(W):,} windows with reads")

CELLS, FOUND = [0], []
def scan(col, label, minn=150):
    out = []
    for (k, hf), x in W.dropna(subset=[col]).groupby([col, "half"]):
        if k in ("", "None", "nan"): continue
        out.append(dict(k=k, half=hf, n=len(x), up=x.up.mean(), px=x.mid12.mean()))
    if not out: return
    R = pd.DataFrame(out).set_index(["k", "half"]).unstack("half")
    P(f"\n== {label}: UP rate old→new · edge vs Kalshi's 12-min price old→new ==")
    for k, r in R.iterrows():
        try: n0, n1, u0, u1, p0, p1 = r[("n", "old")], r[("n", "new")], r[("up", "old")], r[("up", "new")], r[("px", "old")], r[("px", "new")]
        except KeyError: continue
        if any(pd.isna(v) for v in (n0, n1)) or min(n0, n1) < minn: continue
        e0, e1 = u0 - p0, u1 - p1; z0, z1 = e0 / np.sqrt(max(u0 * (1 - u0), .01) / n0), e1 / np.sqrt(max(u1 * (1 - u1), .01) / n1)
        CELLS[0] += 1; f = "✅" if np.sign(e0) == np.sign(e1) and min(abs(e0), abs(e1)) >= .03 and min(abs(z0), abs(z1)) >= 1.5 else ""
        if f: FOUND.append((label, k, e0, e1, int(n0), int(n1)))
        P(f"  {str(k):34s} n {int(n0):6,}/{int(n1):6,} · UP {u0:.1%}→{u1:.1%} · edge {e0 * 100:+5.1f}→{e1 * 100:+5.1f} pts {f}")

for tf in ("4h", "1h"):
    scan(f"{tf}_trend", f"{tf} trend (close vs EMA20 vs EMA50)")
    scan(f"{tf}_struct", f"{tf} structure (last 3 candles)")
    scan(f"{tf}_leanz", f"{tf} overall lean (trend+structure+MACD+candle+breakout)")
    scan(f"{tf}_macdz", f"{tf} MACD histogram")
    scan(f"{tf}_rsiz", f"{tf} RSI zone")
    scan(f"{tf}_pat", f"{tf} last closed candle pattern", minn=60)
    scan(f"{tf}_brk", f"{tf} 20-candle breakout", minn=60)
scan("4h_sofar", "4h candle in progress (as of the last closed hour)")
scan("first_after_4h", "first 15-min window after a 4h candle closes", minn=40)
scan("both", "4h and 1h trend agree")

# ---- B. buy the side a read points to
def trade(sig, label, t=12):
    x = W[sig != 0].copy(); s = sig[sig != 0]
    if not len(x): return
    x["px"] = np.where(s > 0, x[f"ask{t}"], 1 - x[f"bid{t}"]); x = x[(x.px > .02) & (x.px < .98)]
    s = s.loc[x.index]; x["won"] = np.where(s > 0, x.up == 1, x.up == 0).astype(int); x["co"] = x.px + fee(x.px)
    o, n = x[x.half == "old"], x[x.half == "new"]
    pl = lambda g: (g.won - g.co).sum() / g.co.sum() if len(g) else float("nan")
    P(f"  {label:44s} @{t}m n {len(o):5,}/{len(n):5,} · right {o.won.mean():.1%}→{n.won.mean():.1%} · paid {o.px.mean() * 100:.0f}/{n.px.mean() * 100:.0f}¢ · P&L {pl(o):+.1%}→{pl(n):+.1%} per $")
P("\n== B. buy the side the read points to (taker, after fee), old→new halves ==")
for tf in ("4h", "1h"):
    for t in (12, 9):
        trade(W[f"{tf}_trend"].map({"bullish": 1, "bearish": -1}).fillna(0), f"{tf} trend", t)
        trade(np.sign(W[f"{tf}_lean"].where(W[f"{tf}_lean"].abs() >= 2, 0)), f"{tf} lean ≥±2", t)
        trade(W[f"{tf}_pat"].map(lambda p: 1 if p in T.BULL_PAT else -1 if p in T.BEAR_PAT else 0), f"{tf} textbook candle", t)
        trade(W[f"{tf}_brk"].map({"breakout up": 1, "breakdown": -1}).fillna(0), f"{tf} breakout", t)
trade(W["4h_sofar"].map({"green so far": 1, "red so far": -1}).fillna(0), "4h candle so far", 12)
trade(W["both"].map({"4h+1h both bullish": 1, "4h+1h both bearish": -1}).fillna(0), "4h+1h aligned", 12)
trade(W["4h_rsiz"].map({"≤30 oversold": 1, "≥70 overbought": -1}).fillna(0), "4h RSI fade (buy oversold, sell overbought)", 12)
P("  -- the opposite way (fade the chart: the two reads that passed in crypto were contrarian) --")
for t in (12, 9):
    trade(-np.sign(W["4h_lean"].where(W["4h_lean"] >= 2, 0)), "fade a bullish 4h lean (buy DOWN)", t)
    trade(W["first_after_4h"].map({"first window after a 4h close: green": -1, "first window after a 4h close: red": 1}).fillna(0), "fade the 4h candle that just closed", t)
    trade(W["first_after_4h"].map({"first window after a 4h close: green": -1}).fillna(0), "after a green 4h close, buy DOWN", t)

# ---- C. ⭐-style calls with vs against the 4h trend
L = []
for t in (14, 11, 8, 5):
    x = W.assign(mid=W[f"mid{t}"], bid=W[f"bid{t}"], ask=W[f"ask{t}"], tlc=t); L.append(x)
C = pd.concat(L).dropna(subset=["mid"]); C = C[(np.maximum(C.mid, 1 - C.mid) >= .80) & (np.maximum(C.mid, 1 - C.mid) < .99)]
C = C.sort_values("tlc", ascending=False).groupby("ticker").head(1).copy()
C["side"] = np.where(C.mid >= .5, 1, -1); C["won"] = ((C.mid >= .5) == (C.up == 1)).astype(int)
C["px"] = np.minimum(np.where(C.mid >= .5, C.ask, 1 - C.bid), .99); C["co"] = C.px + fee(C.px)
def callrow(nm, g):
    o, n = g[g.half == "old"], g[g.half == "new"]
    pl = lambda q: (q.won - q.co).sum() / q.co.sum() if len(q) else float("nan")
    P(f"  {nm:36s} n {len(o):5,}/{len(n):5,} · right {o.won.mean() if len(o) else np.nan:.1%}→{n.won.mean() if len(n) else np.nan:.1%} · P&L {pl(o):+.1%}→{pl(n):+.1%} per $")
P("\n== C. ⭐-style calls (Kalshi ≥80% at 14/11/8/5) by agreement with the chart, old→new ==")
callrow("all", C)
for tf in ("4h", "1h"):
    tr = C[f"{tf}_trend"].map({"bullish": 1, "bearish": -1}).fillna(0)
    callrow(f"{tf} trend WITH the call", C[tr == C.side]); callrow(f"{tf} trend AGAINST the call", C[tr == -C.side]); callrow(f"{tf} trend mixed", C[tr == 0])
    ln = np.sign(C[f"{tf}_lean"].where(C[f"{tf}_lean"].abs() >= 2, 0))
    callrow(f"{tf} lean WITH", C[ln == C.side]); callrow(f"{tf} lean AGAINST", C[ln == -C.side])
sf = C["4h_sofar"].map({"green so far": 1, "red so far": -1}).fillna(0)
callrow("4h candle so far WITH", C[sf == C.side]); callrow("4h candle so far AGAINST", C[sf == -C.side])

# real calls the bot made (current rule), last 14 days
c2 = K.read_gz(f"{K.DATA}/calls2_log.csv.gz", list(K.CALL2_COLS))
for k in ("t1", "won", "px", "said", "tl", "up"): c2[k] = pd.to_numeric(c2[k], errors="coerce")
c2 = c2.dropna(subset=["t1", "won", "px"]); c2 = c2[c2.said.fillna(1) >= K.SETUP_GATE]
if len(c2):
    c2["t0"] = (c2.t1.round() - 900).astype("int64"); c2["mkt"] = c2.c; c2["side"] = np.where(c2.up == 1, 1, -1)   # up = the side called
    J = c2.merge(W[["mkt", "t0", "4h_trend", "1h_trend", "4h_lean"]], on=["mkt", "t0"], how="inner")
    if len(J):
        J["co"] = J.px + K.feev(J.px.values); md = J.t1.median()
        J["half"] = np.where(J.t1 < md, "older", "newer")
        P(f"\n== the bot's real ⭐ calls (setup ≥ gate) vs the chart · {len(J)} matched · "
          f"{datetime.fromtimestamp(J.t1.min()).date()} → {datetime.fromtimestamp(J.t1.max()).date()} · halves split at {datetime.fromtimestamp(md)} ==")
        def rr(nm, g):
            o, n = g[g.half == "older"], g[g.half == "newer"]
            f_ = lambda q: f"{len(q):4d} right {q.won.mean():5.1%} P&L {(q.won - q.co).sum() / q.co.sum():+6.1%}" if len(q) else "   0"
            P(f"  {nm:26s} all {f_(g)} | older {f_(o)} | newer {f_(n)}")
        for tf in ("4h", "1h"):
            tr = J[f"{tf}_trend"].map({"bullish": 1, "bearish": -1}).fillna(0)
            rr(f"{tf} trend WITH", J[tr == J.side]); rr(f"{tf} trend AGAINST", J[tr == -J.side]); rr(f"{tf} trend mixed", J[tr == 0])
        ln = np.sign(J["4h_lean"].where(J["4h_lean"].abs() >= 2, 0))
        rr("4h lean WITH", J[ln == J.side]); rr("4h lean AGAINST", J[ln == -J.side])
        for nm, lo, hi in (("≤86¢", 0, .86), ("87-90¢", .86, .90), ("91¢+", .90, 1.01)):
            x = J[(J.px > lo) & (J.px <= hi)]; tr = x["4h_trend"].map({"bullish": 1, "bearish": -1}).fillna(0)
            rr(f"{nm} · 4h WITH", x[tr == x.side]); rr(f"{nm} · 4h AGAINST", x[tr == -x.side])

P(f"\nSUMMARY {K.PROFILE}: {CELLS[0]} chart-read cells tested · expected to pass by chance ≈ {CELLS[0] * 2 * 0.0668 ** 2:.1f}"
  f"\nreads beating Kalshi's price ≥3 pts AND z≥1.5 in BOTH halves: {len(FOUND)}"
  + "".join(f"\n  {lab}: {k} (edge {e0 * 100:+.1f}/{e1 * 100:+.1f} pts, n {n0}/{n1})" for lab, k, e0, e1, n0, n1 in FOUND))
