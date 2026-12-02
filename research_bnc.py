"""🎯 deep-bounce picks, live record (read-only): bounce_log.csv.gz → W/L, price paid, P&L held to the close, by coin and day."""
import numpy as np, pandas as pd, kalshi_whale as K
P = lambda *a: print(*a, flush=True)
tf = lambda a: 0.07 * np.clip(a, .01, .99) * (1 - np.clip(a, .01, .99))
d = K.read_gz(f"{K.DATA}/bounce_log.csv.gz", ["t", "c", "tk", "up", "px", "p", "t1", "won"]).dropna(subset=["won", "px"]).drop_duplicates("tk")
P(f"{K.PROFILE}: {len(d)} graded 🎯 bounce picks")
if len(d):
    d["pl"] = d.won - d.px - tf(d.px); d["day"] = pd.to_datetime(d.t1, unit="s").dt.date
    roi = lambda g: g.pl.sum() / (g.px + tf(g.px)).sum()
    P(f"  all: {int(d.won.sum())}-{int(len(d) - d.won.sum())} ({d.won.mean():.0%}) · paid {d.px.mean() * 100:.0f}¢ · P&L {roi(d):+.0%} per $")
    for k, g in d.groupby("day"): P(f"  {k}: {int(g.won.sum())}-{int(len(g) - g.won.sum())} · P&L {roi(g):+.0%}")
    for k, g in d.groupby("c"): P(f"  {k}: {int(g.won.sum())}-{int(len(g) - g.won.sum())} · P&L {roi(g):+.0%}")
