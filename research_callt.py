"""⭐ How low can the call bar go? (read-only, 2026-12-05). User: keep track of what % each call was at and whether it was
right, and use it to slowly work the call % down. Walk-forward on every stored window: the model is trained ONLY on older
days and tested on the next block of days (two blocks: 60→80% and 80→100% of days), then replayed like the live bot:
the FIRST minute a side is ≥T on BOTH the model and Kalshi's mid, ≥4.5 min left, price ≤90¢ = the call (one per window).
For each bar T: calls/day, how often right, average price paid (ask + taker fee), P&L per $ held to the close.
A bar is usable only if it wins MORE often than it costs in BOTH test blocks."""
import numpy as np, pandas as pd, kalshi_whale as K
P = lambda *a: print(*a, flush=True)
fee = lambda a: np.ceil(7 * np.clip(a, .01, .99) * (1 - np.clip(a, .01, .99)) - 1e-9) / 100
D = pd.concat([K.kframe(K.load_k(m)) for m in K.COMMS], ignore_index=True)
D["day"] = pd.to_datetime(D.cl, unit="s", utc=True).dt.tz_convert("America/New_York").dt.date
days = sorted(D.day.unique()); P(f"{K.PROFILE}: {D.ticker.nunique():,} windows · {len(days)} days ({days[0]} → {days[-1]})")
TS = (0.70, 0.72, 0.74, 0.76, 0.78, 0.80, 0.82, 0.84)
res = {}
for nm, a, b in (("block A", 0.6, 0.8), ("block B", 0.8, 1.0)):
    d0, d1 = days[int(len(days) * a)], days[min(int(len(days) * b), len(days) - 1)]
    tr = D[D.day < d0]; te = D[(D.day >= d0) & ((D.day <= d1) if b == 1.0 else (D.day < d1))].copy()
    M = K.train_on(tr); te["p"] = K.p_of(M, te); nd = te.day.nunique()
    up = te.p >= 0.5; te["ps"] = np.where(up, te.p, 1 - te.p); te["ms"] = np.where(up, te["mid"], 1 - te["mid"])
    te["px"] = np.where(up, te.ask, 1 - te.bid); te["won"] = (up == (te.up == 1)).astype(float); te["side_ok"] = (te["mid"] >= 0.5) == up
    P(f"\n== {nm}: trained on {tr.day.nunique()} days before {d0}, tested on {nd} days")
    for T in TS:
        x = te[(te.ps >= T) & (te.ms >= T) & te.side_ok & (te.tl >= 4.5) & (te.px <= 0.90)].sort_values("ts").groupby("ticker").head(1)
        if not len(x): continue
        co = x.px + fee(x.px); pl = float((x.won - co).sum() / co.sum())
        res.setdefault(T, {})[nm] = (len(x), float(x.won.mean()), float(co.mean()), pl, len(x) / nd)
        bands = " · ".join(f"{lo:.0%}-{hi:.0%}: {g.won.mean():.0%} of {len(g)}" for lo, hi in ((T, T + .04), (T + .04, T + .1), (T + .1, 1.01))
                            if len(g := x[(x.ms >= lo) & (x.ms < hi)]) >= 10)
        P(f"  bar {T:.0%}: {len(x):5d} calls ({len(x) / nd:5.1f}/day) · right {x.won.mean():.1%} · cost {co.mean() * 100:.1f}¢ · P&L {pl:+.1%}/$ · median {x.tl.median():.1f} min left | by Kalshi price at the call: {bands}")
P("\n== usable bars (win rate > cost AND P&L > 0 in both blocks)")
for T in TS:
    r = res.get(T, {})
    if len(r) < 2: continue
    (na, wa, ca, pa, _), (nb, wb, cb, pb, _) = r["block A"], r["block B"]
    ok = wa > ca and wb > cb and pa > 0 and pb > 0
    P(f"  {T:.0%}: A {wa:.1%} vs {ca * 100:.0f}¢ ({pa:+.1%}) n {na} | B {wb:.1%} vs {cb * 100:.0f}¢ ({pb:+.1%}) n {nb}  {'✅' if ok else '—'}")
