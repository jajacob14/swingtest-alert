"""⏱ Lag / discount test (read-only, 2026-12-14). The terminal you watch calls a side, then flags a "lag": Kalshi's price for
that side is still cheap because Kalshi hasn't caught up with the coin's price yet. Does buying in those moments pay?

fair = chance the coin's 60-s settle average ends above the target, from the coin's live price, its volatility and the time
left (the bot's 🔐 math: z = ln(S/K) / (σ·√(min left − 0.5)), fair = Φ(z)). discount = fair for a side − Kalshi's ask for it.
One pick per window (the first moment the discount reaches the bar), held to the close, taker fee included.
  A. minute logs (~100 days): spot at the minute (can be up to a minute stale → this test is conservative)
  B. 2-second tick log (Kalshi book + Coinbase price stream): the real "Kalshi lags the coin" test, also bought 4 s late
  C. the bot's own model % vs the ask (pred_log, since 2026-12-09)
Every row also split into older / newer halves of the days; only rules that pay in BOTH halves count."""
import math, os
import numpy as np, pandas as pd, kalshi_whale as K
P = lambda *a: print(*a, flush=True)
fee = lambda a: np.ceil(np.round(7 * np.clip(a, .01, .99) * (1 - np.clip(a, .01, .99)), 6)) / 100
Phi = lambda z: 0.5 * (1 + np.vectorize(math.erf)(np.asarray(z, float) / math.sqrt(2)))
THS = (0.05, 0.08, 0.10, 0.15, 0.20)
PARTS = os.getenv("LAG_PARTS", "ABC")


def res(G):
    if not len(G): return None
    co = G.px + fee(G.px); return dict(n=len(G), w=G.won.mean(), px=G.px.mean(), fair=G.fs.mean(), roi=(G.won - co).sum() / co.sum())


def line(nm, G, days):
    r = res(G)
    if not r: return
    half = sorted(days)[len(days) // 2]; a, b = res(G[G.day < half]), res(G[G.day >= half])
    both = a and b and a["n"] >= 15 and b["n"] >= 15 and a["roi"] > 0 and b["roi"] > 0
    P(f"  {nm:40s} n={r['n']:5d} right {r['w']:5.1%} · paid {r['px'] * 100:4.0f}¢ (fair said {r['fair']:.0%}) · {r['roi']:+6.1%}/$"
      f" | older {a['roi'] if a else float('nan'):+6.1%} (n {a['n'] if a else 0}) · newer {b['roi'] if b else float('nan'):+6.1%} (n {b['n'] if b else 0}){'  ✅ both' if both else ''}")


def first_pick(X, th, extra=None):
    Y = X[X.disc >= th]
    if extra is not None: Y = Y[extra(Y)]
    return Y.sort_values("ts").groupby("tk").head(1)


def report(X, title):
    days = sorted(X.day.unique())
    P(f"\n════ {title} · {X.tk.nunique():,} windows · {len(days)} days ({days[0]} → {days[-1]})")
    for th in THS: line(f"discount ≥ {th * 100:.0f}¢", first_pick(X, th), days)
    th = 0.10; P(f"  — split (discount ≥ 10¢):")
    for nm, f in (("1-4 min left", lambda Y: (Y.tl >= 1) & (Y.tl < 4)), ("4-8 min left", lambda Y: (Y.tl >= 4) & (Y.tl < 8)),
                  ("8-14 min left", lambda Y: Y.tl >= 8), ("paid < 40¢", lambda Y: Y.px < 0.40), ("paid 40-70¢", lambda Y: (Y.px >= 0.40) & (Y.px < 0.70)),
                  ("paid 70-95¢", lambda Y: (Y.px >= 0.70) & (Y.px <= 0.95)), ("side = DOWN", lambda Y: Y.side < 0), ("side = UP", lambda Y: Y.side > 0),
                  ("fair ≥ 70% (clear favourite)", lambda Y: Y.fs >= 0.70), ("spot moved toward it (last min)", lambda Y: Y.mom >= 0.5),
                  ("Kalshi hasn't moved (|Δ| ≤ 2¢)", lambda Y: Y.km.abs() <= 0.02),
                  ("DOWN · 4-8 min left", lambda Y: (Y.side < 0) & (Y.tl >= 4) & (Y.tl < 8)),
                  ("DOWN · 3-8 min left", lambda Y: (Y.side < 0) & (Y.tl >= 3) & (Y.tl < 8)),
                  ("DOWN · 4-8 · paid 40-70¢", lambda Y: (Y.side < 0) & (Y.tl >= 4) & (Y.tl < 8) & (Y.px >= 0.40) & (Y.px < 0.70)),
                  ("DOWN · 1-14 min left", lambda Y: (Y.side < 0) & (Y.tl >= 1))):
        line(nm, first_pick(X, th, f), days)
    for c, G in X.groupby("c"): line(f"coin {c}", first_pick(G, th), days)


# ---------------- A. minute logs ----------------
kd = pd.concat([K.kcols(K.load_k(m)) for m in K.COMMS], ignore_index=True)
for c in ("up", "mid", "tl", "bid", "ask", "dmid1", "spx", "ssv", "strike", "sr1", "cl", "ts"):
    kd[c] = pd.to_numeric(kd[c], errors="coerce") if c in kd else np.nan
kd = kd.dropna(subset=["up", "tl", "bid", "ask", "spx", "ssv", "strike"]).sort_values(["ticker", "ts"])
kd = kd[(kd.tl >= 1) & (kd.tl <= 14.5) & (kd.strike > 0)].copy(); kd["c"] = kd.ticker.map(K.comm_of)
z = np.log(kd.spx / kd.strike) / (kd.ssv.clip(lower=1e-5) * np.sqrt((kd.tl - 0.5).clip(lower=0.25)))
fu = Phi(z.clip(-8, 8)); du, dd = fu - kd.ask, (1 - fu) - (1 - kd.bid)
side = np.where(du >= dd, 1, -1)
X = pd.DataFrame(dict(tk=kd.ticker, c=kd.c, ts=kd.ts, tl=kd.tl, side=side, disc=np.maximum(du, dd), px=np.where(side > 0, kd.ask, 1 - kd.bid),
                      fs=np.where(side > 0, fu, 1 - fu), mom=kd.sr1.fillna(0) * side, km=kd.dmid1.fillna(0) * side,
                      won=((kd.up == 1) == (side > 0)).astype(float)))
X = X[(X.px >= 0.03) & (X.px <= 0.97)]; X["day"] = pd.to_datetime(X.ts, unit="s").dt.date
outcome = kd.groupby("ticker").agg(up=("up", "last"), strike=("strike", "last"), cl=("cl", "last"))
ssv = kd[["ticker", "ts", "ssv"]].rename(columns={"ticker": "tk"}); ssv["tk"] = ssv.tk.astype(str); ssv["ts"] = ssv.ts.astype(float)
outcome.index = outcome.index.astype(str)
if "A" in PARTS: report(X, f"A · {K.PROFILE} minute logs (spot can be a minute stale)")

# ---------------- B. 2-second tick log ----------------
p = f"{K.DATA}/ticks.csv.gz"
d = K.read_gz(p) if os.path.exists(p) and "B" in PARTS else pd.DataFrame()
if len(d):
    for c in ("ts", "yb", "ya", "spot"): d[c] = pd.to_numeric(d[c], errors="coerce")
    d = d.dropna(subset=["ts", "yb", "ya", "spot"]).sort_values("ts"); d["tk"] = d.tk.astype(str)
    d["ts"] = d.ts.astype(float); d = d.merge(outcome, left_on="tk", right_index=True, how="inner").sort_values("ts")
    d = pd.merge_asof(d, ssv.sort_values("ts"), on="ts", by="tk", direction="backward", tolerance=180).dropna(subset=["ssv"])
    d["tl"] = (d.cl - d.ts) / 60; d = d[(d.tl >= 1) & (d.tl <= 14.5)].sort_values(["tk", "ts"]).copy()
    z = np.log(d.spot / d.strike) / (d.ssv.clip(lower=1e-5) * np.sqrt((d.tl - 0.5).clip(lower=0.25)))
    fu = Phi(z.clip(-8, 8)); du, dd = fu - d.ya, d.yb - fu; side = np.where(du >= dd, 1, -1)
    g = d.groupby("tk")
    sp30 = (np.log(d.spot) - np.log(g.spot.shift(15))) / (d.ssv * math.sqrt(0.5))        # spot move over ~30 s in σ units
    km30 = ((d.yb + d.ya) / 2 - ((g.yb.shift(15) + g.ya.shift(15)) / 2))
    late_ya, late_yb = g.ya.shift(-2), g.yb.shift(-2)                                       # the book ~4 s later (reaction time)
    B = pd.DataFrame(dict(tk=d.tk, c=d.c, ts=d.ts, tl=d.tl, side=side, disc=np.maximum(du, dd), px=np.where(side > 0, d.ya, 1 - d.yb),
                          px_late=np.where(side > 0, late_ya, 1 - late_yb), fs=np.where(side > 0, fu, 1 - fu),
                          mom=sp30.fillna(0) * side, km=km30.fillna(0) * side, won=((d.up == 1) == (side > 0)).astype(float)))
    B = B[(B.px >= 0.03) & (B.px <= 0.97)]; B["day"] = pd.to_datetime(B.ts, unit="s").dt.date
    report(B, f"B · {K.PROFILE} 2-second tick log (live price vs Kalshi book)")
    days = sorted(B.day.unique()); P("  — bought ~4 s late at the book then (what a person tapping the alert would get):")
    for th in THS:
        Y = first_pick(B, th).dropna(subset=["px_late"]).copy(); Y["px"] = Y.px_late.clip(0.01, 0.99); line(f"discount ≥ {th * 100:.0f}¢, +4 s", Y, days)
    for th in (0.10, 0.15):
        line(f"discount ≥ {th * 100:.0f}¢ & spot moved ≥0.5σ/30s", first_pick(B, th, lambda Y: Y.mom >= 0.5), days)
else: P("\n(no tick log)")

# ---------------- C. the bot's model % vs the ask ----------------
pl = f"{K.DATA}/pred_log.csv.gz"
if os.path.exists(pl):
    q = K.read_gz(pl, list(K.PRED_COLS))
    for k in ("t", "t1", "tl", "up", "p", "mid", "px", "won"): q[k] = pd.to_numeric(q[k], errors="coerce")
    q = q.dropna(subset=["won", "up", "px", "p"])
    q = q[~q.st.astype(str).str.startswith(("holding", "flipped", "lock"))]     # those rows carry the price paid earlier, not the live ask
    if len(q):
        q["fs"] = np.where(q.up == 1, q.p, 1 - q.p)
        C = pd.DataFrame(dict(tk=q.tk, c=q.c, ts=q.t, tl=q.tl, side=np.where(q.up == 1, 1, -1), disc=q.fs - q.px, px=q.px, fs=q.fs,
                              mom=0.0, km=0.0, won=q.won.astype(float)))
        C = C[(C.px >= 0.03) & (C.px <= 0.97)]; C["day"] = pd.to_datetime(C.ts, unit="s").dt.date
        if C.day.nunique() >= 2: report(C, f"C · {K.PROFILE} bot model % vs the ask (pred_log)")
P("\nLAG DONE")
