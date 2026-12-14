"""📦 Chart boxes vs the 15-min close (read-only, 2026-12-14). User (photos of a TradingView BTC chart with shaded boxes, a
support line under the lows and a V off it): "These gaps and grey boxes at the trend lines for lows … integrated into the
backtesting for calls to further improve forecasting and projections of the market at the end of the 15 min interval".

Boxes come from trend.boxes(): fair-value gaps (3-candle imbalances, shrink as price trades in, gone once filled), order
blocks (last opposite candle before the gap's impulse, gone once a candle closes through), swing lows/highs (support/
resistance lines, confirmed n candles later) and liquidity sweeps (wick through a swing low/high, close back inside).
Crypto: Coinbase 1-min candles (boxes on 1m and 5m), checks at 12 / 9 / 6 min left. Commodities: Yahoo 5-min futures
(boxes on 5m and 15m), checks at 10 / 5 min left, the window's target = the futures price at the window's start.
Also 📐 diagonal trendlines (2026-12-14, user's photo: a falling blue line through the lows): support = line through the
last two swing lows, resistance = through the last two swing highs; price vs the line now (touching / broken) and where
the line will be at the close vs the target. Only candles CLOSED before each check are used. For the side Kalshi has ahead at each check:
  A. win rate vs Kalshi's price for that side, by what the boxes say (guarded / box against / opposing box just ahead /
     strike inside a box / recent sweep) — older vs newer days, both must agree
  B. ⭐-style calls (that side ≥80¢) right % and P&L by box read
  C. the bot's real calls (calls2_log, setup ≥ gate) by box read, older vs newer half."""
import time, numpy as np, pandas as pd, kalshi_whale as K, trend as T
from datetime import datetime
P = lambda *a: print(*a, flush=True)
fee = lambda a: np.ceil(7 * np.clip(a, .01, .99) * (1 - np.clip(a, .01, .99)) - 1e-9) / 100
DAYS = 58
D = pd.concat([K.kcols(K.load_k(m)) for m in K.COMMS], ignore_index=True)
for k in ("up", "tl", "mid", "bid", "ask", "cl", "strike"):
    if k in D: D[k] = pd.to_numeric(D[k], errors="coerce")
D = D.dropna(subset=["up", "tl", "mid", "bid", "ask", "cl"]); D = D[D.cl > time.time() - DAYS * 86400]
D["mkt"] = D.ticker.map(K.comm_of); D["tlr"] = D.tl.round().astype(int)
CK = (12, 9, 6) if K.CRYPTO else (10, 5)
Q = D[D.tlr.isin(CK)].sort_values("tl").groupby(["ticker", "tlr"]).first().reset_index()
Q["t"] = (Q.cl - Q.tlr * 60).astype(float); Q["t0"] = Q.cl - 900
days = np.sort(Q.cl.map(lambda t: datetime.fromtimestamp(t).date()).unique()); cut = days[len(days) // 2]
Q["half"] = np.where(Q.cl.map(lambda t: datetime.fromtimestamp(t).date()) < cut, "old", "new")
P(f"{K.PROFILE}: {Q.ticker.nunique():,} windows · {len(Q):,} checks at {CK} min left · {len(days)} days ({days[0]} → {days[-1]}) · halves split at {cut}")

parts = []
for m, g in Q.groupby("mkt"):
    a, b = g.t0.min() - 8 * 3600, g.cl.max() + 60
    try:
        if K.CRYPTO:
            if not K.SPOT.get(m): continue
            d1 = T.coinbase_candles(K.SPOT[m], a, b, 60); tfs = (("1m", d1, 10), ("5m", T.resample(d1, 300), 4))
        else:
            if m not in T.YF: continue
            d1 = T.yahoo_bars(T.YF[m], "5m", 59); tfs = (("5m", d1, 6), ("15m", T.resample(d1, 900), 3))
    except Exception as e: P(f"  {m}: candles failed ({e})"); continue
    if len(d1) < 500: P(f"  {m}: only {len(d1)} candles"); continue
    snaps = sorted(set(g.t.tolist()))
    S = [T.boxes(d, tf, n_sw=n, snaps=snaps) for tf, d, n in tfs]
    g = g.copy(); ts1, c1, o1 = d1.ts.to_numpy(), d1.c.to_numpy(), d1.o.to_numpy(); gap = float(np.median(np.diff(ts1)))
    i = np.searchsorted(ts1 + gap, g.t.to_numpy(), side="right") - 1; g["px"] = np.where(i >= 0, c1[np.clip(i, 0, None)], np.nan)
    k0 = np.searchsorted(ts1, g.t0.to_numpy()); ok0 = (k0 < len(ts1)) & (np.abs(ts1[np.clip(k0, 0, len(ts1) - 1)] - g.t0.to_numpy()) < gap)
    proxy = np.where(ok0, o1[np.clip(k0, 0, len(ts1) - 1)], np.nan)
    g["K_"] = g.strike.where(g.strike > 0, np.nan).fillna(pd.Series(proxy, index=g.index)) if K.CRYPTO and "strike" in g else proxy
    g["lead_up"] = g["mid"] >= 0.5
    rows = []
    for t, px, st, up, cl in zip(g.t, g.px, g.K_, g.lead_up, g.cl):
        sn = {"boxes": sum((s_.get(t, {}).get("boxes", []) for s_ in S), []), "sweep": next((s_[t]["sweep"] for s_ in S if s_.get(t, {}).get("sweep")), 0)}
        r_ = T.box_read(sn, px, st, up) if px == px and st == st else {}
        if r_:                                             # 📐 diagonal trendlines through the last two swing lows / highs, per timeframe
            for (tf, _, _), s_ in zip(tfs, S):
                lr = T.line_read(s_.get(t), t, cl, px, st, up)
                for k_, v_ in lr.items(): r_[f"{tf}_{k_}"] = v_
        rows.append(r_)
    R = pd.DataFrame(rows, index=g.index); g = g.join(R)
    P(f"  {m}: {len(d1):,} candles · {g.guard.notna().sum():,}/{len(g):,} checks read · avg boxes guarding {g.guard.mean():.2f}")
    parts.append(g)
Q = pd.concat(parts, ignore_index=True).dropna(subset=["guard"])
Q["px_lead"] = np.where(Q.lead_up, Q.ask, 1 - Q.bid); Q["p_lead"] = np.where(Q.lead_up, Q["mid"], 1 - Q["mid"])
Q["won"] = (Q.lead_up == (Q.up == 1)).astype(int); Q = Q[(Q.px_lead > .02) & (Q.px_lead < .99)]
Q["co"] = Q.px_lead + fee(Q.px_lead)
Q["read"] = np.select([(Q.guard > 0) & (Q.against == 0), (Q.against > 0) & (Q.guard == 0), (Q.guard > 0) & (Q.against > 0)],
                      ["guarded (box for the leader between price and target)", "box AGAINST the leader in between", "boxes both ways in between"], "no box in between")
Q["capr"] = np.where(Q.cap > 0, "opposing box just ahead", "nothing just ahead")
Q["insider"] = Q.inside.map({1: "price inside a bullish box", -1: "price inside a bearish box", 0: "price not in a box"})
Q["insider"] = np.where(Q.inside == 0, "price not in a box", np.where(Q.inside == np.where(Q.lead_up, 1, -1), "inside a box pointing the leader's way", "inside a box pointing against the leader"))
Q["stk"] = np.where(Q.strike_in > 0, "target inside a box", "target not in a box")
Q["swp"] = Q.sweep.map({1: "recent sweep favours the leader", -1: "recent sweep against the leader"}).fillna("no sweep (15 min)")
Q["gapb"] = np.where(Q.gap_between > 0, "unfilled gap between price and target", "no gap between")

CELLS, FOUND = [0], []
def scan(col, label, sub=None, minn=150):
    X = Q if sub is None else sub
    b0 = X[X.half == "old"].won.mean() - X[X.half == "old"].p_lead.mean(); b1 = X[X.half == "new"].won.mean() - X[X.half == "new"].p_lead.mean()
    P(f"\n== {label}: leader right old→new · edge vs Kalshi's price RELATIVE to all checks here (base {b0 * 100:+.1f}/{b1 * 100:+.1f} pts) old→new · P&L buying the leader old→new ==")
    for k, x in X.groupby(col):
        o, n = x[x.half == "old"], x[x.half == "new"]
        if min(len(o), len(n)) < minn: continue
        e0, e1 = o.won.mean() - o.p_lead.mean() - b0, n.won.mean() - n.p_lead.mean() - b1
        z0 = e0 / np.sqrt(max(o.won.mean() * (1 - o.won.mean()), .01) / len(o)); z1 = e1 / np.sqrt(max(n.won.mean() * (1 - n.won.mean()), .01) / len(n))
        pl = lambda q: (q.won - q.co).sum() / q.co.sum()
        CELLS[0] += 1; f = "✅" if np.sign(e0) == np.sign(e1) and min(abs(e0), abs(e1)) >= .02 and min(abs(z0), abs(z1)) >= 2 else ""
        if f: FOUND.append((label, k, e0, e1, len(o), len(n), pl(o), pl(n)))
        P(f"  {str(k):58s} n {len(o):6,}/{len(n):6,} · right {o.won.mean():.1%}→{n.won.mean():.1%} · edge {e0 * 100:+5.1f}→{e1 * 100:+5.1f} pts · P&L {pl(o):+.1%}→{pl(n):+.1%} {f}")

TFS = ("1m", "5m") if K.CRYPTO else ("5m", "15m")
for tf in TFS:
    if f"{tf}_line" not in Q: continue
    Q[f"{tf}_lh"] = Q[f"{tf}_line"].fillna("no line") + np.where(Q[f"{tf}_hold"].notna(), " · " + Q[f"{tf}_hold"].fillna(""), "")
for t in CK:
    x = Q[Q.tlr == t]
    for tf in TFS:
        if f"{tf}_line" not in Q: continue
        scan(f"{tf}_line", f"{t}m · 📐 {tf} trendline for the leader (support for UP, resistance for DOWN): price vs the line", x)
        scan(f"{tf}_hold", f"{t}m · 📐 {tf} trendline at the close vs the target", x)
        scan(f"{tf}_slope", f"{t}m · 📐 {tf} trendline slope", x)
        scan(f"{tf}_lh", f"{t}m · 📐 {tf} line now × at the close", x, minn=100)
    P(f"\n######## {t} min left · {len(x):,} checks")
    for col, lab in (("read", "boxes between price and target"), ("capr", "opposing box just ahead"), ("insider", "price inside a box"),
                     ("stk", "target inside a box"), ("swp", "liquidity sweep of a swing low/high"), ("gapb", "unfilled gap between")):
        scan(col, f"{t}m · {lab}", x)
P("\n######## B. ⭐-style: the leader at 80-95¢ (any check)")
S8 = Q[(Q.p_lead >= .80) & (Q.px_lead <= .95)]
for col, lab in (("read", "boxes between price and target"), ("capr", "opposing box just ahead"), ("swp", "sweep"), ("gapb", "gap between")) + \
        tuple((f"{tf}_lh", f"📐 {tf} trendline now × at the close") for tf in TFS if f"{tf}_lh" in Q):
    scan(col, f"80-95¢ · {lab}", S8, minn=100)

c2 = K.read_gz(f"{K.DATA}/calls2_log.csv.gz", list(K.CALL2_COLS))
for k in ("t1", "won", "px", "said", "tl", "up"): c2[k] = pd.to_numeric(c2[k], errors="coerce")
c2 = c2.dropna(subset=["t1", "won", "px", "tl"]); c2 = c2[c2.said.fillna(1) >= K.SETUP_GATE]
if len(c2):
    c2["ticker_t1"] = c2.t1.round(); c2["tlr"] = c2.tl.round().astype(int)
    q2 = Q.assign(ticker_t1=Q.cl.round(), side_up=Q.lead_up)
    rows = []
    for _, r in c2.iterrows():   # nearest check at or before the call's minute, same market & window, same side
        x = q2[(q2.mkt == r.c) & (q2.ticker_t1 == r.ticker_t1) & (q2.tlr >= r.tl - 0.5) & (q2.side_up == (r.up == 1))]
        if len(x):
            y = x.sort_values("tlr").iloc[0]
            rows.append(dict(t1=r.t1, won=r.won, px=r.px, read=y["read"], capr=y["capr"], swp=y["swp"], gapb=y["gapb"],
                             **{f"{tf}_lh": y.get(f"{tf}_lh") for tf in TFS}))
    J = pd.DataFrame(rows)
    if len(J):
        J["co"] = J.px + K.feev(J.px.values); md = J.t1.median(); J["h"] = np.where(J.t1 < md, "older", "newer")
        P(f"\n######## C. the bot's real calls (setup ≥ gate) · {len(J)} matched to a check · halves split at {datetime.fromtimestamp(md)}")
        for col in ("read", "capr", "swp", "gapb") + tuple(f"{tf}_lh" for tf in TFS):
            if col not in J: continue
            for k, g in J.groupby(col):
                f_ = lambda q: f"{len(q):4d} right {q.won.mean():5.1%} P&L {(q.won - q.co).sum() / q.co.sum():+6.1%}" if len(q) else "   0"
                P(f"  {k:58s} all {f_(g)} | older {f_(g[g.h == 'older'])} | newer {f_(g[g.h == 'newer'])}")

P(f"\nSUMMARY {K.PROFILE}: {CELLS[0]} box-read cells · expected chance passes ≈ {CELLS[0] * 2 * 0.0228 ** 2:.2f}"
  f"\nreads beating Kalshi's price ≥2 pts, z ≥ 2 in BOTH halves: {len(FOUND)}"
  + "".join(f"\n  {lab}: {k} (edge {e0 * 100:+.1f}/{e1 * 100:+.1f} pts, n {n0}/{n1}, P&L {p0:+.1%}/{p1:+.1%})" for lab, k, e0, e1, n0, n1, p0, p1 in FOUND))
