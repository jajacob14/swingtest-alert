"""💸 Scalp accuracy, day-by-day walk-forward (read-only). User 2026-12-04: pushed scalps hit about 1 in 2 — make the ones
that get pushed hit far more often. From the order-book ticks the bots log (~2-3 s): every ~10 s, the cheap side (3-35¢):
does its BID reach +10¢ within H seconds? For each test day the models train ONLY on earlier days (like live), then the
day is replayed exactly like the live bot: one call per market per window, the first moment the score clears the bar.

Compared: A = the live logistic (same 12 features) · B = A + time of day, minutes-left / price buckets, market and the
side's recent bounce shape (5-s move, fall from the 5-min high, rise from the 5-min low) · C = gradient boosting on B.
Reported per bar: calls/day, how many popped (the number the user sees), P&L per $ (buy at the ask + taker fee, resting
limit sell at +10¢ = no fee, else sell at the bid when time runs out), and the same split by hour / minutes left / price."""
import json
import numpy as np, pandas as pd, kalshi_whale as K
from datetime import datetime
from sklearn.ensemble import HistGradientBoostingClassifier
from sklearn.metrics import roc_auc_score
P = lambda *a: print(*a, flush=True)
tf = lambda a: 0.07 * np.clip(a, .01, .99) * (1 - np.clip(a, .01, .99))          # taker fee per contract (rounded once per order)
T = K.read_gz(f"{K.DATA}/ticks.csv.gz", ["ts", "c", "tk", "yb", "ya", "qb", "qa", "spot"])
for c in ("ts", "yb", "ya", "qb", "qa", "spot"): T[c] = pd.to_numeric(T[c], errors="coerce")
T = T.dropna(subset=["ts", "yb", "ya"]).sort_values(["tk", "ts"])
cl = {}
for m in K.COMMS:
    d = K.load_k(m)
    if len(d): cl.update(d.dropna(subset=["close"]).groupby("ticker").close.first().map(K.ts_of).to_dict())
T = T[T.tk.isin(cl)]; T["cl"] = T.tk.map(cl)
P(f"{K.PROFILE}: {len(T):,} ticks on {T.tk.nunique():,} settled windows")
HS = (120, 180, 300)
rows = []
for tk, g in T.groupby("tk"):
    ts, yb, ya = g.ts.to_numpy(), g.yb.to_numpy(), g.ya.to_numpy(); qb, qa = g.qb.to_numpy(float), g.qa.to_numpy(float)
    sp = g.spot.to_numpy(float); c0 = g.cl.iloc[0]; mid = (yb + ya) / 2; nxt = -1e9
    for i in range(len(ts)):
        if ts[i] < nxt: continue
        tl = (c0 - ts[i]) / 60
        if tl < 1 or tl > 14: continue
        up = ya[i] <= 1 - yb[i]; ask = ya[i] if up else 1 - yb[i]
        if not 0.03 <= ask <= 0.35: continue
        nxt = ts[i] + 10; s = 1 if up else -1
        def back(sec):
            j = np.searchsorted(ts, ts[i] - sec); return (mid[i] - mid[j]) * s if j < i else 0.0
        j60 = np.searchsorted(ts, ts[i] - 60); w = mid[j60:i + 1]
        j300 = np.searchsorted(ts, ts[i] - 300); w5 = mid[j300:i + 1] * s + (0 if up else 1)    # the side's own mid, last 5 min
        churn = float(np.abs(np.diff(w)).sum()) if len(w) > 1 else 0.0
        bsz, asz = (qb[i], qa[i]) if up else (qa[i], qb[i])
        imb = (bsz - asz) / (bsz + asz + 1) if bsz == bsz and asz == asz else 0.0
        def sret(sec):
            j = np.searchsorted(ts, ts[i] - sec)
            return float(np.log(sp[i] / sp[j]) * 1e4 * s) if j < i and sp[i] == sp[i] and sp[j] == sp[j] and sp[j] > 0 else 0.0
        r = dict(tk=tk, c=g.c.iloc[0], t=ts[i], tl=tl, ask=ask, spread=ya[i] - yb[i], d5=back(5), d10=back(10), d30=back(30), d60=back(60),
                 d120=back(120), churn=churn, imb=imb, s10=sret(10), s30=sret(30), s60=sret(60),
                 fall5=float(w5.max() - w5[-1]) if len(w5) else 0.0, rise5=float(w5[-1] - w5.min()) if len(w5) else 0.0)
        bidside = yb if up else 1 - ya
        for H in HS:
            k = np.searchsorted(ts, min(ts[i] + H, c0 - 5), side="right"); fut = bidside[i + 1:k]
            hit = len(fut) and fut.max() >= ask + 0.10 - 1e-9
            r[f"hit{H}"] = int(bool(hit)); r[f"exit{H}"] = float(fut[-1]) if len(fut) else float(bidside[i])
        rows.append(r)
X = pd.DataFrame(rows)
if len(X) < 5000: P(f"only {len(X)} samples — not enough yet"); raise SystemExit
et_ = pd.to_datetime(X.t, unit="s", utc=True).dt.tz_convert("America/New_York")
X["day"] = et_.dt.date; X["hour"] = et_.dt.hour
X["hs"], X["hc"] = np.sin(2 * np.pi * X.hour / 24), np.cos(2 * np.pi * X.hour / 24)
HB = ((0, 6), (6, 9), (9, 12), (12, 16), (16, 20), (20, 24)); TB = ((1, 3), (3, 6), (6, 9), (9, 14.1)); PB = ((0, .1), (.1, .2), (.2, .36))
for a, b in HB: X[f"h{a}"] = ((X.hour >= a) & (X.hour < b)).astype(float)
for a, b in TB: X[f"t{a}"] = ((X.tl >= a) & (X.tl < b)).astype(float)
for a, b in PB: X[f"p{int(a * 100)}"] = ((X.ask >= a) & (X.ask < b)).astype(float)
for c in K.COMMS: X[f"m_{c}"] = (X.c == c).astype(float)
FA = ["ask", "tl", "spread", "d10", "d30", "d60", "d120", "churn", "imb"] + (["s10", "s30", "s60"] if K.CRYPTO else [])
FB = FA + ["d5", "fall5", "rise5", "hs", "hc"] + [f"h{a}" for a, _ in HB] + [f"t{a}" for a, _ in TB] + [f"p{int(a * 100)}" for a, _ in PB] + [f"m_{c}" for c in K.COMMS]
days = sorted(X.day.unique()); test_days = days[3:]
P(f"samples {len(X):,} · {len(days)} days ({days[0]} → {days[-1]}) · walk-forward test days {len(test_days)}")

def logit(TR, F, y, lam=1.0):
    mu, sd = TR[F].mean().to_numpy(), TR[F].std().replace(0, 1).to_numpy(); Z = lambda D_: np.clip((D_[F].to_numpy(float) - mu) / sd, -6, 6)
    w = np.zeros(len(F) + 1); Xt = np.column_stack([np.ones(len(TR)), Z(TR)])
    for _ in range(30):
        p_ = 1 / (1 + np.exp(-Xt @ w)); Wt = p_ * (1 - p_) + 1e-9
        w -= np.linalg.solve((Xt * Wt[:, None]).T @ Xt + lam * np.eye(len(w)), Xt.T @ (p_ - y) + lam * np.r_[0, w[1:]])
    return (lambda D_: 1 / (1 + np.exp(-np.column_stack([np.ones(len(D_)), Z(D_)]) @ w))), mu, sd, w

def first_calls(D_, p, thr):
    """Live replay: the first moment per window the score clears the bar."""
    s_ = D_.assign(p=p)[p >= thr]; return s_.sort_values("t").groupby("tk").head(1)

def pl(G, H):
    co = G.ask + tf(G.ask); ex = np.where(G[f"hit{H}"] == 1, (G.ask + .10).clip(upper=.99), G[f"exit{H}"] - tf(G[f"exit{H}"]))
    return (ex - co).sum() / max(co.sum(), 1e-9)

SUM = {}
for H in HS:
    preds = {k: [] for k in ("A", "B", "C")}; aucs = {k: [] for k in preds}
    for d in test_days:
        TR, TE = X[X.day < d], X[X.day == d]
        if len(TE) < 200: continue
        y = TR[f"hit{H}"].to_numpy(float)
        fa = logit(TR, FA, y)[0]; fb = logit(TR, FB, y, 3.0)[0]
        gb = HistGradientBoostingClassifier(max_iter=250, learning_rate=0.05, max_leaf_nodes=31, min_samples_leaf=300, random_state=0).fit(TR[FB], y)
        for k, p in (("A", fa(TE)), ("B", fb(TE)), ("C", gb.predict_proba(TE[FB])[:, 1])):
            preds[k].append(TE.assign(p=p))
            if TE[f"hit{H}"].nunique() > 1: aucs[k].append(roc_auc_score(TE[f"hit{H}"], p))
    P(f"\n================ hold up to {H}s (+10¢ target) ================")
    for k, nm in (("A", "A live features"), ("B", "B + time/market/bounce"), ("C", "C boosted")):
        if not preds[k]: continue
        D_ = pd.concat(preds[k]); nd = D_.day.nunique()
        P(f"  {nm}: AUC {np.mean(aucs[k]):.3f} · base pop {D_[f'hit{H}'].mean():.1%}")
        for thr in (0.55, 0.60, 0.65, 0.70, 0.75, 0.80, 0.85):
            G = first_calls(D_, D_.p.to_numpy(), thr)
            if len(G) < 20: continue
            per = G.groupby("day").apply(lambda x: pl(x, H), include_groups=False)
            P(f"    bar {thr:.0%}: {len(G):5,} calls ({len(G) / nd:4.0f}/day) · popped {G[f'hit{H}'].mean():5.1%} · said {G.p.mean():5.1%} · "
              f"P&L {pl(G, H):+6.1%} per $ · days + {(per > 0).mean():.0%}")
            SUM[(H, k, thr)] = (len(G) / nd, G[f"hit{H}"].mean(), pl(G, H))
        # calibration of every sample (what the % on a push should say)
        q = pd.cut(D_.p, [0, .4, .5, .6, .7, .8, .9, 1.0])
        P("    calibration: " + " · ".join(f"{iv.left:.0%}-{iv.right:.0%} → {x[f'hit{H}'].mean():.0%} (n {len(x):,})" for iv, x in D_.groupby(q, observed=True)))
    # where the strict picks work (model B at 75%): by hour, minutes left, price, market
    if preds["B"]:
        D_ = pd.concat(preds["B"]); G = first_calls(D_, D_.p.to_numpy(), 0.70)
        if len(G) >= 50:
            P("  B ≥70% picks by hour (ET): " + " · ".join(f"{a}-{b}h {x[f'hit{H}'].mean():.0%} n{len(x)} {pl(x, H):+.0%}" for a, b in HB if len(x := G[(G.hour >= a) & (G.hour < b)]) >= 10))
            P("  …by minutes left: " + " · ".join(f"{a}-{b:g}m {x[f'hit{H}'].mean():.0%} n{len(x)} {pl(x, H):+.0%}" for a, b in TB if len(x := G[(G.tl >= a) & (G.tl < b)]) >= 10))
            P("  …by price: " + " · ".join(f"{a * 100:.0f}-{b * 100:.0f}¢ {x[f'hit{H}'].mean():.0%} n{len(x)} {pl(x, H):+.0%}" for a, b in PB if len(x := G[(G.ask >= a) & (G.ask < b)]) >= 10))
            P("  …by market: " + " · ".join(f"{c} {x[f'hit{H}'].mean():.0%} n{len(x)} {pl(x, H):+.0%}" for c, x in G.groupby("c") if len(x) >= 10))

# portable model B for the live bot, fitted on every day (hold = SCALP_H, default 5 min); with the walk-forward record by bar
import os
H = int(os.getenv("SCALP_H", "300")); f, mu, sd, w = logit(X, FB, X[f"hit{H}"].to_numpy(float), 3.0)
cal = []
if (H, "B", 0.70) in SUM:
    D_ = []
    for d in test_days:
        TR, TE = X[X.day < d], X[X.day == d]
        if len(TE) >= 200: D_.append(TE.assign(p=logit(TR, FB, TR[f"hit{H}"].to_numpy(float), 3.0)[0](TE)))
    D_ = pd.concat(D_)
    for lo in np.arange(0.40, 0.95, 0.05):
        G = first_calls(D_[D_.tl >= 3], D_[D_.tl >= 3].p.to_numpy(), lo)      # live: no scalp calls under 3 min left
        if len(G) >= 30: cal.append([round(float(lo), 2), round(float(G[f"hit{H}"].mean()), 3), int(len(G)), round(float(pl(G, H)), 3)])
P("\nwalk-forward one-per-window record by bar (bar, popped, calls, P&L per $): " + json.dumps(cal))
P("SCALP_TICK2 " + json.dumps(dict(F=FB, H=H, mu=[round(float(x), 6) for x in mu], sd=[round(float(x), 6) for x in sd], w=[round(float(x), 5) for x in w],
                                   HB=HB, TB=TB, PB=PB, cal=cal), separators=(",", ":")))
