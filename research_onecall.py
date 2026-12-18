"""One steady call per window (user 2026-12-18: "the calls don't need to come immediately ... I really don't like when it
switches back and forth"). Read-only research. Every minute of every window the Dell forecast (logistic blend of Kalshi's
mid, spot vs target, Kalshi momentum and flow, fit per time bucket on the OLDER half of the days) is computed. A rule makes
ONE call per window: the first minute, no earlier than E min left and no later than 3 min left, where the forecast is >= C
for the same side for k minutes in a row. No call if that never happens. Judged on the NEWER half (and reversed):
coverage, right %, minutes left at the call, how often the forecast later swung >=50% the other way after the call
("would have flipped"), and buying the side at the ask after fees."""
import math
import numpy as np, pandas as pd, kalshi_whale as K
P = lambda *a: print(*a, flush=True)
fee = lambda a: np.ceil(np.round(7 * np.clip(a, .01, .99) * (1 - np.clip(a, .01, .99)), 6)) / 100
lg = lambda p: np.log(np.clip(p, 1e-3, 1 - 1e-3) / (1 - np.clip(p, 1e-3, 1 - 1e-3)))

kd = pd.concat([K.kcols(K.load_k(m)) for m in K.COMMS], ignore_index=True)
for c in ("up", "mid", "tl", "bid", "ask", "dmid1", "dmid5", "ofi3", "bf", "spx", "ssv", "strike", "ts"):
    kd[c] = pd.to_numeric(kd[c], errors="coerce") if c in kd else np.nan
kd = kd.dropna(subset=["up", "tl", "bid", "ask", "mid"]).sort_values(["ticker", "ts"])
kd = kd[(kd.tl <= 14.2) & (kd.tl >= 2.5)]
kd["m"] = kd.tl.round().astype(int)
kd = kd.sort_values("ts").groupby(["ticker", "m"]).tail(1)                 # one reading per minute
kd["c"] = kd.ticker.map(K.comm_of); kd["day"] = pd.to_datetime(kd.ts, unit="s").dt.date
kd["bigcum"] = kd.groupby("ticker").bf.cumsum().fillna(0) if "bf" in kd else 0.0
HAS = K.CRYPTO and kd.spx.notna().mean() > 0.5
kd["zf"] = (np.log(kd.spx / kd.strike.where(kd.strike > 0)) / (kd.ssv.clip(lower=1e-5) * np.sqrt((kd.tl - 0.5).clip(lower=0.25)))).clip(-6, 6) if HAS else 0.0
kd["zf"] = kd.zf.fillna(0)
days = sorted(kd.day.unique()); half = days[len(days) // 2]
P(f"════ {K.PROFILE} · {kd.ticker.nunique():,} windows · {len(days)} days ({days[0]} → {days[-1]}) · spot {HAS}")


def F(X):
    cols = [lg(X.mid), X.dmid1.fillna(0), X.dmid5.fillna(0), X.ofi3.fillna(0), np.sign(X.bigcum) * np.log1p(X.bigcum.abs()) / 5]
    if HAS: cols.insert(1, X.zf)
    return np.column_stack(cols)


def fit(X, y, lam=1.0):
    A = np.column_stack([np.ones(len(X)), X]); w = np.zeros(A.shape[1]); w[1] = 1.0
    for _ in range(30):
        p = 1 / (1 + np.exp(-A @ w)); g = A.T @ (p - y) + lam * np.r_[0, w[1:] - np.r_[1, np.zeros(len(w) - 2)]]
        H = (A * (p * (1 - p))[:, None]).T @ A + lam * np.diag(np.r_[0, np.ones(len(w) - 1)])
        w -= np.linalg.solve(H, g)
    return w


BK = [(11, 14), (8, 10), (5, 7), (3, 4)]
def forecast(train, X):
    p = np.full(len(X), np.nan)
    for lo, hi in BK:
        tr = train[(train.m >= lo) & (train.m <= hi)]; mk = ((X.m >= lo) & (X.m <= hi)).values
        if len(tr) < 300 or not mk.any(): continue
        w = fit(F(tr), tr.up.values.astype(float))
        p[mk] = 1 / (1 + np.exp(-(np.column_stack([np.ones(mk.sum()), F(X[mk])]) @ w)))
    return p


def run(X, E, C, k):
    """X: one half with column p. Returns per-window call rows."""
    out = []
    for tk, G in X.groupby("ticker", sort=False):
        G = G.sort_values("m", ascending=False); ps = G.p.values; ms = G.m.values
        run_side, run_n, call = None, 0, None
        for i in range(len(G)):
            if np.isnan(ps[i]): run_side, run_n = None, 0; continue
            sd = ps[i] >= 0.5; cf = max(ps[i], 1 - ps[i])
            if cf >= C: run_n = run_n + 1 if run_side == sd else 1; run_side = sd
            else: run_side, run_n = None, 0
            if ms[i] <= E and ms[i] >= 3 and run_n >= k + 1:
                call = i; break
        if call is None: out.append(dict(tk=tk, call=False)); continue
        g = G.iloc[call]; sd = ps[call] >= 0.5
        later = ps[call + 1:]; later = later[~np.isnan(later)]
        flip = bool(((later < 0.5) if sd else (later >= 0.5)).any()) if len(later) else False
        px = g.ask if sd else 1 - g.bid
        out.append(dict(tk=tk, call=True, right=sd == (g.up == 1), m=ms[call], flip=flip, px=px, conf=max(ps[call], 1 - ps[call])))
    return pd.DataFrame(out)


def summ(R):
    C = R[R.call]
    if not len(C): return "no calls"
    co = C.px + fee(C.px)
    return (f"cov {len(C) / len(R):5.1%} · right {C.right.mean():5.1%} · said {C.conf.mean():4.1%} · at {C.m.mean():4.1f} min left"
            f" · forecast later swung {C.flip.mean():5.1%} · ask {C.px.mean() * 100:3.0f}¢ {(C.right - co).sum() / co.sum():+6.1%}/$")


old, new = kd[kd.day < half].copy(), kd[kd.day >= half].copy()
new["p"] = forecast(old, new); old["p"] = forecast(new, old)
P("\n── reference: the current 3 stages (opening 13, check-in 10, final 5 min left), forecast side at each, newer half")
for m in (13, 10, 5):
    X = new[new.m == m]; X = X[X.p.notna()]
    P(f"  {m:2d} min left: right {((X.p >= .5) == (X.up == 1)).mean():.1%} (n {len(X):,})")
W = new[new.m.isin([13, 10, 5])].pivot_table(index="ticker", columns="m", values="p")
W = W.dropna()
sw = ((W[13] >= .5) != (W[10] >= .5)) | ((W[10] >= .5) != (W[5] >= .5))
P(f"  windows where the shown call switched sides at least once: {sw.mean():.1%}")

P("\n── ONE call per window: earliest E min left · needs C for k+1 minutes in a row · judged on the NEWER half | reversed (older)")
res = []
for E in (13, 11, 9, 7, 5):
    for C in (0.70, 0.75, 0.80, 0.85, 0.90):
        for k in (0, 1, 2):
            a, b = run(new, E, C, k), run(old, E, C, k)
            A_, B_ = a[a.call], b[b.call]
            if len(A_) < 100 or len(B_) < 100: continue
            res.append(dict(E=E, C=C, k=k, cov=len(A_) / len(a), right=A_.right.mean(), rightB=B_.right.mean(), flip=A_.flip.mean(), m=A_.m.mean(),
                            roi=((A_.right - A_.px - fee(A_.px)).sum() / (A_.px + fee(A_.px)).sum()), roiB=((B_.right - B_.px - fee(B_.px)).sum() / (B_.px + fee(B_.px)).sum())))
            P(f"  E{E:2d} C{C:.2f} k{k}  new: {summ(a)}  | old right {B_.right.mean():.1%} cov {len(B_) / len(b):.0%} {res[-1]['roiB']:+.1%}/$")
R = pd.DataFrame(res)
P("\n── best by accuracy with coverage ≥ 50% (both halves ≥ that accuracy − 1 pt)")
Q = R[(R["cov"] >= 0.5) & (R.rightB >= R.right - 0.01)].sort_values("right", ascending=False).head(8)
for _, r in Q.iterrows():
    P(f"  E{int(r.E)} C{r.C:.2f} k{int(r.k)}: cov {r['cov']:.0%} right {r.right:.1%} (older {r.rightB:.1%}) at {r.m:.1f} min left · later swung {r.flip:.1%} · {r.roi:+.1%}/$ (older {r.roiB:+.1%})")
P("── best by accuracy with coverage ≥ 30%")
Q = R[(R["cov"] >= 0.3) & (R.rightB >= R.right - 0.01)].sort_values("right", ascending=False).head(8)
for _, r in Q.iterrows():
    P(f"  E{int(r.E)} C{r.C:.2f} k{int(r.k)}: cov {r['cov']:.0%} right {r.right:.1%} (older {r.rightB:.1%}) at {r.m:.1f} min left · later swung {r.flip:.1%} · {r.roi:+.1%}/$ (older {r.roiB:+.1%})")
# ---- settings for the Dell: buckets fit on ALL days, plus the chosen rule's tested numbers on both halves ----
import json
CH = dict(E=9, C=0.85, k=1)
a, b = run(new, **CH), run(old, **CH); A_, B_ = a[a.call], b[b.call]
names = ["lmid"] + (["z"] if HAS else []) + ["dmid1", "dmid5", "ofi3", "whale"]
COEF = {}
for lo, hi in BK:
    tr = kd[(kd.m >= lo) & (kd.m <= hi)]
    if len(tr) >= 300: COEF[f"{lo}-{hi}"] = dict(names=names, w=[round(float(v), 4) for v in fit(F(tr), tr.up.values.astype(float))])
P("\nONECALL_JSON " + json.dumps(dict(profile=K.PROFILE, days=len(days), rule=CH, coef=COEF,
    tested=dict(right=round(float(A_.right.mean()), 3), right_older=round(float(B_.right.mean()), 3), cov=round(len(A_) / len(a), 3),
                min_left=round(float(A_.m.mean()), 1), swung=round(float(A_.flip.mean()), 3),
                switch_before=round(float(sw.mean()), 3)))))
P("ONECALL DONE")
