"""Execution test (read-only), from the live order-book ticks: for ⭐-style calls (Kalshi ≥80% with 5-9 min left, one per
window), compare
  TAKER: buy at the ask + taker fee (0.07·p·(1-p), rounded once per order ≈ unrounded per contract at size),
  MAKER: post a limit buy 1¢ above the bid (no fee, per Kalshi's fee schedule for these series); counted as filled
         only if the side's ASK later comes down to our price within 60 s (someone sells into us) — fills that come
         from the price moving against us are kept, so adverse selection is in the numbers.
All held to settlement. Crypto also: the final-minute 60-s-average math (settles on the average of the index over
the last 60 s vs the 60 s before the open) with Coinbase as a stand-in for the index."""
import math
import numpy as np, pandas as pd, kalshi_whale as K
P = lambda *a: print(*a, flush=True)
tf = lambda a: 0.07 * np.clip(a, .01, .99) * (1 - np.clip(a, .01, .99))
T = K.read_gz(f"{K.DATA}/ticks.csv.gz", ["ts", "c", "tk", "yb", "ya", "qb", "qa", "spot"])
for c in ("ts", "yb", "ya", "spot"): T[c] = pd.to_numeric(T[c], errors="coerce")
T = T.dropna(subset=["ts", "yb", "ya"]).sort_values(["tk", "ts"])
res = {}
for m in K.COMMS:
    d = K.load_k(m)
    if len(d): res.update(d.dropna(subset=["up"]).groupby("ticker").agg(up=("up", "first"), close=("close", "first"), strike=("strike", "first")).to_dict("index"))
T = T[T.tk.isin(res)]
P(f"{K.PROFILE}: {len(T):,} ticks · {T.tk.nunique():,} settled windows")
rows, late = [], []
for tk, g in T.groupby("tk"):
    r = res[tk]; c0 = K.ts_of(r["close"]); up_won = float(r["up"]) == 1
    ts, yb, ya, sp = g.ts.to_numpy(), g.yb.to_numpy(), g.ya.to_numpy(), g.spot.to_numpy(float)
    tl = (c0 - ts) / 60; mid = (yb + ya) / 2
    i = next((k for k in range(len(ts)) if 5 <= tl[k] <= 9 and max(mid[k], 1 - mid[k]) >= 0.80 and max(mid[k], 1 - mid[k]) < 0.97), None)
    if i is not None:
        up = mid[i] >= 0.5; ask = ya[i] if up else 1 - yb[i]; bid = yb[i] if up else 1 - ya[i]
        won = float(up == up_won); lim = min(bid + 0.01, ask - 0.01)
        later = (ts > ts[i]) & (ts <= ts[i] + 60); fut_ask = (ya if up else 1 - yb)[later]
        filled = lim > bid - 1e-9 and len(fut_ask) and fut_ask.min() <= lim + 1e-9
        rows.append(dict(c=g.c.iloc[0], ask=ask, bid=bid, lim=lim, won=won, filled=bool(filled), spread=ask - bid))
    if K.CRYPTO and np.isfinite(sp).sum() > 20 and r.get("strike") == r.get("strike"):
        k_ = float(r["strike"])
        for left in (45, 30, 15):
            j = np.searchsorted(ts, c0 - left)
            if j >= len(ts) or abs(ts[j] - (c0 - left)) > 4: continue
            w = (ts >= c0 - 60) & (ts <= ts[j]) & np.isfinite(sp)
            if w.sum() < 3 or not np.isfinite(sp[j]): continue
            done = (60 - left) / 60; est = done * np.nanmean(sp[w]) + (1 - done) * sp[j]     # rest of the minute at today's price
            vol = np.nanstd(np.diff(np.log(sp[(ts >= c0 - 300) & np.isfinite(sp)]))) if ((ts >= c0 - 300) & np.isfinite(sp)).sum() > 10 else np.nan
            if not np.isfinite(vol) or vol <= 0: continue
            sd = vol * np.sqrt(left / 2.5) * (1 - done) * sp[j]                                  # only the unfinished part can move
            z = (est - k_) / max(sd, 1e-9)
            pu = float(0.5 * (1 + math.erf(z / 2 ** .5)))
            late.append(dict(left=left, p_avg=pu, kalshi=mid[j], up=float(up_won), ask_up=ya[j], ask_dn=1 - yb[j]))
R = pd.DataFrame(rows)
if len(R):
    R["pl_t"] = R.won - R.ask - tf(R.ask); co_t = R.ask + tf(R.ask)
    F_ = R[R.filled]; pl_m = F_.won - F_.lim
    P(f"\n== ⭐-style calls ({len(R):,} windows): ==")
    P(f"  TAKER (buy at the ask + fee): won {R.won.mean():.1%} · paid {R.ask.mean() * 100:.1f}¢ · ROI {R.pl_t.sum() / co_t.sum():+.2%} per $")
    P(f"  MAKER (limit 1¢ over the bid, no fee): filled {R.filled.mean():.0%} within 60 s · won {F_.won.mean():.1%} when filled "
      f"(vs {R[~R.filled].won.mean():.1%} for the ones that didn't fill) · paid {F_.lim.mean() * 100:.1f}¢ · ROI {pl_m.sum() / F_.lim.sum():+.2%} per $")
    P(f"  spread at the call: median {R.spread.median() * 100:.0f}¢")
    for lo, hi in ((.80, .88), (.88, .93), (.93, .97)):
        x = R[(R.ask >= lo) & (R.ask < hi)]; xf = x[x.filled]
        if len(x) >= 30: P(f"  price {lo * 100:.0f}-{hi * 100:.0f}¢: taker ROI {x.pl_t.sum() / (x.ask + tf(x.ask)).sum():+.2%} (n {len(x)}) · maker ROI "
                           f"{(xf.won - xf.lim).sum() / max(xf.lim.sum(), 1e-9):+.2%} (filled {len(xf)}/{len(x)})")
Lt = pd.DataFrame(late)
if len(Lt):
    P("\n== crypto final minute: 60-s average math (Coinbase as the index) vs Kalshi's price ==")
    for left, x in Lt.groupby("left"):
        pick = x.p_avg >= 0.5; right = (pick == (x.up == 1)).mean(); k_right = ((x.kalshi >= .5) == (x.up == 1)).mean()
        brier = lambda q: ((q - x.up) ** 2).mean()
        sure = x[(x.p_avg >= .97) | (x.p_avg <= .03)]; s_up = sure.p_avg >= .5
        px = np.where(s_up, sure.ask_up, sure.ask_dn); won = (s_up == (sure.up == 1)).astype(float)
        ok = px <= 0.97; roi = ((won - px - tf(px))[ok]).sum() / max((px + tf(px))[ok].sum(), 1e-9)
        P(f"  {left}s left (n {len(x):,}): avg-math right {right:.1%} vs Kalshi favorite {k_right:.1%} · Brier {brier(x.p_avg):.4f} vs {brier(x.kalshi):.4f} · "
          f"'locked' (≥97%) cases {len(sure)}: won {won.mean() if len(sure) else float('nan'):.1%}, buyable ≤97¢ {ok.sum()} → ROI {roi:+.1%}")
