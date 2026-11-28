"""⏰ time-pattern picks, live record (read-only): pat_log.csv.gz → W/L, price paid, P&L after fees, per pattern."""
import numpy as np, pandas as pd, kalshi_whale as K
P = lambda *a: print(*a, flush=True)
fee = lambda a: np.ceil(7 * np.clip(a, .01, .99) * (1 - np.clip(a, .01, .99)) - 1e-9) / 100
d = K.read_gz(f"{K.DATA}/pat_log.csv.gz", ["t1", "c", "tk", "side", "px", "h", "won"])
d = d.dropna(subset=["won", "px"]).drop_duplicates("tk")
P(f"{K.PROFILE}: {len(d)} graded ⏰ picks")
if len(d):
    d["pl"] = d.won - d.px - fee(d.px)
    for (c, h), g in d.groupby(["c", "h"]):
        P(f"  {c} {int(h):02d}:00 ET: {int(g.won.sum())}-{int(len(g) - g.won.sum())} ({g.won.mean():.0%}) · paid {g.px.mean() * 100:.0f}¢ · P&L {g.pl.sum() * 100:+.0f}¢ ({g.pl.sum() / (g.px + fee(g.px)).sum():+.1%} per $)")
    P(f"  all: {int(d.won.sum())}-{int(len(d) - d.won.sum())} · P&L {d.pl.sum() * 100:+.0f}¢ ({d.pl.sum() / (d.px + fee(d.px)).sum():+.1%} per $)")
