"""Why so few ⏱ LAG calls today? Funnel of today's logged leans (pred_log) through each part of the LAG rule, and the
LAG calls the bot actually made (calls_log) since the switch (2026-12-14 14:03 UTC)."""
import os, time
import numpy as np, pandas as pd, kalshi_whale as K
T0 = float(os.getenv("LAG_T0", 0)) or (K.read_gz(f"{K.DATA}/pred_log.csv.gz", list(K.PRED_COLS)).t.astype(float).max() - 24 * 3600)   # default: the last 24 h logged
q = K.read_gz(f"{K.DATA}/pred_log.csv.gz", list(K.PRED_COLS))
for k in ("t", "t1", "tl", "up", "p", "mid", "px", "won"): q[k] = pd.to_numeric(q[k], errors="coerce")
q = q[(q.t >= T0) & ~q.st.astype(str).str.startswith(("holding", "flipped", "lock"))].dropna(subset=["p", "px", "up"])
q["fs"] = np.where(q.up == 1, q.p, 1 - q.p); q["disc"] = q.fs - q.px
print(f"{K.PROFILE}: {len(q)} logged leans from {time.strftime('%m-%d %H:%M', time.gmtime(T0))} UTC · {q.tk.nunique()} windows")
s = q
for nm, f in (("model favours DOWN", lambda d: d.up == 0), ("4-8 min left", lambda d: (d.tl >= 4) & (d.tl <= 8)),
              ("ask 40-70¢", lambda d: (d.px >= 0.40) & (d.px <= 0.70)), ("≥10¢ under the model", lambda d: d.disc >= K.LAG_MIN)):
    s = s[f(s)]; print(f"  + {nm:<24} {len(s):5} rows · {s.tk.nunique():4} windows")
hit = s.sort_values("t").groupby("tk").head(1)
print("  windows that met the full rule, by coin:", hit.c.value_counts().to_dict())
print("  by UTC hour:", hit.t.map(lambda t: time.gmtime(t).tm_hour).value_counts().sort_index().to_dict())
print(f"  won: {hit.won.mean():.0%} of {len(hit)} · avg ask {hit.px.mean() * 100:.0f}¢")
near = q[(q.up == 0) & (q.tl >= 4) & (q.tl <= 8) & (q.px >= 0.40) & (q.px <= 0.70)].sort_values("disc", ascending=False)
print("  closest DOWN rows in the window/price range (discount = model − ask):")
for r in near.head(8).itertuples(): print(f"    {r.c:<5} {time.strftime('%H:%M', time.gmtime(r.t))} UTC · {r.tl:.1f} min left · model {r.fs:.0%} vs ask {r.px * 100:.0f}¢ → {r.disc * 100:+.0f}¢ · {r.st}")
print(f"  all DOWN discounts in range: median {near.disc.median() * 100:+.1f}¢ · ≥5¢ {int((near.disc >= .05).sum())} · ≥8¢ {int((near.disc >= .08).sum())}")
c = K.read_gz(f"{K.DATA}/calls_log.csv.gz")
if len(c):
    c["t1"] = pd.to_numeric(c.t1, errors="coerce"); c = c[c.t1 >= T0]
    print(f"  ⭐ calls logged since the switch: {len(c)}"); print(c.tail(10).to_string())
print("LAGNOW DONE")
