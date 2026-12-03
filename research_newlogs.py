"""Read-only: the live record of the newest lines: 🔐 LOCK calls (lock_log), 🪙 1¢ watches (penny_log) and the 🔮 5-min
forecast (p5_log), plus what the 🧠 self-check currently has switched off or tightened."""
import time
import numpy as np, pandas as pd, kalshi_whale as K
P = lambda *a: print(*a, flush=True)
fee = lambda a: np.ceil(7 * np.clip(a, .01, .99) * (1 - np.clip(a, .01, .99)) - 1e-9) / 100
now = time.time()
def num(d):
    for c in d.columns:
        if c not in ("c", "tk", "key"): d[c] = pd.to_numeric(d[c], errors="coerce")
    return d
def wl(w): return f"{int(w.sum())}-{int(len(w) - w.sum())}"

L = num(K.read_gz(f"{K.DATA}/lock_log.csv.gz", list(K.LOCK_COLS))).dropna(subset=["won", "px"])
P(f"== 🔐 LOCK ({K.PROFILE}) · {len(L)} graded")
for nm, lo in (("24h", now - 86400), ("all", 0)):
    x = L[L.t >= lo]
    if len(x):
        co = x.px + fee(x.px); pl = (x.won - co).sum()
        P(f"  {nm}: {wl(x.won)} ({x.won.mean():.1%}) · paid {x.px.mean() * 100:.1f}¢ · P&L {pl * 100:+.0f}¢ per contract set (per $ {pl / co.sum():+.1%})")
Zl = num(K.read_gz(f"{K.DATA}/lock_log_zone.csv.gz", ["t", "tk", "zb", "n"])).drop_duplicates("tk")
if len(L) and len(Zl):
    J = L.merge(Zl[["tk", "zb"]], on="tk", how="inner")
    for v, nm in ((1, "📍 zone-guarded"), (0, "no zone")):
        x = J[J.zb == v]
        if len(x): P(f"  {nm}: {wl(x.won)} ({x.won.mean():.1%}) · paid {x.px.mean() * 100:.1f}¢ · P&L {(x.won - x.px - fee(x.px)).sum() * 100:+.0f}¢")
if len(L): P("  by coin: " + ", ".join(f"{c} {wl(g.won)} P&L {(g.won - g.px - fee(g.px)).sum() * 100:+.0f}¢" for c, g in L.groupby("c")))

N = num(K.read_gz(f"{K.DATA}/penny_log.csv.gz", list(K.PENNY_COLS))).dropna(subset=["best"])
P(f"\n== 🪙 1¢ watch ({K.PROFILE}) · {len(N)} graded")
if len(N):
    for t in (0.05, 0.10, 0.15, 0.20): P(f"  bounced to {t * 100:.0f}¢: {(N.best >= t - 1e-9).sum()} of {len(N)} ({(N.best >= t - 1e-9).mean():.1%})")
    P(f"  by time left: " + ", ".join(f"{k}: {len(g)} · 10¢ {(g.best >= .1 - 1e-9).mean():.0%}" for k, g in N.groupby(pd.cut(N.tl, [0, 1, 3, 6, 9, 15]), observed=True)))

if K.CRYPTO:
    W = num(K.read_gz(f"{K.DATA}/swing_log.csv.gz", list(K.SWING_COLS))).dropna(subset=["won", "px"])
    P(f"\n== 🚀 swing trial, silent ({K.PROFILE}) · {len(W)} graded")
    if len(W):
        co = W.px + fee(W.px); pl = W.won - co
        P(f"  {wl(W.won)} ({W.won.mean():.1%}) · paid {W.px.mean() * 100:.0f}¢ · model said {W.p.mean():.0%} · held {pl.sum() / co.sum():+.1%} per $ · "
          f"swung +20¢ {(W.best >= W.px + 0.2 - 1e-9).mean():.0%}")
        W["day"] = pd.to_datetime(W.t1, unit="s").dt.date
        P("  by day: " + ", ".join(f"{d} {wl(x.won)} {(x.won - x.px - fee(x.px)).sum() / (x.px + fee(x.px)).sum():+.0%}" for d, x in W.groupby("day")))

F = num(K.read_gz(f"{K.DATA}/p5_log.csv.gz", list(K.P5_COLS))).dropna(subset=["m5", "q25", "q75"])
P(f"\n== 🔮 5-min forecast ({K.PROFILE}) · {len(F)} graded")
if len(F):
    F["inside"] = (F.m5 >= F.q25 - 1e-9) & (F.m5 <= F.q75 + 1e-9)
    F["reach"] = F.h5 >= F.hi - 1e-9; F["dip"] = F.l5 <= F.lo + 1e-9
    F["err"] = (F.m5 - F.q50).abs(); F["naive"] = (F.m5 - F.m).abs()
    P(f"  ended inside the middle band: {F.inside.mean():.1%} (aim 50%) · reached the high: {F.reach.mean():.1%} · dipped to the low: {F.dip.mean():.1%}")
    P(f"  typical miss {F.err.median() * 100:.1f}¢ vs 'no change' {F.naive.median() * 100:.1f}¢")
    P("  by market: " + ", ".join(f"{c} {g.inside.mean():.0%} (n {len(g)})" for c, g in F.groupby("c")))
    G = F.tail(600); half = ((G.q75 - G.q25) / 2).clip(lower=0.01); s = float(np.clip(((G.m5 - G.q50).abs() / half).median(), 0.6, 1.8))
    a, b = G.q50 - s * (G.q50 - G.q25), G.q50 + s * (G.q75 - G.q50); hi, lo = G.m + s * (G.hi - G.m), G.m + s * (G.lo - G.m)
    P(f"  as shown (live width ×{s:.2f}, last {len(G)}): inside {((G.m5 >= a) & (G.m5 <= b)).mean():.1%} · reached high {(G.h5 >= hi).mean():.1%} · dipped low {(G.l5 <= lo).mean():.1%} (aim 50/25/25)")
    P(f"  drift: median actual − forecast middle {(F.m5 - F.q50).median() * 100:+.1f}¢ · actual − start {(F.m5 - F.m).median() * 100:+.1f}¢ · ended above middle {(F.m5 > F.q50).mean():.0%}")
    F["grp"] = F.key.str.split("|").str[0] + "|" + F.key.str.split("|").str[2]
    for k, g in F.groupby("grp"): P(f"    {k}: n {len(g)} · inside {g.inside.mean():.0%} · high {g.reach.mean():.0%} · low {g.dip.mean():.0%} · miss/half-range {((g.m5 - g.q50).abs() / ((g.q75 - g.q25) / 2).clip(lower=.01)).median():.2f}")

K.live_learn(force=True)
P(f"\n== 🧠 self-check now")
for k, v in K._LL.get("calls", {}).items(): P(f"  ⭐ {k}: {v}")
for k, v in K._LL.get("scalp", {}).items(): P(f"  💸 {k}: {v}")
P("  ⏰ muted: " + (", ".join(k for k, v in K._LL.get("pat", {}).items() if v.get("off")) or "none"))
P(f"  🔐 {K._LL.get('lock')} · 🪙 {K._LL.get('penny')}")
for l in K.learn_txt(): P("  " + l)

# 🔮 proposed correction, walk-forward on the live log: three multipliers fitted on the previous 600 graded forecasts
# (middle range → 50% inside, spike level → 25% reached, dip level → 25% reached), applied to the next 50.
def fit3(G):
    S = np.arange(0.5, 3.01, 0.05)
    ins = [(((G.m5 >= G.q50 - s * (G.q50 - G.q25)) & (G.m5 <= G.q50 + s * (G.q75 - G.q50))).mean()) for s in S]
    rch = [((G.h5 >= G.m + s * (G.hi - G.m)).mean()) for s in S]; dp = [((G.l5 <= G.m + s * (G.lo - G.m)).mean()) for s in S]
    pick = lambda v, aim: float(S[int(np.argmin(np.abs(np.array(v) - aim)))])
    return pick(ins, .5), pick(rch, .25), pick(dp, .25)
if len(F) >= 700:
    out = []
    for i in range(600, len(F), 50):
        si, sh, sl = fit3(F.iloc[i - 600:i]); T = F.iloc[i:i + 50]
        out.append(pd.DataFrame(dict(i=((T.m5 >= T.q50 - si * (T.q50 - T.q25)) & (T.m5 <= T.q50 + si * (T.q75 - T.q50))),
                                     h=T.h5 >= T.m + sh * (T.hi - T.m), l=T.l5 <= T.m + sl * (T.lo - T.m))))
    O = pd.concat(out); si, sh, sl = fit3(F.tail(600))
    P(f"\n  PROPOSED (walk-forward on {len(O)} later forecasts): inside {O.i.mean():.1%} · reached high {O.h.mean():.1%} · dipped low {O.l.mean():.1%} (aim 50/25/25)")
    P(f"  multipliers now: middle ×{si:.2f} · spike ×{sh:.2f} · dip ×{sl:.2f}")
