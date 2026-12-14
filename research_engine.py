"""Backtest of the new terminal engine (engine.py) on the logged Kalshi minutes + Coinbase spot (2026-12-14).

Every logged minute of every 15-min crypto window: σ distance to the target, Kalshi bid/ask, spot moves in σ, 1h/4h trend
(EMA20/50 on closed hourly / 4-hour bars, so no look-ahead). The engine's first call per window is graded at the close:
right %, average ask, profit per $ after Kalshi's taker fee, and flips (the other side later ≥ 1.5σ and ≥ 80¢).

Settings are picked on the OLDER half of the days and reported on the NEWER half (never seen while picking). The chosen
settings are printed as ENGINEJSON for engine.json. A loop check replays engine.step() minute by minute on sample windows
and confirms it makes the same calls as this vectorised version (so the dashboard runs exactly what was tested)."""
import itertools, json, math, os, sys, time
import numpy as np, pandas as pd
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import kalshi_whale as K
import engine as EN
from math import erf
ncdf = lambda x: 0.5 * (1 + np.vectorize(erf)(np.asarray(x) / math.sqrt(2)))


def ema(s, n): return s.ewm(span=n, adjust=False).mean()


def trend_of(px, rule):
    """+1 bullish (close > EMA20 > EMA50), −1 bearish, 0 mixed, on closed bars; indexed by the bar's END time."""
    b = px.resample(rule, origin="epoch", label="right", closed="left").last().dropna()
    e20, e50 = ema(b, 20), ema(b, 50)
    t = np.where((b > e20) & (e20 > e50), 1, np.where((b < e20) & (e20 < e50), -1, 0))
    return pd.Series(t, index=(b.index.astype("int64") // 10**9).astype(np.int64))


def build():
    out = []
    for m in K.COMMS:
        t = time.time(); kd = K.kcols(K.load_k(m))
        if not len(kd): continue
        kd = kd.dropna(subset=["spx", "ssv", "strike", "up"]).copy()
        kd = kd[(kd.tl > 0.4) & (kd.tl <= 15.2)]
        c = K.comm_of(kd.ticker.iloc[0]); sp = K.ensure_spot(c, kd.ts.min() - 10 * 86400, kd.ts.max()).dropna().sort_values("ts")
        sp = sp.drop_duplicates("ts"); px = pd.Series(sp.px.values, index=pd.to_datetime(sp.ts.astype("int64"), unit="s"))
        px = px.resample("60s").last().ffill(limit=5)
        lr = np.log(px).diff(); sv = lr.rolling(30, min_periods=10).std().clip(lower=1e-5)
        S = pd.DataFrame(dict(ts=(px.index.astype("int64") // 10**9).astype(np.int64),
                              r15=(np.log(px).diff(15) / (sv * math.sqrt(15))).clip(-8, 8).values,
                              r60=(np.log(px).diff(60) / (sv * math.sqrt(60))).clip(-8, 8).values,
                              vr=(sv / sv.rolling(1440, min_periods=200).median()).values))
        for nm, rule in (("tr1", "60min"), ("tr4", "240min")):
            T = trend_of(px.dropna(), rule); S = pd.merge_asof(S, pd.DataFrame({"ts": T.index.values, nm: T.values}), on="ts", direction="backward")
        kd["ts"] = kd.ts.astype(np.int64); kd = pd.merge_asof(kd.sort_values("ts"), S, on="ts", direction="backward", tolerance=120)
        kd["c"] = c; out.append(kd)
        print(f"  {m} {c}: {len(kd)} minutes, {kd.ticker.nunique()} windows ({time.time() - t:.0f}s)", flush=True)
    F = pd.concat(out, ignore_index=True).sort_values(["ticker", "ts"]).reset_index(drop=True)
    for col in ("spx", "strike", "ssv", "tl", "mid", "bid", "ask", "up", "sr5", "r15", "r60", "vr", "tr1", "tr4", "cl"):
        F[col] = pd.to_numeric(F[col], errors="coerce").astype(float)
    F = F.dropna(subset=["spx", "strike", "ssv", "mid", "bid", "ask", "up"]); F = F[(F.strike > 0) & (F.spx > 0)].reset_index(drop=True)
    F["z"] = np.log(F.spx / F.strike) / (F.ssv.clip(lower=1e-5) * np.sqrt((F.tl - 0.5).clip(lower=0.25)))
    F["z"] = F.z.clip(-8, 8); F["r5"] = F.sr5
    F["wid"] = F.ticker.astype("category").cat.codes
    F["fairU"] = ncdf(F.z); F["fairD"] = 1 - F.fairU
    for col in ("tr1", "tr4"): F[col] = F[col].fillna(0)
    # retest bookkeeping (same as engine.step: lead side from |z| ≥ 1, touch = back within 0.3σ, fresh for 3 min)
    P = EN.DEFAULT
    lead = pd.Series(np.where(F.z.abs() >= 1, np.sign(F.z), np.nan)); lead = lead.groupby(F.wid).ffill()
    touch = (F.z.abs() <= P["retest_touch"]) & lead.notna()
    F["touch_tl"] = pd.Series(np.where(touch, F.tl, np.nan)).groupby(F.wid).ffill()
    F["lead_b"] = pd.Series(np.where(touch, lead, np.nan)).groupby(F.wid).ffill()
    F["day"] = F.cl // 86400
    return F


def vec(F, p):
    """The engine's first call per window, vectorised. Returns one row per call."""
    lo, hi = p["win"]; B = p["branches"]; z = F.z.values; mid = F.mid.values; tl = F.tl.values
    sides = {}
    for nm, s in (("UP", 1), ("DOWN", -1)):
        zs = z * s; ks = mid if s > 0 else 1 - mid; ask = F.ask.values if s > 0 else 1 - F.bid.values
        fair = F.fairU.values if s > 0 else F.fairD.values
        br = np.full(len(F), "", dtype=object)
        def put(mask, name):
            m = mask & (br == ""); br[m] = name
        if "TREND" in B: put((F.tr4.values == s) & (F.tr1.values == s) & (zs >= p["trend_z"]) & (ks >= p["trend_k"]), "TREND")
        if "SCORER" in B: put(p["score_w"] * fair + (1 - p["score_w"]) * ks >= p["score_t"], "SCORER")
        if "LAG" in B and nm in p["lag_sides"]: put((fair - ask >= p["lag"]) & (ks >= 0.5), "LAG")
        if "RETEST" in B:
            rec = (F.touch_tl.values - tl <= 3) & (F.lead_b.values == s)
            put(rec & (zs >= p["retest_z"]) & (ks >= p["retest_k"]), "RETEST")
        if "FALLBACK" in B: put((tl <= p["fb_tl"]) & (zs >= p["fb_z"]) & (ks >= p["fb_k"]), "FALLBACK")
        spr = F.ask.values - F.bid.values
        bad = (spr > p["max_spread"]) | (ask < p["floor"]) | (ask > p["cap"])
        r60 = F.r60.values; tr1 = F.tr1.values
        bad |= (tr1 == -s) & (np.nan_to_num(r60) * s <= -p["regime_r60"])
        sg = [z, mid - 0.5, F.r5.values, F.r15.values, tr1, F.tr4.values]
        nz = sum(((np.nan_to_num(v) != 0)).astype(int) for v in sg)
        agree = sum(((np.nan_to_num(v) != 0) & ((np.nan_to_num(v) > 0) == (s > 0))).astype(int) for v in sg)
        need = np.minimum(p["majority"], np.maximum(nz - 1, 1))
        bad |= agree < need
        sides[nm] = dict(br=br, ks=ks, ask=ask, fair=fair, bad=bad)
    U, D = sides["UP"], sides["DOWN"]
    fu, fd = U["br"] != "", D["br"] != ""
    pickU = fu & (~fd | (U["ks"] >= D["ks"]))
    pickD = fd & ~pickU
    inwin = (tl >= lo) & (tl <= hi)
    elig = inwin & ((pickU & ~U["bad"]) | (pickD & ~D["bad"]))
    idx = np.flatnonzero(elig)
    if not len(idx): return pd.DataFrame()
    C = F.iloc[idx][["wid", "ticker", "c", "ts", "tl", "up", "day", "z", "mid"]].copy()
    C["side"] = np.where(pickU[idx], "UP", "DOWN")
    C["branch"] = np.where(pickU[idx], U["br"][idx], D["br"][idx])
    C["ask"] = np.where(pickU[idx], U["ask"][idx], D["ask"][idx])
    C = C.drop_duplicates("wid", keep="first")
    C["won"] = ((C.up == 1) == (C.side == "UP")).astype(float)
    C["cost"] = C.ask + K.feev(C.ask); C["pnl"] = C.won - C.cost
    # flips: the other side later ≥ flip_z σ and ≥ flip_k on Kalshi
    fu_ = (F.z >= p["flip_z"]) & (F.mid >= p["flip_k"]); fdn = (-F.z >= p["flip_z"]) & (1 - F.mid >= p["flip_k"])
    lastU = F.ts.where(fu_).groupby(F.wid).max(); lastD = F.ts.where(fdn).groupby(F.wid).max()
    other = np.where(C.side == "UP", lastD.reindex(C.wid).values, lastU.reindex(C.wid).values)
    C["flip"] = (np.nan_to_num(other, nan=-1) > C.ts.values).astype(float)
    return C


def score(C, days):
    if not len(C): return dict(n=0, right=0, ask=0, per=0, flip=0, perday=0)
    return dict(n=len(C), right=C.won.mean(), ask=C.ask.mean(), per=C.pnl.sum() / C.cost.sum(), flip=C.flip.mean(), perday=len(C) / max(days, 1))


def fmt(s): return (f"{s['n']:>6} calls ({s['perday']:5.1f}/day) · right {s['right'] * 100:5.1f}% · avg ask {s['ask'] * 100:4.1f}¢ · "
                    f"{s['per'] * 100:+5.1f}% per $ · flipped {s['flip'] * 100:4.1f}%")


def loop_check(F, p, n=250):
    """Replay engine.step minute by minute on sample windows; count disagreements with vec()."""
    W = F.wid.unique(); rng = np.random.default_rng(1); W = rng.choice(W, min(n, len(W)), replace=False)
    V = vec(F[F.wid.isin(W)], p).set_index("wid"); bad = 0
    for w in W:
        g = F[F.wid == w]; st = {}; call = None
        for r in g.itertuples():
            x = dict(tl=r.tl, z=r.z, kmid=r.mid, yb=r.bid, ya=r.ask, r5=r.r5, r15=None if pd.isna(r.r15) else r.r15,
                     r60=None if pd.isna(r.r60) else r.r60, tr1=int(r.tr1), tr4=int(r.tr4))
            o = EN.step(x, p, st)
            if o.get("new"): call = (o["side"], o["branch"], r.ts); break
        v = V.loc[w] if w in V.index else None
        same = (call is None and v is None) or (call is not None and v is not None and call[0] == v.side and call[2] == v.ts)
        bad += not same
    return bad, len(W)


def main():
    t0 = time.time(); F = build()
    days = sorted(F.day.unique()); cut = days[len(days) // 2]
    A, Bn = F[F.day < cut], F[F.day >= cut]; dA, dB = len([d for d in days if d < cut]), len([d for d in days if d >= cut])
    print(f"\n{len(F)} minutes · {F.wid.nunique()} windows · {len(days)} days (older {dA} / newer {dB}) · coins {sorted(F.c.unique())}\n", flush=True)

    base = dict(EN.DEFAULT)
    def P(**kw): q = dict(base); q.update(kw); return q
    print("Reference rules on the NEWER half:")
    refs = {"Kalshi ≥80¢, any time (no engine)": P(win=(0.5, 15), branches=("SCORER",), score_w=0.0, score_t=0.80, majority=1, regime_r60=99, cap=0.95, floor=0.5),
            "Kalshi ≥80¢, ≤7 min left (no engine)": P(win=(0.5, 7), branches=("SCORER",), score_w=0.0, score_t=0.80, majority=1, regime_r60=99, cap=0.95, floor=0.5),
            "engine defaults, video window (min 1-7 = 8-14 left)": P(win=(8, 14)),
            "engine defaults, 3-7 min left": P()}
    for k, q in refs.items(): print(f"  {k:<52} {fmt(score(vec(Bn, q), dB))}", flush=True)

    grid = dict(win=[(8, 14), (3, 7), (3, 10), (5, 10), (1, 7), (1, 5)], score_t=[0.80, 0.85, 0.90], score_w=[0.0, 0.5, 1.0],
                cap=[0.88, 0.92, 0.95], majority=[3, 5], branches=[("TREND", "SCORER", "LAG", "RETEST", "FALLBACK"),
                ("TREND", "SCORER", "LAG", "FALLBACK"), ("TREND", "SCORER", "FALLBACK"), ("SCORER",)])
    keys = list(grid); res = []
    for vals in itertools.product(*grid.values()):
        q = P(**dict(zip(keys, vals))); sA = score(vec(A, q), dA)
        if sA["perday"] < 40: continue
        res.append((sA["per"], vals, sA))
    res.sort(key=lambda r: -r[0])
    print(f"\nTop settings on the OLDER half (of {len(res)} with ≥40 calls/day), then their NEWER-half result:")
    for per, vals, sA in res[:8]:
        q = P(**dict(zip(keys, vals))); sB = score(vec(Bn, q), dB)
        print(f"  {dict(zip(keys, vals))}\n     older {fmt(sA)}\n     newer {fmt(sB)}", flush=True)
    # per call window, best older-half setting (answers: video's early window vs calls a few minutes later)
    print("\nBest setting per call window (picked on older half, shown on newer half):")
    best = {}
    for per, vals, sA in res:
        w = vals[0]
        if w not in best: best[w] = vals
    for w, vals in best.items():
        q = P(**dict(zip(keys, vals))); print(f"  {w[1]:g}-{w[0]:g} min left: {fmt(score(vec(Bn, q), dB))}", flush=True)

    # user (2026-12-14): "it needs to be a definitive call" -> pick among settings that flipped ≤3% on the older half,
    # the most right (then profit), so a call rarely goes bad after it is made
    firm = sorted([r for r in res if r[2]["flip"] <= 0.03], key=lambda r: (-round(r[2]["right"], 3), -r[0]))
    print(f"\nDefinitive-call settings (flipped ≤3% on the older half: {len(firm)}), best 5 on the NEWER half:")
    for per, vals, sA in firm[:5]:
        q = P(**dict(zip(keys, vals))); print(f"  {dict(zip(keys, vals))}\n     older {fmt(sA)}\n     newer {fmt(score(vec(Bn, q), dB))}", flush=True)
    choice = P(**dict(zip(keys, (firm or res)[0][1]))) if res else base
    CB = vec(Bn, choice)
    print("\nChosen setting on the NEWER half, by branch / coin / minutes left:")
    for col in ("branch", "c"):
        for k, g in CB.groupby(col): print(f"  {k:<10} {fmt(score(g, dB))}")
    CB["tlb"] = pd.cut(CB.tl, [0, 3, 5, 7, 10, 15])
    for k, g in CB.groupby("tlb", observed=True): print(f"  {str(k):<10} {fmt(score(g, dB))}")
    halves = [score(vec(F[F.day.isin(days[i::2])], choice), len(days[i::2])) for i in (0, 1)]
    print(f"  alternate days: {fmt(halves[0])}\n                  {fmt(halves[1])}")
    bad, n = loop_check(F, choice)
    print(f"\nengine.step loop check: {n - bad} of {n} sample windows give the same call as this backtest")
    sB = score(CB, dB)
    print("ENGINEJSON " + json.dumps(dict(params={k: (list(v) if isinstance(v, tuple) else v) for k, v in choice.items()},
                                          tested=dict(days=dB, calls=sB["n"], right=round(sB["right"], 4), per=round(sB["per"], 4),
                                                      flip=round(sB["flip"], 4), perday=round(sB["perday"], 1), ask=round(sB["ask"], 4)),
                                          at=time.strftime("%Y-%m-%d"))))
    print(f"done in {time.time() - t0:.0f}s")


if __name__ == "__main__":
    main()
