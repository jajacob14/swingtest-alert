"""Live ⏱ LAG ⭐ calls since the switch (2026-12-14 14:03 UTC): record, price paid and P&L after fees, by day, coin and price."""
import math, os, sys
import numpy as np, pandas as pd
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import kalshi_whale as K
def num(d, cs):
    for x in cs: d[x] = pd.to_numeric(d[x], errors="coerce")
c = K.read_gz(f"{K.DATA}/calls_log.csv.gz", ["t1", "c", "up", "won", "ps", "px", "best", "tl", "setup", "setup_n", "rev"]); num(c, ["t1", "up", "won", "px", "tl"])
SW = pd.Timestamp("2026-12-14 14:03", tz="UTC").timestamp()
c = c[(c.t1 > SW) & c.won.notna() & c.px.notna()].copy()
fee = lambda a: math.ceil(round(7 * a * (1 - a), 6)) / 100
c["pnl"] = c.won - c.px - c.px.map(fee)
def line(d, lab):
    if not len(d): return
    print(f"  {lab:<14} {int(d.won.sum())}-{int(len(d) - d.won.sum())} ({d.won.mean() * 100:.0f}%) · paid {d.px.mean() * 100:.0f}¢ · P&L {d.pnl.sum() / d.px.sum() * 100:+.1f}% per $")
print(f"{K.PROFILE}: {len(c)} graded ⭐ calls since the LAG switch")
line(c, "all")
c["day"] = pd.to_datetime(c.t1 - 900, unit="s", utc=True).dt.tz_convert("America/New_York").dt.strftime("%m-%d")
for k, d in c.groupby("day"): line(d, k)
for k, d in c.groupby("c"): line(d, k)
c["band"] = pd.cut(c.px, [0, .45, .5, .55, .6, .7, 1.0])
for k, d in c.groupby("band", observed=True): line(d, str(k))
c["side"] = np.where(c.up == 1, "UP", "DOWN")
for k, d in c.groupby("side"): line(d, k)
print("LAGBOT DONE")
