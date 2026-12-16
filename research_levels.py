"""Support / resistance break forecast for the Dell model (2026-12-16).

Levels (the dashboard's own code, trend.boxes): nearest support below price = highest of the 1-min swing low (10-bar),
the 5-min swing low (4-bar) and the top of any active demand box / bullish gap below price; resistance = mirror.
Forecast: chance price TOUCHES / BREAKS (a 1-min close beyond) the level before the close, from a random walk with the
last hour's 1-min volatility:  p_touch = 2·(1 − Φ(distance / (σ·√minutes left))).
1. Calibration on every 2nd minute of the last ~9 days (Binance futures 1-min candles, 6 minutes ahead): forecast vs
   what happened, and a fitted correction (logit scale) the dashboard uses.
2. The Dell's LAG calls (pred_log, DOWN · 4-8 min · 40-70¢ · model − ask ≥ 5¢, first per window) split by the level
   picture: support in the way between price and the target, forecast to break it, resistance overhead, etc."""
import io, json, math, os, sys, time, zipfile
from concurrent.futures import ThreadPoolExecutor
import numpy as np, pandas as pd, requests
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); import kalshi_whale as K, trend as T
P = lambda *a: print(*a, flush=True)
fee = lambda a: np.ceil(np.round(7 * np.clip(a, .01, .99) * (1 - np.clip(a, .01, .99)), 6)) / 100
Phi = lambda z: 0.5 * (1 + math.erf(z / math.sqrt(2)))
t0 = time.time()

q = K.read_gz(f"{K.DATA}/pred_log.csv.gz", list(K.PRED_COLS))
for k in ("t", "t1", "tl", "up", "p", "mid", "px", "won"): q[k] = pd.to_numeric(q[k], errors="coerce")
q = q.dropna(subset=["won", "up", "px", "p"]); q = q[~q.st.astype(str).str.startswith(("holding", "flipped", "lock"))]
q["fs"] = np.where(q.up == 1, q.p, 1 - q.p); q["disc"] = q.fs - q.px
X = q[(q.up == 0) & (q.tl >= 4) & (q.tl <= 8) & (q.px >= .40) & (q.px <= .70) & (q.disc >= 0.05)].sort_values("t").groupby("tk").head(1).copy()
X["day"] = pd.to_datetime(X.t, unit="s").dt.date
strikes = {}
for c in X.c.unique():
    try:
        k = K.load_k(c); strikes.update(dict(zip(k.ticker, pd.to_numeric(k.strike, errors="coerce"))))
    except Exception as e: P("strikes", c, e)
X["K"] = X.tk.map(strikes); X = X.dropna(subset=["K"])
P(f"{K.PROFILE}: {len(X)} LAG calls with a target · {X.day.nunique()} days")
SYM = {c: f"{c}USDT" for c in ("BTC", "ETH", "SOL", "XRP", "DOGE", "BNB", "HYPE", "ZEC", "NEAR")}


def one(c, day):
    u = f"https://data.binance.vision/data/futures/um/daily/klines/{SYM[c]}/1m/{SYM[c]}-1m-{day}.zip"
    for _ in range(3):
        try:
            r = requests.get(u, timeout=40)
            if r.status_code == 404: return None
            z = zipfile.ZipFile(io.BytesIO(r.content)); d = pd.read_csv(z.open(z.namelist()[0]), header=None)
            if not str(d.iloc[0, 0]).isdigit(): d = d.iloc[1:]
            d = d.iloc[:, :5].astype(float); d.columns = ["ts", "o", "h", "l", "c"]
            d["ts"] = np.where(d.ts > 1e14, d.ts / 1e6, np.where(d.ts > 1e11, d.ts / 1e3, d.ts)); d["coin"] = c; return d
        except Exception: time.sleep(2)
    return None


days = pd.date_range(pd.to_datetime(X.t.min() - 86400, unit="s").normalize(), pd.to_datetime(X.t.max(), unit="s").normalize(), freq="D").strftime("%Y-%m-%d")
jobs = [(c, d) for c in sorted(X.c.unique()) if c in SYM for d in days]
with ThreadPoolExecutor(12) as ex: raw = [x for x in ex.map(lambda a: one(*a), jobs) if x is not None]
C1 = pd.concat(raw, ignore_index=True).drop_duplicates(["coin", "ts"]).sort_values(["coin", "ts"])
P(f"candles {len(C1):,} · {time.time() - t0:.0f}s")


def levels(s1, s5, px):
    """Nearest support below / resistance above px from a 1-min and a 5-min snapshot (same rule as the dashboard)."""
    sup, res = [], []
    for s in (s1, s5):
        if not s: continue
        if s.get("swl") is not None: (sup if s["swl"] < px else res).append(s["swl"])
        if s.get("swh") is not None: (res if s["swh"] > px else sup).append(s["swh"])
        for kind, dr, lo, hi, tf, _ in s.get("boxes") or []:
            if hi < px: sup.append(hi)
            elif lo > px: res.append(lo)
    return (max(sup) if sup else None), (min(res) if res else None)


def ptouch(L, px, sT):
    if L is None or not sT: return None
    return min(1.0, 2 * (1 - Phi(abs(math.log(L / px)) / sT)))


CAL, CALLS = [], []
for c, d in C1.groupby("coin"):
    d = d.reset_index(drop=True)
    if len(d) < 600: continue
    ts = d.ts.to_numpy(); cl = d.c.to_numpy(); lo = d.l.to_numpy(); hi = d.h.to_numpy()
    lr = np.r_[0, np.diff(np.log(cl))]; sig = pd.Series(lr).rolling(60, min_periods=30).std().to_numpy()
    cal_t = ts[120:-8:2] + 60                                       # calibration: every 2nd minute, at that minute's close
    xc = X[X.c == c]; call_t = xc.t.to_numpy(float)
    snaps = np.unique(np.r_[cal_t, call_t])
    d5 = T.resample(d.rename(columns={"ts": "ts"}), 300)
    S1 = T.boxes(d, "1m", n_sw=10, snaps=list(snaps)); S5 = T.boxes(d5, "5m", n_sw=4, snaps=list(snaps))
    idx = {t: i for i, t in enumerate(ts)}
    for t in cal_t:
        i = idx.get(t - 60)
        if i is None or not np.isfinite(sig[i]) or i + 7 >= len(cl): continue
        px = cl[i]; S_, R_ = levels(S1.get(t), S5.get(t), px); sT = sig[i] * math.sqrt(6)
        fl, fh, fc = lo[i + 1:i + 7].min(), hi[i + 1:i + 7].max(), cl[i + 1:i + 7]
        if S_ is not None: CAL.append(("S", ptouch(S_, px, sT), float(fl <= S_), float((fc < S_).any()), abs(math.log(S_ / px)) / sT))
        if R_ is not None: CAL.append(("R", ptouch(R_, px, sT), float(fh >= R_), float((fc > R_).any()), abs(math.log(R_ / px)) / sT))
    for _, r in xc.iterrows():
        i = int(np.searchsorted(ts, r.t, side="right") - 2)          # last closed minute before the call
        if i < 60 or not np.isfinite(sig[i]): continue
        px = cl[i]; S_, R_ = levels(S1.get(r.t), S5.get(r.t), px); sT = sig[i] * math.sqrt(max(r.tl, 0.5))
        CALLS.append(dict(r, bpx=px, S=S_, R=R_, sT=sT, pS=ptouch(S_, px, sT), pR=ptouch(R_, px, sT),
                          zK=math.log(r.K / px) / sT if sT else np.nan))
P(f"snapshots done · {time.time() - t0:.0f}s")

# ---------------- 1. calibration ----------------
C = pd.DataFrame(CAL, columns=["side", "p", "touch", "brk", "dz"]).dropna()
P(f"\n== 1. forecast vs what happened · {len(C):,} level-minutes (6 minutes ahead)")
for nm, col in (("touch", "touch"), ("break (1-min close beyond)", "brk")):
    P(f"  {nm}:")
    for lo_, hi_ in ((0, .1), (.1, .25), (.25, .4), (.4, .6), (.6, .8), (.8, 1.01)):
        g = C[(C.p >= lo_) & (C.p < hi_)]
        if len(g): P(f"    forecast {lo_:.0%}-{min(hi_, 1):.0%}: n {len(g):6d} · forecast avg {g.p.mean():5.1%} · happened {g[col].mean():5.1%}")
lg = lambda p: np.log(np.clip(p, 1e-4, 1 - 1e-4) / (1 - np.clip(p, 1e-4, 1 - 1e-4)))
from sklearn.linear_model import LogisticRegression
cal = {}
for col in ("touch", "brk"):
    m = LogisticRegression(C=1e6).fit(lg(C.p.to_numpy())[:, None], C[col].to_numpy()); cal[col] = dict(a=round(float(m.intercept_[0]), 3), b=round(float(m.coef_[0, 0]), 3))
    pc = 1 / (1 + np.exp(-(cal[col]["a"] + cal[col]["b"] * lg(C.p.to_numpy()))))
    P(f"  correction for {col}: p' = σ({cal[col]['a']:+.3f} + {cal[col]['b']:.3f}·logit p) · Brier raw {np.mean((C.p - C[col]) ** 2):.4f} → corrected {np.mean((pc - C[col]) ** 2):.4f}")
P("CALJSON " + json.dumps(dict(profile=K.PROFILE, n=len(C), **cal)))

# ---------------- 2. LAG calls split by the level picture ----------------
D = pd.DataFrame(CALLS)
P(f"\n== 2. {len(D)} LAG DOWN calls with levels")
if len(D):
    D["day"] = pd.to_datetime(D.t, unit="s").dt.date; half = sorted(D.day.unique())[D.day.nunique() // 2]
    D["above"] = D.bpx > D.K                                          # price still above the target: DOWN needs a fall
    D["s_way"] = D.above & D.S.notna() & (D.S > D.K)                 # support between the target and price
    D["r_way"] = (~D.above) & D.R.notna() & (D.R < D.K)              # price below target, resistance between it and the target (protects DOWN)
    def pc_(p, a, b): return None if p is None or not np.isfinite(p) else 1 / (1 + math.exp(-(a + b * math.log(max(min(p, 1 - 1e-4), 1e-4) / (1 - max(min(p, 1 - 1e-4), 1e-4))))))
    D["pSb"] = [pc_(p, cal["brk"]["a"], cal["brk"]["b"]) if p is not None else None for p in D.pS]
    D["pRb"] = [pc_(p, cal["brk"]["a"], cal["brk"]["b"]) if p is not None else None for p in D.pR]
    def res(g):
        if not len(g): return "n   0"
        co = g.px + fee(g.px); return f"n {len(g):3d} right {g.won.mean():5.1%} paid {g.px.mean() * 100:3.0f}¢ {((g.won - co).sum() / co.sum()):+6.1%}/$"
    def line(nm, g): P(f"  {nm:58s} {res(g)} | older {res(g[g.day < half])} | newer {res(g[g.day >= half])}")
    line("all", D)
    line("price above target (needs a fall)", D[D.above]); line("price already below target", D[~D.above])
    line("above target · support in the way", D[D.s_way]); line("above target · clear path down (no support before target)", D[D.above & ~D.s_way])
    line("  support in the way · forecast to BREAK it ≥ 50%", D[D.s_way & (D.pSb >= .5)]); line("  support in the way · forecast to break < 50%", D[D.s_way & (D.pSb < .5)])
    line("  support in the way · forecast to break < 25%", D[D.s_way & (D.pSb < .25)])
    line("below target · resistance between price and target", D[D.r_way]); line("below target · no resistance before target", D[~D.above & ~D.r_way])
    line("resistance overhead forecast to BREAK ≥ 50%", D[D.pRb >= .5]); line("resistance overhead forecast to break < 25%", D[D.pRb < .25])
    line("support below forecast to BREAK ≥ 50%", D[D.pSb >= .5]); line("support below forecast to break < 25%", D[D.pSb < .25])
    line("no support level found below", D[D.S.isna()]); line("no resistance level found above", D[D.R.isna()])
P(f"LEVELS DONE · {time.time() - t0:.0f}s")
