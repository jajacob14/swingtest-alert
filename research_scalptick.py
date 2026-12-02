"""Second-resolution scalp model (read-only). From the order-book ticks the live bots log (~2-3 s): every ~10 s in a
window, take the cheap side (3-35¢) and ask: does its BID rise +10¢ within the next H seconds? Features are things the
live bot knows at that instant (price, spread, book sizes, last 10/30/60/120 s moves, churn, time left, coin price
moves for crypto). Train on the older 70% of days, test on the newest 30%; compare hold times H; report AUC,
calibration and realistic P&L (buy at ask + fee; sell at +10¢ if reached, else at the bid when time runs out)."""
import json
import numpy as np, pandas as pd, kalshi_whale as K
from sklearn.ensemble import HistGradientBoostingClassifier
from sklearn.metrics import roc_auc_score
P = lambda *a: print(*a, flush=True)
fee = lambda a: np.ceil(7 * np.clip(a, .01, .99) * (1 - np.clip(a, .01, .99)) - 1e-9) / 100
T = K.read_gz(f"{K.DATA}/ticks.csv.gz", ["ts", "c", "tk", "yb", "ya", "qb", "qa", "spot"])
for c in ("ts", "yb", "ya", "qb", "qa", "spot"): T[c] = pd.to_numeric(T[c], errors="coerce")
T = T.dropna(subset=["ts", "yb", "ya"]).sort_values(["tk", "ts"])
cl = {}
for m in K.COMMS:
    d = K.load_k(m)
    if len(d): cl.update(d.dropna(subset=["close"]).groupby("ticker").close.first().map(K.ts_of).to_dict())
T = T[T.tk.isin(cl)]; T["cl"] = T.tk.map(cl)
P(f"{K.PROFILE}: {len(T):,} ticks on {T.tk.nunique():,} settled windows")
HS = (60, 120, 180, 300)
rows = []
for tk, g in T.groupby("tk"):
    ts, yb, ya = g.ts.to_numpy(), g.yb.to_numpy(), g.ya.to_numpy(); qb, qa = g.qb.to_numpy(float), g.qa.to_numpy(float)
    sp = g.spot.to_numpy(float); c0 = g.cl.iloc[0]; mid = (yb + ya) / 2
    nxt = -1e9
    for i in range(len(ts)):
        if ts[i] < nxt: continue
        tl = (c0 - ts[i]) / 60
        if tl < 1 or tl > 14: continue
        up = ya[i] <= 1 - yb[i]; ask = ya[i] if up else 1 - yb[i]
        if not 0.03 <= ask <= 0.35: continue
        nxt = ts[i] + 10
        s = 1 if up else -1
        def back(sec):
            j = np.searchsorted(ts, ts[i] - sec); return (mid[i] - mid[j]) * s if j < i else 0.0
        j60 = np.searchsorted(ts, ts[i] - 60); w = mid[j60:i + 1]
        churn = float(np.abs(np.diff(w)).sum()) if len(w) > 1 else 0.0
        bsz, asz = (qb[i], qa[i]) if up else (qa[i], qb[i])
        imb = (bsz - asz) / (bsz + asz + 1) if bsz == bsz and asz == asz else 0.0
        def sret(sec):
            j = np.searchsorted(ts, ts[i] - sec)
            return float(np.log(sp[i] / sp[j]) * 1e4 * s) if j < i and sp[i] == sp[i] and sp[j] == sp[j] and sp[j] > 0 else 0.0
        r = dict(tk=tk, c=g.c.iloc[0], t=ts[i], tl=tl, ask=ask, spread=ya[i] - yb[i], d10=back(10), d30=back(30), d60=back(60), d120=back(120),
                 churn=churn, imb=imb, s10=sret(10), s30=sret(30), s60=sret(60))
        bidside = yb if up else 1 - ya
        for H in HS:
            k = np.searchsorted(ts, min(ts[i] + H, c0 - 5), side="right")
            fut = bidside[i + 1:k]
            hit = len(fut) and fut.max() >= ask + 0.10 - 1e-9
            r[f"hit{H}"] = int(bool(hit)); r[f"exit{H}"] = float(fut[-1]) if len(fut) else float(bidside[i])
            r[f"ttp{H}"] = float(ts[i + 1 + int(np.argmax(fut >= ask + 0.10 - 1e-9))] - ts[i]) if hit else np.nan
        rows.append(r)
X = pd.DataFrame(rows)
if len(X) < 2000: P(f"only {len(X)} samples — not enough yet"); raise SystemExit
X["day"] = pd.to_datetime(X.t, unit="s").dt.date
days = sorted(X.day.unique()); cut = days[int(len(days) * 0.7)]
TR, TE = X[X.day < cut], X[X.day >= cut]
F = ["ask", "tl", "spread", "d10", "d30", "d60", "d120", "churn", "imb"] + (["s10", "s30", "s60"] if K.CRYPTO else [])
P(f"samples {len(X):,} · train {len(TR):,} ({days[0]}→{cut}) · test {len(TE):,} (from {cut})")
best = None
for H in HS:
    y, yt = TR[f"hit{H}"], TE[f"hit{H}"]
    m = HistGradientBoostingClassifier(max_iter=300, learning_rate=0.05, max_leaf_nodes=31, min_samples_leaf=200, random_state=0).fit(TR[F], y)
    p = m.predict_proba(TE[F])[:, 1]; auc = roc_auc_score(yt, p)
    co = TE.ask + fee(TE.ask); tg = (TE.ask + .10).clip(upper=.99)
    pl = np.where(yt == 1, tg - fee(tg), TE[f"exit{H}"] - fee(TE[f"exit{H}"])) - co
    P(f"\n== hold up to {H}s: base pop {yt.mean():.1%} · AUC {auc:.3f} · median time to pop {TE[f'ttp{H}'].median():.0f}s ==")
    q = pd.qcut(p, 10, labels=False, duplicates="drop")
    for k_ in sorted(set(q)):
        s_ = q == k_
        if k_ in (0, max(q)) or k_ % 3 == 0: P(f"  decile {k_ + 1}: predicted {p[s_].mean():5.1%} → popped {yt[s_].mean():5.1%} · P&L {pl[s_].sum() / co[s_].sum():+6.1%}")
    for thr in (0.5, 0.6, 0.7, 0.8):
        s_ = p >= thr
        if s_.sum() >= 50:
            r_ = pl[s_].sum() / co[s_].sum()
            P(f"  call if ≥{thr:.0%}: {s_.sum():5,} ({s_.mean():.1%} of samples) · popped {yt[s_].mean():.1%} · P&L {r_:+.1%} per $")
            if best is None or r_ > best[0]: best = (r_, H, thr, int(s_.sum()), float(yt[s_].mean()))
    # realistic fees for how the user trades: buy at the ask (taker fee 7%·p·(1-p), rounded once per order, so ~unrounded
    # per contract at size), sell with a RESTING limit order at +10¢ (maker: no fee); if time runs out, sell at the bid (taker)
    tf = lambda a: 0.07 * np.clip(a, .01, .99) * (1 - np.clip(a, .01, .99))
    co2 = TE.ask + tf(TE.ask); pl2 = np.where(yt == 1, tg, TE[f"exit{H}"] - tf(TE[f"exit{H}"])) - co2
    for thr in (0.0, 0.5, 0.6, 0.7):
        s_ = p >= thr
        if s_.sum() >= 50: P(f"  REALISTIC FEES · call if ≥{thr:.0%}: n {s_.sum():,} · popped {yt[s_].mean():.1%} · P&L {pl2[s_].sum() / co2[s_].sum():+.1%} per $")
P(f"\nBEST {K.PROFILE}: hold {best[1]}s, call if ≥{best[2]:.0%}: n {best[3]} · popped {best[4]:.0%} · P&L {best[0]:+.1%} per $" if best else "\nBEST: none")

# portable model for the live bot (logistic on the same tick features, 3-min hold): weights + how its top picks did
H = 180; y, yt = TR[f"hit{H}"].to_numpy(), TE[f"hit{H}"].to_numpy()
mu, sd = TR[F].mean().to_numpy(), TR[F].std().replace(0, 1).to_numpy()
Z = lambda D_: np.clip((D_[F].to_numpy(float) - mu) / sd, -6, 6)
w = np.zeros(len(F) + 1); Xt = np.column_stack([np.ones(len(TR)), Z(TR)])
for _ in range(30):
    p_ = 1 / (1 + np.exp(-Xt @ w)); Wt = p_ * (1 - p_) + 1e-9
    w -= np.linalg.solve((Xt * Wt[:, None]).T @ Xt + 1.0 * np.eye(len(w)), Xt.T @ (p_ - y))
pl_ = 1 / (1 + np.exp(-np.column_stack([np.ones(len(TE)), Z(TE)]) @ w))
P(f"\n== portable logistic, hold {H}s: AUC {roc_auc_score(yt, pl_):.3f} ==")
tf = lambda a: 0.07 * np.clip(a, .01, .99) * (1 - np.clip(a, .01, .99))
co2 = TE.ask + tf(TE.ask); tg = (TE.ask + .10).clip(upper=.99); pl2 = np.where(yt == 1, tg, TE[f"exit{H}"] - tf(TE[f"exit{H}"])) - co2
for thr in (0.5, 0.55, 0.6, 0.65, 0.7):
    s_ = pl_ >= thr
    if s_.sum() >= 30:
        g_ = TE[s_].assign(p=pl_[s_]).sort_values("t").groupby("tk").head(1)   # one call per window, like the live bot
        k_ = g_.index; ok = TE.loc[k_, f"hit{H}"]
        P(f"  call if ≥{thr:.0%}: samples {s_.sum():,} · one-per-window calls {len(g_):,} ({len(g_) / TE.tk.nunique():.0%} of windows) · "
          f"popped {ok.mean():.1%} · median wait {TE.loc[k_, f'ttp{H}'].median():.0f}s · P&L (limit sell) {pd.Series(pl2, index=TE.index).loc[k_].sum() / co2.loc[k_].sum():+.1%}")
P("SCALP_TICK " + json.dumps(dict(F=F, H=H, mu=[round(float(x), 6) for x in mu], sd=[round(float(x), 6) for x in sd], w=[round(float(x), 5) for x in w]), separators=(",", ":")))
