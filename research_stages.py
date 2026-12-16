"""Dell staged calls (read-only research, 2026-12-16). Every market, three readings per 15-min window:
  OPENING  at minute 2   (13 min left)  - a confident early call
  CHECK-IN at 10 min left              - affirm or change
  FINAL    at 5 min left               - locked to the close
Forecasts compared (fit on the older half of the days, judged on the newer half):
  K = Kalshi's own mid price      F = spot vs target (z = ln(S/K)/(σ√T))      B = blend of both + momentum/flow (logistic)
For each stage: accuracy, logloss, the confident subset (p >= 70/80/90%), and what buying that side at the ask would have
returned after fees. Then: how often the check-in/final agree with the opening, whether agreement raises accuracy, and
whether a Kalshi whale order (big-money flow) predicts the close beyond the price. Prints JSON coefficients for the Dell."""
import json, math, os
import numpy as np, pandas as pd, kalshi_whale as K
P = lambda *a: print(*a, flush=True)
fee = lambda a: np.ceil(np.round(7 * np.clip(a, .01, .99) * (1 - np.clip(a, .01, .99)), 6)) / 100
Phi = lambda z: 0.5 * (1 + np.vectorize(math.erf)(np.asarray(z, float) / math.sqrt(2)))
lg = lambda p: np.log(np.clip(p, 1e-3, 1 - 1e-3) / (1 - np.clip(p, 1e-3, 1 - 1e-3)))
STAGES = (("OPENING", 13.0), ("CHECKIN", 10.0), ("FINAL", 5.0))

kd = pd.concat([K.kcols(K.load_k(m)) for m in K.COMMS], ignore_index=True)
for c in ("up", "mid", "tl", "bid", "ask", "dmid1", "dmid3", "dmid5", "spread", "ofi3", "kvol", "bigc", "bf", "spx", "ssv", "strike", "sr1", "ts"):
    kd[c] = pd.to_numeric(kd[c], errors="coerce") if c in kd else np.nan
kd = kd.dropna(subset=["up", "tl", "bid", "ask"]).sort_values(["ticker", "ts"])
kd["c"] = kd.ticker.map(K.comm_of); kd["day"] = pd.to_datetime(kd.ts, unit="s").dt.date
kd["bigcum"] = kd.groupby("ticker").bf.cumsum().fillna(0)
HAS_SPOT = K.CRYPTO and kd.spx.notna().mean() > 0.5
if HAS_SPOT:
    ok = (kd.spx > 0) & (kd.strike > 0) & (kd.ssv > 0)
    z = np.log(kd.spx / kd.strike.where(kd.strike > 0)) / (kd.ssv.clip(lower=1e-5) * np.sqrt((kd.tl - 0.5).clip(lower=0.25)))
    kd["zf"] = np.where(ok, z.clip(-6, 6), np.nan)
else:
    kd["zf"] = np.nan

rows = []
for nm, T in STAGES:
    s = kd[(kd.tl - T).abs() <= 0.6].copy(); s["dd"] = (s.tl - T).abs()
    s = s.sort_values("dd").groupby("ticker").head(1); s["stage"] = nm; rows.append(s)
S = pd.concat(rows, ignore_index=True)
S = S[(S.mid > 0.005) & (S.mid < 0.995)]
days = sorted(S.day.unique()); half = days[len(days) // 2]
P(f"════ {K.PROFILE} · {S.ticker.nunique():,} windows · {len(days)} days ({days[0]} → {days[-1]}) · spot feed: {HAS_SPOT}")


def feats(X):
    cols = [lg(X.mid)]
    names = ["lmid"]
    if HAS_SPOT: cols.append(X.zf.fillna(0)); names.append("z")
    for c in ("dmid1", "dmid5", "ofi3"):
        cols.append(X[c].fillna(0)); names.append(c)
    cols.append(np.sign(X.bigcum) * np.log1p(X.bigcum.abs()) / 5); names.append("whale")
    return np.column_stack(cols), names


def fit(X, y, lam=1.0):
    A = np.column_stack([np.ones(len(X)), X]); w = np.zeros(A.shape[1]); w[1] = 1.0
    for _ in range(30):
        p = 1 / (1 + np.exp(-A @ w)); g = A.T @ (p - y) + lam * np.r_[0, w[1:] - np.r_[1, np.zeros(len(w) - 2)]]
        H = (A * (p * (1 - p))[:, None]).T @ A + lam * np.diag(np.r_[0, np.ones(len(w) - 1)])
        w -= np.linalg.solve(H, g)
    return w


def score(p, y, ask, bid):
    side = p >= 0.5; right = side == (y == 1); px = np.where(side, ask, 1 - bid); conf = np.where(side, p, 1 - p)
    co = px + fee(px); ll = -np.mean(y * np.log(np.clip(p, 1e-4, 1)) + (1 - y) * np.log(np.clip(1 - p, 1e-4, 1)))
    out = dict(n=len(p), right=right.mean(), ll=ll)
    for th in (0.70, 0.80, 0.90):
        m = conf >= th
        if m.sum(): out[f"c{int(th * 100)}"] = dict(cov=m.mean(), right=right[m].mean(), px=px[m].mean(), roi=(right[m] - co[m]).sum() / co[m].sum())
    v = conf - px - fee(px) >= 0.03                               # "value": forecast beats the ask by 3 pts after fees
    if v.sum(): out["value"] = dict(cov=v.mean(), right=right[v].mean(), px=px[v].mean(), roi=(right[v] - co[v]).sum() / co[v].sum())
    return out


def show(tag, r):
    s = f"  {tag:30s} n={r['n']:6d} right {r['right']:.1%} · logloss {r['ll']:.4f}"
    for k in ("c70", "c80", "c90", "value"):
        if k in r: s += f" | {k} cov {r[k]['cov']:.0%} right {r[k]['right']:.1%} @{r[k]['px'] * 100:.0f}¢ {r[k]['roi']:+.1%}/$"
    P(s)


COEF = {}
for nm, T in STAGES:
    X = S[S.stage == nm]; tr, te = X[X.day < half], X[X.day >= half]
    if len(tr) < 200 or len(te) < 200: P(f"\n{nm}: not enough rows"); continue
    Ftr, names = feats(tr); Fte, _ = feats(te)
    w = fit(Ftr, tr.up.values.astype(float))
    pB = 1 / (1 + np.exp(-(np.column_stack([np.ones(len(te)), Fte]) @ w)))
    wr = fit(Fte, te.up.values.astype(float))                    # reverse check: fit on newer, judge older
    pBr = 1 / (1 + np.exp(-(np.column_stack([np.ones(len(tr)), Ftr]) @ wr)))
    P(f"\n── {nm} ({T:.0f} min left) · train {len(tr):,} / test {len(te):,}")
    show("K  Kalshi mid (newer)", score(te.mid.values, te.up.values, te.ask.values, te.bid.values))
    if HAS_SPOT: show("F  spot vs target (newer)", score(Phi(te.zf.fillna(0)), te.up.values, te.ask.values, te.bid.values))
    show("B  blend (newer)", score(pB, te.up.values, te.ask.values, te.bid.values))
    show("K  Kalshi mid (older)", score(tr.mid.values, tr.up.values, tr.ask.values, tr.bid.values))
    show("B  blend fit newer→older", score(pBr, tr.up.values, tr.ask.values, tr.bid.values))
    wa = fit(np.vstack([Ftr, Fte]), np.r_[tr.up.values, te.up.values].astype(float))
    COEF[nm] = dict(names=names, w=[round(float(v), 4) for v in wa])
    P("  blend weights (all days): " + ", ".join(f"{n}={v:+.3f}" for n, v in zip(["b0"] + names, wa)))
    P("  per market (newer, blend):")
    te = te.assign(p=pB)
    for c, G in te.groupby("c"):
        r = score(G.p.values, G.up.values, G.ask.values, G.bid.values); rk = score(G.mid.values, G.up.values, G.ask.values, G.bid.values)
        P(f"    {c:10s} n={r['n']:5d} right {r['right']:.1%} (Kalshi {rk['right']:.1%})"
          + (f" · ≥80% cov {r['c80']['cov']:.0%} right {r['c80']['right']:.1%}" if "c80" in r else ""))

# ---- stage transitions: does the check-in / final agree with the opening, and what does agreement mean? ----
P("\n── stage agreement (Kalshi-mid sides, all days)")
W = S.pivot_table(index="ticker", columns="stage", values="mid", aggfunc="first").dropna()
W = W.join(S.groupby("ticker").agg(up=("up", "first"), day=("day", "first")))
o, c_, f = W.OPENING >= 0.5, W.CHECKIN >= 0.5, W.FINAL >= 0.5; up = W.up == 1
P(f"  windows {len(W):,} · opening right {(o == up).mean():.1%} · check-in right {(c_ == up).mean():.1%} · final right {(f == up).mean():.1%}")
aff = o == c_
P(f"  check-in AFFIRMS opening {aff.mean():.0%}: then final right {(f[aff] == up[aff]).mean():.1%}, opening side right {(o[aff] == up[aff]).mean():.1%}")
P(f"  check-in CHANGES opening {(~aff).mean():.0%}: then check-in side right {(c_[~aff] == up[~aff]).mean():.1%}, final right {(f[~aff] == up[~aff]).mean():.1%}")
fa = c_ == f
P(f"  final AFFIRMS check-in {fa.mean():.0%} (right {(f[fa] == up[fa]).mean():.1%}) · final CHANGES it {(~fa).mean():.0%} (final right {(f[~fa] == up[~fa]).mean():.1%})")
for th in (0.70, 0.80):
    oc = (W.OPENING >= th) | (W.OPENING <= 1 - th)
    P(f"  opening ≥{th:.0%} confident: {oc.mean():.0%} of windows, right {(o[oc] == up[oc]).mean():.1%}, kept to final {(o[oc] == f[oc]).mean():.0%}")

# ---- whales: a big Kalshi order in the window so far ----
P("\n── Kalshi whale flow (big-money orders so far in the window)")
for nm, T in STAGES:
    X = S[(S.stage == nm) & (S.bigcum.abs() > 0)]
    if len(X) < 50: P(f"  {nm}: {len(X)} windows with whale flow (too few)"); continue
    ws = X.bigcum > 0; ri = ws == (X.up == 1); px = np.where(ws, X.ask, 1 - X.bid); co = px + fee(px)
    agree = ws == (X.mid >= 0.5)
    P(f"  {nm}: {len(X):,} windows · follow-the-whale right {ri.mean():.1%} @{px.mean() * 100:.0f}¢ {(ri - co).sum() / co.sum():+.1%}/$"
      f" · with Kalshi's favourite {agree.mean():.0%} (right {ri[agree].mean():.1%}) · against it (right {ri[~agree].mean():.1%}, n {(~agree).sum()})")

P("\nSTAGES_JSON " + json.dumps(dict(profile=K.PROFILE, days=len(days), spot=bool(HAS_SPOT), coef=COEF)))
P("STAGES DONE")
