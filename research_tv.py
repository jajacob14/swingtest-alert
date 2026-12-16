"""TradingView technical ratings vs the Dell model's LAG calls (2026-12-16).

TradingView's "Technical Analysis" rating (Recommend.All = average of the moving-average rating and the oscillator
rating) has no public history, so this rebuilds it from candles with TradingView's published rules:
  MA rating  (15): EMA/SMA 10 20 30 50 100 200, Ichimoku base line, VWMA 20, HMA 9: price above = +1, below = −1
  Oscillators(11): RSI 14, Stoch 14/3/3, CCI 20, ADX 14 (DI cross), Awesome, Momentum 10, MACD 12/26/9, Stoch RSI,
                   Williams %R, Bull Bear Power, Ultimate: TradingView's buy/sell/neutral conditions
  rating at time t uses the bars closed before t plus the forming bar up to t (what TradingView shows live).
1. Check the rebuild against TradingView's live scanner (Coinbase candles = the same feed as COINBASE:xxxUSD).
2. Split the Dell's LAG calls (pred_log: DOWN · 4-8 min left · 40-70¢ · model − ask ≥ 5¢, first per window) by the
   rating on 1m/5m/15m/1h/4h (Binance futures 1-min klines). Both halves of the days must agree before it may gate calls."""
import io, json, math, os, sys, time, zipfile
from concurrent.futures import ThreadPoolExecutor
import numpy as np, pandas as pd, requests
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); import kalshi_whale as K
P = lambda *a: print(*a, flush=True)
fee = lambda a: np.ceil(np.round(7 * np.clip(a, .01, .99) * (1 - np.clip(a, .01, .99)), 6)) / 100
TFS = (1, 5, 15, 60, 240)


def ema(x, n):
    a = 2 / (n + 1); out = np.empty(len(x)); out[0] = x[0]
    for i in range(1, len(x)): out[i] = a * x[i] + (1 - a) * out[i - 1]
    return out


def rma(x, n):
    out = np.empty(len(x)); out[0] = x[0]
    for i in range(1, len(x)): out[i] = (out[i - 1] * (n - 1) + x[i]) / n
    return out


def sma(x, n): s = pd.Series(x).rolling(n, min_periods=1).mean().to_numpy(); return s


def wma(x, n):
    w = np.arange(1, n + 1); return pd.Series(x).rolling(n, min_periods=n).apply(lambda v: (v * w).sum() / w.sum(), raw=True).to_numpy()


def rating(o, h, l, c, v):
    """Arrays of bars (last = forming bar) -> (all, ma, osc) for the last bar, TradingView-style."""
    n = len(c)
    if n < 60: return None
    px = c[-1]; s = []
    for k in (10, 20, 30, 50, 100, 200):
        for m in (ema(c, k)[-1], sma(c, k)[-1]): s.append(1 if m < px else -1 if m > px else 0)
    base = (pd.Series(h).rolling(26, min_periods=1).max().iloc[-1] + pd.Series(l).rolling(26, min_periods=1).min().iloc[-1]) / 2
    s.append(1 if base < px else -1 if base > px else 0)
    vw = (pd.Series(c * v).rolling(20, min_periods=1).sum() / pd.Series(v).rolling(20, min_periods=1).sum().replace(0, np.nan)).iloc[-1]
    s.append(0 if not np.isfinite(vw) else 1 if vw < px else -1)
    hm = wma(2 * wma(c, 4) - wma(c, 9), 3)[-1]
    s.append(0 if not np.isfinite(hm) else 1 if hm < px else -1)
    ma = float(np.mean(s))
    O = []
    d = np.diff(c, prepend=c[0]); up, dn = rma(np.maximum(d, 0), 14), rma(np.maximum(-d, 0), 14)
    rsi = 100 - 100 / (1 + up / np.where(dn == 0, 1e-12, dn))
    O.append(1 if rsi[-1] < 30 and rsi[-1] > rsi[-2] else -1 if rsi[-1] > 70 and rsi[-1] < rsi[-2] else 0)
    hh, ll = pd.Series(h).rolling(14, min_periods=1).max().to_numpy(), pd.Series(l).rolling(14, min_periods=1).min().to_numpy()
    k = sma(100 * (c - ll) / np.where(hh - ll == 0, 1e-12, hh - ll), 3); dd = sma(k, 3)
    O.append(1 if k[-1] < 20 and dd[-1] < 20 and k[-1] > dd[-1] else -1 if k[-1] > 80 and dd[-1] > 80 and k[-1] < dd[-1] else 0)
    tp = (h + l + c) / 3; mtp = sma(tp, 20); md = pd.Series(tp).rolling(20, min_periods=1).apply(lambda x: np.mean(np.abs(x - x.mean())), raw=True).to_numpy()
    cci = (tp - mtp) / (0.015 * np.where(md == 0, 1e-12, md))
    O.append(1 if cci[-1] < -100 and cci[-1] > cci[-2] else -1 if cci[-1] > 100 and cci[-1] < cci[-2] else 0)
    upm, dnm = np.diff(h, prepend=h[0]), -np.diff(l, prepend=l[0])
    pdm, ndm = np.where((upm > dnm) & (upm > 0), upm, 0), np.where((dnm > upm) & (dnm > 0), dnm, 0)
    tr = np.maximum.reduce([h - l, np.abs(h - np.r_[c[0], c[:-1]]), np.abs(l - np.r_[c[0], c[:-1]])]); atr = rma(tr, 14)
    pdi, ndi = 100 * rma(pdm, 14) / np.where(atr == 0, 1e-12, atr), 100 * rma(ndm, 14) / np.where(atr == 0, 1e-12, atr)
    adx = rma(100 * np.abs(pdi - ndi) / np.where(pdi + ndi == 0, 1e-12, pdi + ndi), 14)
    O.append(1 if adx[-1] > 20 and pdi[-2] < ndi[-2] and pdi[-1] > ndi[-1] else -1 if adx[-1] > 20 and pdi[-2] > ndi[-2] and pdi[-1] < ndi[-1] else 0)
    hl2 = (h + l) / 2; ao = sma(hl2, 5) - sma(hl2, 34)
    O.append(1 if (ao[-1] > 0 and ao[-2] < 0) or (ao[-1] > 0 and ao[-2] > 0 and ao[-1] > ao[-2] and ao[-3] > ao[-2]) else
             -1 if (ao[-1] < 0 and ao[-2] > 0) or (ao[-1] < 0 and ao[-2] < 0 and ao[-1] < ao[-2] and ao[-3] < ao[-2]) else 0)
    mom = c - np.r_[np.full(10, c[0]), c[:-10]]
    O.append(1 if mom[-1] > mom[-2] else -1 if mom[-1] < mom[-2] else 0)
    macd = ema(c, 12) - ema(c, 26); sg = ema(macd, 9)
    O.append(1 if macd[-1] > sg[-1] else -1 if macd[-1] < sg[-1] else 0)
    rh, rl = pd.Series(rsi).rolling(14, min_periods=1).max().to_numpy(), pd.Series(rsi).rolling(14, min_periods=1).min().to_numpy()
    sk = sma(100 * (rsi - rl) / np.where(rh - rl == 0, 1e-12, rh - rl), 3); sd = sma(sk, 3)
    O.append(1 if sk[-1] < 20 and sd[-1] < 20 and sk[-1] > sd[-1] else -1 if sk[-1] > 80 and sd[-1] > 80 and sk[-1] < sd[-1] else 0)
    wr = -100 * (hh - c) / np.where(hh - ll == 0, 1e-12, hh - ll)
    O.append(1 if wr[-1] < -80 and wr[-1] > wr[-2] else -1 if wr[-1] > -20 and wr[-1] < wr[-2] else 0)
    e13 = ema(c, 13); bbp = (h - e13) + (l - e13)
    O.append(1 if bbp[-1] > 0 and bbp[-1] > bbp[-2] else -1 if bbp[-1] < 0 and bbp[-1] < bbp[-2] else 0)
    pc = np.r_[c[0], c[:-1]]; bp = c - np.minimum(l, pc); trr = np.maximum(h, pc) - np.minimum(l, pc)
    av = lambda n: pd.Series(bp).rolling(n, min_periods=1).sum().to_numpy() / np.where(pd.Series(trr).rolling(n, min_periods=1).sum().to_numpy() == 0, 1e-12, pd.Series(trr).rolling(n, min_periods=1).sum().to_numpy())
    uo = 100 * (4 * av(7) + 2 * av(14) + av(28)) / 7
    O.append(1 if uo[-1] > 70 else -1 if uo[-1] < 30 else 0)
    osc = float(np.mean(O)); return (ma + osc) / 2, ma, osc


def bars_at(d1, t, mins, nbars=320):
    """1-min candles (t = open time, s) -> tf bars closed before t plus the forming bar up to t."""
    sub = d1[(d1.t < t) & (d1.t >= t - mins * 60 * nbars)]
    if not len(sub): return None
    g = (sub.t // (mins * 60)).astype(int)
    b = sub.groupby(g).agg(o=("o", "first"), h=("h", "max"), l=("l", "min"), c=("c", "last"), v=("v", "sum"))
    return b.o.to_numpy(), b.h.to_numpy(), b.l.to_numpy(), b.c.to_numpy(), b.v.to_numpy()


# ---------------- 1. rebuild vs TradingView live (Coinbase) ----------------
CB = {"BTC": "BTC-USD", "ETH": "ETH-USD", "SOL": "SOL-USD", "XRP": "XRP-USD", "DOGE": "DOGE-USD", "ZEC": "ZEC-USD", "NEAR": "NEAR-USD"}
H = {"User-Agent": "Mozilla/5.0", "Content-Type": "application/json"}
P("== 1. rebuild vs TradingView live (Coinbase feed)")
try:
    cols = [f"Recommend.All|{tf}" for tf in (1, 5, 15, 60)] + [f"Recommend.MA|{tf}" for tf in (1, 5, 15, 60)] + [f"Recommend.Other|{tf}" for tf in (1, 5, 15, 60)]
    j = requests.post("https://scanner.tradingview.com/global/scan", headers=H, timeout=20,
                      data=json.dumps({"symbols": {"tickers": [f"COINBASE:{c}USD" for c in CB], "query": {"types": []}}, "columns": cols})).json()
    tv = {x["s"].split(":")[1][:-3]: x["d"] for x in j.get("data", [])}; now = time.time(); pairs = []
    for c, prod in CB.items():
        for i, tf in enumerate((1, 5, 15, 60)):
            r = requests.get(f"https://api.exchange.coinbase.com/products/{prod}/candles", params=dict(granularity=tf * 60), timeout=20).json()
            r = sorted(r, key=lambda x: x[0]); a = np.array(r, float)
            mine = rating(a[:, 3], a[:, 2], a[:, 1], a[:, 4], a[:, 5])
            t_ = tv.get(c)
            if mine and t_ and t_[i] is not None:
                pairs.append((mine[0], t_[i], mine[1], t_[4 + i], mine[2], t_[8 + i]))
                P(f"  {c:5s} {tf:3d}m  rebuilt all {mine[0]:+.2f} (ma {mine[1]:+.2f} osc {mine[2]:+.2f}) · TradingView all {t_[i]:+.2f} (ma {t_[4 + i]:+.2f} osc {t_[8 + i]:+.2f})")
            time.sleep(0.2)
    if pairs:
        A = np.array(pairs); lab = lambda x: np.digitize(x, [-0.5, -0.1, 0.1, 0.5])
        P(f"  agreement over {len(A)}: corr all {np.corrcoef(A[:, 0], A[:, 1])[0, 1]:.2f} · ma {np.corrcoef(A[:, 2], A[:, 3])[0, 1]:.2f} · osc {np.corrcoef(A[:, 4], A[:, 5])[0, 1]:.2f}"
          f" · same label (strong sell/sell/neutral/buy/strong buy) {np.mean(lab(A[:, 0]) == lab(A[:, 1])):.0%} · same side {np.mean(np.sign(np.round(A[:, 0], 2)) == np.sign(np.round(A[:, 1], 2))):.0%}")
except Exception as e: P("  rebuild check failed:", e)

# ---------------- 2. LAG calls split by the rating ----------------
q = K.read_gz(f"{K.DATA}/pred_log.csv.gz", list(K.PRED_COLS))
for k in ("t", "t1", "tl", "up", "p", "mid", "px", "won"): q[k] = pd.to_numeric(q[k], errors="coerce")
q = q.dropna(subset=["won", "up", "px", "p"]); q = q[~q.st.astype(str).str.startswith(("holding", "flipped", "lock"))]
q["fs"] = np.where(q.up == 1, q.p, 1 - q.p); q["disc"] = q.fs - q.px
X = q[(q.up == 0) & (q.tl >= 4) & (q.tl <= 8) & (q.px >= .40) & (q.px <= .70) & (q.disc >= 0.05)].sort_values("t").groupby("tk").head(1).copy()
X["day"] = pd.to_datetime(X.t, unit="s").dt.date
P(f"\n== 2. {K.PROFILE}: {len(X)} LAG calls · {X.day.nunique()} days")
SYM = {c: f"{c}USDT" for c in ("BTC", "ETH", "SOL", "XRP", "DOGE", "BNB", "HYPE", "ZEC", "NEAR")}


def one(c, day):
    u = f"https://data.binance.vision/data/futures/um/daily/klines/{SYM[c]}/1m/{SYM[c]}-1m-{day}.zip"
    for _ in range(3):
        try:
            r = requests.get(u, timeout=40)
            if r.status_code == 404: return None
            z = zipfile.ZipFile(io.BytesIO(r.content)); d = pd.read_csv(z.open(z.namelist()[0]), header=None)
            if not str(d.iloc[0, 0]).isdigit(): d = d.iloc[1:]
            d = d.iloc[:, :6].astype(float); d.columns = ["t", "o", "h", "l", "c", "v"]
            d["t"] = np.where(d.t > 1e14, d.t / 1e6, np.where(d.t > 1e11, d.t / 1e3, d.t)); d["coin"] = c; return d
        except Exception: time.sleep(2)
    return None


days = pd.date_range(pd.to_datetime(X.t.min() - 56 * 86400, unit="s").normalize(), pd.to_datetime(X.t.max(), unit="s").normalize(), freq="D").strftime("%Y-%m-%d")
jobs = [(c, d) for c in sorted(X.c.unique()) if c in SYM for d in days]
with ThreadPoolExecutor(12) as ex: raw = [x for x in ex.map(lambda a: one(*a), jobs) if x is not None]
C1 = pd.concat(raw, ignore_index=True).drop_duplicates(["coin", "t"]).sort_values(["coin", "t"])
P(f"  candles: {len(C1):,} 1-min from {len(raw)} of {len(jobs)} coin-days (the latest day may not be archived yet)")
G = {c: g.reset_index(drop=True) for c, g in C1.groupby("coin")}
rows = []
for _, r in X.iterrows():
    d1 = G.get(r.c)
    if d1 is None or d1.t.max() < r.t - 120: continue
    out = dict(idx=_)
    for tf in TFS:
        b = bars_at(d1, r.t, tf)
        rt = rating(*b) if b is not None and len(b[0]) >= 60 else None
        if rt: out[f"all{tf}"], out[f"ma{tf}"], out[f"osc{tf}"] = rt
    rows.append(out)
R_ = pd.DataFrame(rows).set_index("idx"); X = X.join(R_, how="inner")
P(f"  rated: {len(X)} calls ({X.day.min()} → {X.day.max()})")
days_ = sorted(X.day.unique()); half = days_[len(days_) // 2]


def res(g):
    if not len(g): return "n   0"
    co = g.px + fee(g.px); return f"n {len(g):3d} right {g.won.mean():5.1%} paid {g.px.mean() * 100:3.0f}¢ {((g.won - co).sum() / co.sum()):+6.1%}/$"


P(f"  all LAG calls: {res(X)} | older {res(X[X.day < half])} | newer {res(X[X.day >= half])}")
LAB = [("strong sell ≤ −0.5", lambda x: x <= -0.5), ("sell −0.5…−0.1", lambda x: (x > -0.5) & (x <= -0.1)), ("neutral", lambda x: x.abs() < 0.1),
       ("buy 0.1…0.5", lambda x: (x >= 0.1) & (x < 0.5)), ("strong buy ≥ 0.5", lambda x: x >= 0.5)]
for kind in ("all", "ma", "osc"):
    for tf in TFS:
        col = f"{kind}{tf}"
        if col not in X: continue
        P(f"\n  TradingView {kind.upper()} rating {tf}m (DOWN call: sell = agrees)")
        for nm, f in LAB:
            g = X[f(X[col])]
            P(f"    {nm:20s} {res(g)} | older {res(g[g.day < half])} | newer {res(g[g.day >= half])}")
P("\n  agree / against, ALL rating, per timeframe (agree = sell side ≤ −0.1, against = buy side ≥ 0.1)")
for tf in TFS:
    col = f"all{tf}"
    if col not in X: continue
    for nm, g in (("agrees (sell)", X[X[col] <= -0.1]), ("neutral", X[X[col].abs() < 0.1]), ("against (buy)", X[X[col] >= 0.1])):
        P(f"    {tf:3d}m {nm:14s} {res(g)} | older {res(g[g.day < half])} | newer {res(g[g.day >= half])}")
P("TV DONE")
