"""Call timing (2026-12-14, user: "I'd prefer the call came a few min later as opposed to flip at the 10-7 min mark").
Replays the bot's ⭐ rule on minute_log (every minute's model %, Kalshi mid/bid/ask) with a "no new calls before X min left"
setting. First call per window at or after that point, same price cap / min-left / bar. Reports right %, avg price, profit
per $ after fees, how often the price later went against the call (a flip: the other side ≥80% on Kalshi before the
close), and calls per day. Older / newer halves of the days so a choice has to hold in both."""
import numpy as np, pandas as pd, kalshi_whale as K
M = K.read_gz(f"{K.DATA}/minute_log.csv.gz", list(K.MIN_COLS))
for k in ("t1", "tl", "p", "mid", "bid", "ask", "up"): M[k] = pd.to_numeric(M[k], errors="coerce")
M = M.dropna(subset=["t1", "tl", "p", "mid", "bid", "ask", "up"]); M = M[M.t1 > M.t1.max() - 21 * 86400]
T = K.CALL_T; print(f"{K.PROFILE}: {len(M)} logged minutes, {M.t1.nunique()} windows, {(M.t1.max() - M.t1.min()) / 86400:.1f} days · bar {T:.0%} · price cap {K.CALL_MAXP:.0%} · min left {K.CALL_MINLEFT}")
up = M.p >= 0.5; M = M.assign(ps=np.where(up, M.p, 1 - M.p), ms=np.where(up, M["mid"], 1 - M["mid"]), px=np.where(up, M.ask, 1 - M.bid), side=up.astype(int),
                              won=(up == (M.up == 1)).astype(float))
ok = (M.ps >= T) & (M.ms >= T) & ((M["mid"] >= 0.5) == up) & (M.tl >= K.CALL_MINLEFT) & (M.px <= K.CALL_MAXP)
# flips: after the call minute, did Kalshi put the OTHER side at ≥80%?
M = M.sort_values(["t1", "c", "tl"], ascending=[True, True, False])
days = np.sort(M.t1.floordiv(86400).unique()); half = days[len(days) // 2]
def run(maxleft):
    x = M[ok & (M.tl <= maxleft)].groupby(["t1", "c"]).head(1)
    fl = []
    for (t1, c), r in zip(x[["t1", "c"]].itertuples(index=False), x.itertuples()):
        later = M[(M.t1 == t1) & (M.c == c) & (M.tl < r.tl)]
        other = (1 - later["mid"]) if r.side == 1 else later["mid"]
        fl.append(bool((other >= 0.80).any()))
    x = x.assign(flip=fl, cost=x.px + K.feev(x.px), day=x.t1 // 86400)
    def st(g):
        if not len(g): return "n 0"
        return f"n {len(g):4d} ({len(g) / max(1, g.day.nunique()):.0f}/day) right {g.won.mean():.1%} · avg {g.px.mean() * 100:.0f}¢ · {((g.won - g.cost).sum() / g.cost.sum()):+.1%}/$ · flipped {g.flip.mean():.1%} · avg {g.tl.mean():.1f} min left"
    print(f"\n── no calls before {maxleft:>4} min left: ALL {st(x)}")
    print(f"      older half {st(x[x.day < half])}\n      newer half {st(x[x.day >= half])}")
for ml in (15, 9, 8, 7, 6.5, 6, 5.5): run(ml)
print("TIMING DONE")
