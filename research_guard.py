"""🛡 Is the call guard judging the calls the bot makes NOW? (read-only, 2026-12-07). The guard grades the last 3 days
of calls by price/time band. Since 2026-12-06 22:03 UTC calls must also pass the setup gate (setup score ≥ SETUP_GATE)
again. This splits calls2_log (every call: px, minutes left, said = setup score, won) and calls_log (longer history,
setup score, rev = a 🚨 flip was shown) into: all calls · calls the CURRENT rule allows (said ≥ gate) · calls made after
the fix. P&L per $ held to the close, after the taker fee."""
import time, numpy as np, pandas as pd, kalshi_whale as K
P = lambda *a: print(*a, flush=True)
FIX = 1796594580; G = K.SETUP_GATE; now = time.time()
def num(d, cols):
    for k in cols: d[k] = pd.to_numeric(d[k], errors="coerce")
    return d
def row(nm, g):
    if not len(g): return f"  {nm:28s} n=0"
    co = g.px + K.feev(g.px); pl = float((g.won - co).sum() / co.sum())
    return f"  {nm:28s} n={len(g):4d} right {g.won.mean():5.1%} · paid {g.px.mean() * 100:4.1f}¢ · P&L {pl:+6.1%}/$"
def bands(d, title):
    P(f"\n── {title}")
    for nm, lo, hi in (("≤82¢", 0, .82), ("83-86¢", .82, .86), ("87-90¢", .86, .90), ("91¢+", .90, 1.01)):
        P(row(nm, d[(d.px > lo) & (d.px <= hi)]))
    for nm, lo, hi in (("<7 min", 0, 7), ("7-10 min", 7, 10), ("10+ min", 10, 16)):
        P(row(nm, d[(d.tl >= lo) & (d.tl < hi)]))
    P(row("ALL", d))
c2 = num(K.read_gz(f"{K.DATA}/calls2_log.csv.gz", list(K.CALL2_COLS)), ("t1", "won", "px", "said", "tl", "ps", "ms"))
c2 = c2.dropna(subset=["t1", "won", "px", "tl"])
P(f"{K.PROFILE}: calls2_log {len(c2)} graded calls · setup gate {G:.0%} · fix at 2026-12-06 22:03 UTC")
for days in (3, 7):
    d = c2[c2.t1 > now - days * 86400]
    bands(d, f"calls2 last {days}d · ALL calls")
    bands(d[d.said >= G], f"calls2 last {days}d · only calls the CURRENT rule allows (said ≥ {G:.0%})")
    bands(d[d.said < G], f"calls2 last {days}d · calls the gate now blocks (said < {G:.0%})")
bands(c2[c2.t1 > FIX], "calls2 AFTER the fix (all)")
P("\n── by setup score (calls2, 7d)")
d = c2[c2.t1 > now - 7 * 86400]
for lo, hi in ((0, .8), (.8, .85), (.85, .88), (.88, .9), (.9, .92), (.92, .95), (.95, 1.01)): P(row(f"said {lo:.0%}-{hi:.0%}", d[(d.said >= lo) & (d.said < hi)]))
P("\n── by day (calls2): all | said ≥ gate")
d = c2.assign(day=pd.to_datetime(c2.t1, unit="s", utc=True).dt.tz_convert("America/New_York").dt.date)
for k, g in d.groupby("day"): P(f"  {k}: {len(g)} {g.won.mean():.0%} | {len(h := g[g.said >= G])} {h.won.mean() if len(h) else float('nan'):.0%}")
cl = num(K.read_gz(f"{K.DATA}/calls_log.csv.gz", ["t1", "c", "won", "ps", "px", "tl", "setup", "rev"]), ("t1", "won", "px", "tl", "setup", "rev"))
cl = cl.dropna(subset=["t1", "won", "px", "tl"])
P(f"\ncalls_log {len(cl)} calls")
for days in (3, 7, 30):
    d = cl[cl.t1 > now - days * 86400]
    bands(d[d.setup >= G], f"calls_log last {days}d · setup ≥ {G:.0%}")
    P(row("setup < gate", d[d.setup < G]))
    P(row("flip 🚨 shown", d[d.rev == 1])); P(row("no flip", d[d.rev == 0]))
