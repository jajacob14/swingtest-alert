"""More LAG calls? Grid of looser LAG settings on the logged leans (pred_log: the bot's model % vs the ask at each sheet),
first qualifying sheet per window, judged separately on the older and newer half of the days (2026-12-14)."""
import itertools, time
import numpy as np, pandas as pd, kalshi_whale as K
q = K.read_gz(f"{K.DATA}/pred_log.csv.gz", list(K.PRED_COLS))
for k in ("t", "t1", "tl", "up", "p", "mid", "px", "won"): q[k] = pd.to_numeric(q[k], errors="coerce")
q = q.dropna(subset=["p", "px", "up", "won", "tl"]); q = q[~q.st.astype(str).str.startswith(("holding", "flipped", "lock"))]
q["fs"] = np.where(q.up == 1, q.p, 1 - q.p); q["disc"] = q.fs - q.px; q["day"] = (q.t1 // 86400).astype(int)
dd = sorted(q.day.unique()); cut = dd[len(dd) // 2]; nd = {h: max(1, len([d for d in dd if (d < cut) == (h == "older")])) for h in ("older", "newer")}
print(f"{K.PROFILE}: {len(q):,} logged leans · {q.tk.nunique():,} windows · {len(dd)} days")
def ev(d):
    pnl = np.where(d.won == 1, 1 - d.px, -d.px) - K.feev(d.px); cost = d.px + K.feev(d.px)
    return len(d), (d.won.mean() if len(d) else np.nan), (pnl.sum() / cost.sum() if len(d) else np.nan)
R = []
for gap, (tlo, thi), (plo, phi), sides in itertools.product((0.05, 0.06, 0.08, 0.10), ((4, 8), (3, 8), (3, 10), (2, 10)),
                                                          ((0.40, 0.70), (0.35, 0.75), (0.30, 0.80)), ("DOWN", "both")):
    d = q[(q.disc >= gap) & (q.tl >= tlo) & (q.tl <= thi) & (q.px >= plo) & (q.px <= phi)]
    if sides == "DOWN": d = d[d.up == 0]
    d = d.sort_values("t").groupby("tk").head(1)
    o, n = d[d.day < cut], d[d.day >= cut]
    a, b, c_ = ev(d), ev(o), ev(n)
    R.append(dict(gap=gap, tl=f"{tlo}-{thi}", px=f"{plo * 100:.0f}-{phi * 100:.0f}¢", sides=sides, n=a[0], perday=a[0] / len(dd), right=a[1], per=a[2],
                  o_per=b[2], n_per=c_[2], o_n=b[0], n_n=c_[0]))
R = pd.DataFrame(R)
ok = R[(R.o_per > 0.05) & (R.n_per > 0.05) & (R.o_n >= 20) & (R.n_n >= 20)].sort_values("perday", ascending=False)
pd.set_option("display.width", 220)
print("\ncurrent rule:"); print(R[(R.gap == 0.10) & (R.tl == "4-8") & (R.px == "40-70¢") & (R.sides == "DOWN")].round(3).to_string(index=False))
print("\nsettings that made >+5%/$ in BOTH halves, most calls first:"); print(ok.head(25).round(3).to_string(index=False))
print("\nUP side alone at the current gap/window:")
for (plo, phi) in ((0.40, 0.70), (0.30, 0.80)):
    d = q[(q.up == 1) & (q.disc >= 0.10) & (q.tl >= 4) & (q.tl <= 8) & (q.px >= plo) & (q.px <= phi)].sort_values("t").groupby("tk").head(1)
    print(f"  {plo * 100:.0f}-{phi * 100:.0f}¢: older {ev(d[d.day < cut])} · newer {ev(d[d.day >= cut])}")
print("LAGGRID DONE")
