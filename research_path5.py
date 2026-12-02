"""🔮 Where will the price be in 5 minutes? (read-only). From every minute of every stored window (~3 months): given a
side's price now, minutes left and how wild the market is, the distribution of that side's price 5 minutes later, the
highest it reaches within those 5 minutes, and how often it wins at the close. Built on the older 70% of days, then
CHECKED on the newest 30%: do the 25-75% ranges really contain the outcome half the time, does "1 in 4 reaches X" happen
1 in 4 times, and is "ends UP x%" calibrated. Prints the table the live bots use."""
import json
import numpy as np, pandas as pd, kalshi_whale as K
P = lambda *a: print(*a, flush=True)
kd = pd.concat([K.kcols(K.load_k(m)) for m in K.COMMS], ignore_index=True)
kd["up"] = pd.to_numeric(kd.up, errors="coerce"); kd = kd.dropna(subset=["up"]).sort_values(["ticker", "ts"])
kd = kd[(kd.tl >= 0.5) & (kd.tl <= 14.6)].copy(); kd["mkt"] = kd.ticker.map(K.comm_of)
g = kd.groupby("ticker"); kd["churn3"] = g.dmid1.transform(lambda v: v.abs().rolling(3, min_periods=1).sum())
thr = kd.groupby("mkt").churn3.quantile(0.75).to_dict(); kd["wild"] = kd.churn3 >= kd.mkt.map(thr)
fut = [g.mid.shift(-k) for k in range(1, 6)]
kd["m5"] = g.mid.shift(-5); kd["hi5"] = pd.concat(fut, axis=1).max(axis=1); kd["lo5"] = pd.concat(fut, axis=1).min(axis=1)
D = kd[(kd.tl >= 5.5) & (kd.tl <= 14.6)].dropna(subset=["m5", "hi5"]).copy()   # need 5 future minutes inside the window
D["tb"] = np.where(D.tl >= 10, "10-15", "5-10"); D["pb"] = (D.mid * 10).clip(0, 9.999).astype(int)   # 10¢ bands of the UP price
D["key"] = D.tb + "|" + D.pb.astype(str) + "|" + np.where(D.wild, "wild", "calm")
D["day"] = pd.to_datetime(D.cl, unit="s").dt.date; days = sorted(D.day.unique()); cut = days[int(len(days) * 0.7)]
TR, TE = D[D.day < cut], D[D.day >= cut]
P(f"{K.PROFILE}: {len(D):,} window-minutes · {len(days)} days · build on {days[0]}→{cut} · check on {cut}→{days[-1]}")
def table(X):
    t = {}
    for k, x in X.groupby("key"):
        if len(x) < 150: continue
        t[k] = dict(n=int(len(x)), q=[round(float(v), 3) for v in np.quantile(x.m5 - x.mid, [.25, .5, .75])],   # MOVES from the current price
                    hi75=round(float(np.quantile(x.hi5 - x.mid, .75)), 3), lo25=round(float(np.quantile(x.lo5 - x.mid, .25)), 3), up=round(float(x.up.mean()), 3))
    return t
T = table(TR)
TE = TE[TE.key.isin(T)].copy()
cl_ = lambda v: v.clip(0, 1)
TE["q25"] = cl_(TE.mid + TE.key.map(lambda k: T[k]["q"][0])); TE["q75"] = cl_(TE.mid + TE.key.map(lambda k: T[k]["q"][2])); TE["med"] = cl_(TE.mid + TE.key.map(lambda k: T[k]["q"][1]))
TE["h75"] = cl_(TE.mid + TE.key.map(lambda k: T[k]["hi75"])); TE["l25"] = cl_(TE.mid + TE.key.map(lambda k: T[k]["lo25"])); TE["pu"] = TE.key.map(lambda k: T[k]["up"])
inside = ((TE.m5 >= TE.q25) & (TE.m5 <= TE.q75)).mean()
P(f"\n== check on unseen days ({len(TE):,} minutes) ==")
P(f"  price 5 min later inside the stated 25-75% range: {inside:.1%} (should be ~50%)")
P(f"  'about 1 in 4 times it reaches X' (UP side's high in the next 5 min ≥ X): {(TE.hi5 >= TE.h75).mean():.1%} (should be ~25%)")
P(f"  'about 1 in 4 times it dips to Y': {(TE.lo5 <= TE.l25).mean():.1%} (should be ~25%)")
P(f"  median-price error: table {np.abs(TE.m5 - TE.med).mean() * 100:.1f}¢ vs 'stays where it is' {np.abs(TE.m5 - TE.mid).mean() * 100:.1f}¢")
for b, x in TE.groupby(pd.cut(TE.pu, [0, .2, .4, .6, .8, 1.01])): P(f"  'ends UP {b}': said {x.pu.mean():.0%} → ended UP {x.up.mean():.0%} (n {len(x):,})" if len(x) else "")
P(f"  ends-UP accuracy: table Brier {((TE.pu - TE.up) ** 2).mean():.4f} vs Kalshi's price {((TE.mid - TE.up) ** 2).mean():.4f}")
P("PATH5 " + json.dumps(dict(t=table(D), wild=thr, made=str(days[-1])), separators=(",", ":")))
