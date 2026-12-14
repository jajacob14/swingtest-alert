"""🎯 Where will the price END at the 15-min close? (read-only, 2026-12-14). User: "incorporate the backtesting and data from
online research over trends for these markets … so once a pattern or trend is spotted … identified for the value/position
the market will end at the 15 min interval".

A close projection = expected move to the close (drift μ) ± a range (s), both in volatility units, from patterns the
research literature reports at these horizons plus the chart reads tested earlier today:
  r1…r60   recent returns (short-term reversal vs intraday momentum — Gao et al. 2018; Shen, Urquhart & Wang 2022)
  jump     the biggest 1-candle move in the last 15 min, signed (jumps raise predictability — De Nicola 2021)
  vr, volr recent vs normal volatility; volume surge in the move's direction (momentum strongest on high volume)
  turn     the window's first candle ("turn-of-the-candle": moves bunch at :00/:15/:30/:45 — PMC10015199)
  tr4, tr1 closed 4h / 1h EMA trend · boxb boxes under (+) vs over (−) the price within 2σ · sweep · lsup/lres trendline slopes
Model A = no drift (today's spot fair value). Model B = A + μ from the features (ridge, fitted on the OLDER half only).
Judged on the NEWER half: log loss / Brier for P(UP) vs Kalshi's own price, whether μ adds anything ON TOP of Kalshi's
price (logistic blend fitted on the older half), P&L buying where B beats the ask by 5+ pts, and the projected close's
error and range coverage. Ends with the fitted numbers as JSON for the live 🎯 line."""
import json, time, math, numpy as np, pandas as pd, kalshi_whale as K, trend as T
from datetime import datetime
P = lambda *a: print(*a, flush=True)
fee = lambda a: np.ceil(7 * np.clip(a, .01, .99) * (1 - np.clip(a, .01, .99)) - 1e-9) / 100
Phi = lambda x: 0.5 * (1 + np.vectorize(math.erf)(np.asarray(x, float) / math.sqrt(2)))
DAYS = 58; F = list(T.PFEAT)
D = pd.concat([K.kcols(K.load_k(m)) for m in K.COMMS], ignore_index=True)
for k in ("up", "tl", "mid", "bid", "ask", "cl", "strike"):
    if k in D: D[k] = pd.to_numeric(D[k], errors="coerce")
D = D.dropna(subset=["up", "tl", "mid", "bid", "ask", "cl"]); D = D[D.cl > time.time() - DAYS * 86400]
D["mkt"] = D.ticker.map(K.comm_of); D["tlr"] = D.tl.round().astype(int)
CK = (12, 9, 6, 3) if K.CRYPTO else (10, 5)
Q = D[D.tlr.isin(CK)].sort_values("tl").groupby(["ticker", "tlr"]).first().reset_index()
Q["t"] = (Q.cl - Q.tlr * 60).astype(float); Q["t0"] = Q.cl - 900
rows = []
for m, g in Q.groupby("mkt"):
    a, b = g.t0.min() - 12 * 86400, g.cl.max() + 120
    try:
        if K.CRYPTO:
            if not K.SPOT.get(m): continue
            d1 = T.coinbase_candles(K.SPOT[m], a, b, 60); tfs = (("1m", d1, 10), ("5m", T.resample(d1, 300), 4))
        else:
            if m not in T.YF: continue
            d1 = T.yahoo_bars(T.YF[m], "5m", 59); tfs = (("5m", d1, 6), ("15m", T.resample(d1, 900), 3))
    except Exception as e: P(f"  {m}: candles failed ({e})"); continue
    if len(d1) < 1000: P(f"  {m}: only {len(d1)} candles"); continue
    hr = T.resample(d1, 3600); c4, c1h = T.indicators(T.to_4h(hr, K.CRYPTO)), T.indicators(T.to_1h(hr))
    snaps = sorted(set(g.t.tolist())); S = [T.boxes(d, tf, n_sw=n, snaps=snaps) for tf, d, n in tfs]
    ts1, cc = d1.ts.to_numpy(float), d1.c.to_numpy(float); gap = float(np.median(np.diff(ts1)))
    for r in g.itertuples():
        f = T.proj_feats(d1, r.t, r.t0)
        if not f: continue
        j = int(np.searchsorted(ts1 + gap, r.cl, side="right")) - 1           # last candle closed by the window's close
        if j < 0 or abs(ts1[j] + gap - r.cl) > gap: continue
        hc = max((r.cl - r.t) / gap, 0.5); sh = f["sv"] * math.sqrt(hc)
        k0 = int(np.searchsorted(ts1, r.t0)); Kp = (r.strike if K.CRYPTO and getattr(r, "strike", 0) == getattr(r, "strike", 0) and getattr(r, "strike", 0) > 0
                                                    else d1.o.to_numpy(float)[k0] if k0 < len(ts1) and abs(ts1[k0] - r.t0) < gap else np.nan)
        if not Kp == Kp: continue
        for tf_, cd, nm in (("4h", c4, "tr4"), ("1h", c1h, "tr1")):
            i = int(np.searchsorted(cd.te.values, r.t, side="right")) - 1
            f[nm] = {"bullish": 1.0, "bearish": -1.0}.get(cd.trend.values[i], 0.0) if i >= 50 else 0.0
        bx = sum((s_.get(r.t, {}).get("boxes", []) for s_ in S), []); px = f["px"]; w = 2 * sh * px
        f["boxb"] = float(sum(1 for bb in bx if bb[1] > 0 and px - w <= bb[3] <= px) - sum(1 for bb in bx if bb[1] < 0 and px <= bb[2] <= px + w))
        f["sweep"] = float(next((s_[r.t]["sweep"] for s_ in S if s_.get(r.t, {}).get("sweep")), 0))
        s0 = S[0].get(r.t) or {}; ls, lr_ = T.tline(s0.get("lows"), r.t), T.tline(s0.get("highs"), r.t)
        f["lsup"] = float(np.sign(ls[1])) if ls else 0.0; f["lres"] = float(np.sign(lr_[1])) if lr_ else 0.0
        rows.append(dict(f, mkt=m, cl=r.cl, tlr=r.tlr, up=r.up, mid=r.mid, bid=r.bid, ask=r.ask, K=Kp, hc=hc,
                         zo=math.log(px / Kp) / sh, y=math.log(cc[j] / px) / sh))
    P(f"  {m}: {len(d1):,} candles · {sum(1 for x in rows if x['mkt'] == m):,} checks")
X = pd.DataFrame(rows)
X = X[np.isfinite(X.y) & np.isfinite(X.zo) & (X.y.abs() < 12)]
days = np.sort(X.cl.map(lambda t: datetime.fromtimestamp(t).date()).unique()); cut = days[len(days) // 2]
X["half"] = np.where(X.cl.map(lambda t: datetime.fromtimestamp(t).date()) < cut, "old", "new")
O, N = X[X.half == "old"], X[X.half == "new"]
P(f"\n{K.PROFILE}: {len(X):,} checks · {X.cl.nunique():,} windows · {len(days)} days ({days[0]} → {days[-1]}) · fit on {len(O):,} older, judged on {len(N):,} newer (split {cut})")

# ---- each pattern on its own: does it point to the rest of the move (corr with y), in both halves?
P("\n== each pattern alone: correlation with the move still to come (+ = continues, − = reverses), older → newer ==")
for f_ in F:
    cr = lambda d: float(np.corrcoef(d[f_], d.y)[0, 1]) if d[f_].std() > 0 else 0.0
    c0, c1 = cr(O), cr(N)
    z0, z1 = c0 * math.sqrt(len(O)), c1 * math.sqrt(len(N))
    P(f"  {f_:6s} {c0:+.4f} → {c1:+.4f}   (z {z0:+5.1f} / {z1:+5.1f}){'  ✅ same sign, |z|≥3 both' if np.sign(c0) == np.sign(c1) and min(abs(z0), abs(z1)) >= 3 else ''}")

# ---- fit on older half
mu_, sd_ = O[F].mean(), O[F].std().replace(0, 1)
Z = lambda d: ((d[F] - mu_) / sd_).fillna(0).to_numpy()
A_, yv = Z(O), O.y.to_numpy(); lam = 0.05 * len(O)
beta = np.linalg.solve(A_.T @ A_ + lam * np.eye(len(F)), A_.T @ yv); b0 = float(yv.mean() - (A_ @ beta).mean())
sA = float(np.std(yv)); sB = float(np.std(yv - b0 - A_ @ beta))
P(f"\n== ridge drift fitted on the older half (σ units per feature-σ): intercept {b0:+.3f} · range s: no-drift {sA:.3f}, with drift {sB:.3f} ==")
for f_, bb in sorted(zip(F, beta), key=lambda x: -abs(x[1])): P(f"  {f_:6s} {bb:+.4f}")
def probs(d):
    mu = b0 + Z(d) @ beta
    return Phi(d.zo / sA), Phi((d.zo + mu) / sB), np.clip(d.mid.to_numpy(), .01, .99), mu
pA, pB, pK, muN = probs(N); yN = N.up.to_numpy()
ll = lambda p: float(-np.mean(yN * np.log(np.clip(p, 1e-4, 1 - 1e-4)) + (1 - yN) * np.log(np.clip(1 - p, 1e-4, 1 - 1e-4))))
br = lambda p: float(np.mean((p - yN) ** 2))
lg = lambda p: np.log(np.clip(p, 1e-4, 1 - 1e-4) / np.clip(1 - p, 1e-4, 1 - 1e-4))
def logit_fit(Xm, yy, it=25):
    w = np.zeros(Xm.shape[1])
    for _ in range(it):
        p = 1 / (1 + np.exp(-Xm @ w)); H = Xm.T @ (Xm * (p * (1 - p))[:, None]) + 1e-6 * np.eye(len(w)); w += np.linalg.solve(H, Xm.T @ (yy - p))
    return w
pAo, pBo, pKo, muO = probs(O)
w = logit_fit(np.c_[np.ones(len(O)), lg(pKo), muO / sB], O.up.to_numpy())
pBl = 1 / (1 + np.exp(-(np.c_[np.ones(len(N)), lg(pK), muN / sB] @ w)))
P(f"\n== P(UP) on the NEWER half ({len(N):,} checks) · lower is better ==")
for nm, p in (("Kalshi's price", pK), ("A: spot, no drift", pA), ("B: spot + pattern drift", pB), ("Kalshi + pattern drift (blend)", pBl)):
    P(f"  {nm:32s} log loss {ll(p):.4f} · Brier {br(p):.4f} · right {np.mean((p >= .5) == (yN == 1)):.1%}")
P(f"  blend weights (fitted older half): Kalshi logit ×{w[1]:.3f} · drift ×{w[2]:+.3f}  (drift ≈ 0 → patterns add nothing beyond Kalshi's price)")
P("\n== by minutes left (newer half): log loss Kalshi | B | blend ==")
for t in CK:
    mk = N.tlr.to_numpy() == t
    if mk.sum() < 200: continue
    l_ = lambda p: float(-np.mean(yN[mk] * np.log(np.clip(p[mk], 1e-4, 1)) + (1 - yN[mk]) * np.log(np.clip(1 - p[mk], 1e-4, 1))))
    P(f"  {t:2d} min left n {mk.sum():6,} · {l_(pK):.4f} | {l_(pB):.4f} | {l_(pBl):.4f}")

# ---- trading on it (newer half): buy the side where the model beats the ask by 5+ pts, taker fee, hold to the close
P("\n== buy where the model's P beats the ask by ≥5 pts (newer half, after fee, held to the close) ==")
for nm, p in (("B: spot + drift", pB), ("blend", pBl), ("A: no drift", pA)):
    upb = p - N.ask.to_numpy() >= .05; dnb = (1 - p) - (1 - N.bid.to_numpy()) >= .05
    px_ = np.where(upb, N.ask, np.where(dnb, 1 - N.bid, np.nan)); won = np.where(upb, yN == 1, yN == 0)
    k = np.isfinite(px_) & (px_ > .02) & (px_ < .98)
    if k.sum(): co = px_[k] + fee(px_[k]); P(f"  {nm:18s} n {k.sum():6,} · right {won[k].mean():.1%} · paid {px_[k].mean() * 100:.0f}¢ · P&L {(won[k] - co).sum() / co.sum():+.1%} per $")

# ---- the projected close itself
eA, eB = np.abs(N.y), np.abs(N.y - muN)
P(f"\n== projected close (newer half): typical miss in σ units · no drift {np.median(eA):.3f} → with drift {np.median(eB):.3f} "
  f"({(1 - np.median(eB) / np.median(eA)) * 100:+.1f}% better) ==")
for q, z in ((.5, .6745), (.8, 1.2816), (.95, 1.96)): P(f"  {q:.0%} range holds the close {np.mean(np.abs(N.y - muN) <= z * sB):.1%} of the time (should be {q:.0%})")
P("\nPROJ_JSON " + json.dumps(dict(profile=K.PROFILE, feats=F, mean=[round(float(v), 5) for v in mu_], std=[round(float(v), 5) for v in sd_],
                                    beta=[round(float(v), 5) for v in beta], b0=round(b0, 5), sA=round(sA, 4), sB=round(sB, 4),
                                    blend=[round(float(v), 4) for v in w], fitted=str(cut), n=int(len(O)))))
