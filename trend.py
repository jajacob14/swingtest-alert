"""Chart-style trend context from CLOSED candles (1h and 4h), shared by the bots and the research scripts.

Hourly candles: crypto from Coinbase (granularity 3600), commodities from Yahoo futures (CL=F, GC=F, ...).
4h candles are built from the hourlies: crypto on 00/04/08/12/16/20 UTC, commodities on the CME session
(18/22/02/06/10/14 ET). Only candles that have CLOSED by time t are used, so nothing peeks ahead.

Textbook reads per timeframe:
  trend      bullish = close > EMA20 > EMA50, bearish = close < EMA20 < EMA50, else mixed
  structure  last 3 swing candles: higher highs + higher lows = HH/HL, lower highs + lower lows = LH/LL
  RSI14      ≥70 overbought, ≤30 oversold
  MACD       12/26/9 histogram above/below zero
  candle     bullish/bearish engulfing, hammer, shooting star, doji, 3 white soldiers / 3 black crows
  breakout   close above the prior 20-candle high / below the prior 20-candle low
"""
import time, math
from datetime import datetime, timezone
import numpy as np, pandas as pd, requests

YF = {"WTI": "CL=F", "BRENT": "BZ=F", "NATGAS": "NG=F", "GOLD": "GC=F", "SILVER": "SI=F",
      "COPPER": "HG=F", "PLATINUM": "PL=F", "PALLADIUM": "PA=F"}


def hourly_coinbase(prod, t0, t1):
    """Coinbase 1h candles [t0, t1] -> DataFrame ts(open), o, h, l, c (ascending)."""
    rows, a = [], int(t0) // 3600 * 3600
    while a < t1:
        b = min(a + 299 * 3600, int(t1))
        for k in range(4):
            try:
                r = requests.get(f"https://api.exchange.coinbase.com/products/{prod}/candles", timeout=15,
                                 params=dict(granularity=3600, start=datetime.fromtimestamp(a, timezone.utc).isoformat(),
                                             end=datetime.fromtimestamp(b, timezone.utc).isoformat()))
                if r.status_code == 200: rows += r.json(); break
                if r.status_code in (400, 404): return pd.DataFrame(columns=["ts", "o", "h", "l", "c"])
            except (requests.RequestException, ValueError): pass
            time.sleep(1 + k)
        a = b + 3600; time.sleep(0.2)
    d = pd.DataFrame(rows, columns=["ts", "l", "h", "o", "c", "v"]) if rows else pd.DataFrame(columns=["ts", "l", "h", "o", "c", "v"])
    return d[["ts", "o", "h", "l", "c"]].astype(float).drop_duplicates("ts").sort_values("ts").reset_index(drop=True)


def hourly_yahoo(sym, days=720):
    """Yahoo 1h futures candles (up to ~730 days) -> DataFrame ts(open), o, h, l, c."""
    import yfinance as yf
    d = yf.Ticker(sym).history(period=f"{min(days, 729)}d", interval="1h", auto_adjust=False, prepost=True)
    if d is None or not len(d): return pd.DataFrame(columns=["ts", "o", "h", "l", "c"])
    d = d.rename(columns=str.lower)
    ts = (d.index.tz_convert("UTC") - pd.Timestamp(0, tz="UTC")).total_seconds().values   # unit-proof (pandas 3 uses µs)
    out = pd.DataFrame(dict(ts=ts, o=d.open.values, h=d.high.values, l=d.low.values, c=d.close.values))
    return out.dropna().astype(float).drop_duplicates("ts").sort_values("ts").reset_index(drop=True)


def to_4h(h, crypto=True):
    """Aggregate hourlies into 4h candles. Crypto: UTC 00/04/..; commodities: ET 18/22/02/06/10/14 (CME session)."""
    if not len(h): return h.assign(te=[])
    ts = pd.to_datetime(h.ts, unit="s", utc=True)
    if crypto: key = (h.ts // 14400 * 14400).astype("int64")
    else:
        loc = ((ts.dt.tz_convert("America/New_York").dt.tz_localize(None) - pd.Timestamp(0)).dt.total_seconds()).astype("int64")   # ET wall clock
        off = loc.values - h.ts.values.astype("int64"); kl = (loc.values - 18 * 3600) // 14400 * 14400 + 18 * 3600
        key = pd.Series(kl - off)
    g = h.assign(k=key.values).groupby("k")
    d = pd.DataFrame(dict(o=g.o.first(), h=g.h.max(), l=g.l.min(), c=g.c.last(), n=g.ts.size()))
    d = d.rename_axis("ts").reset_index(); d["ts"] = d.ts.astype("int64"); d["te"] = d.ts + 14400
    return d


def to_1h(h):
    d = h.copy(); d["te"] = d.ts.astype("int64") + 3600; return d


def ema(x, n): return pd.Series(x).ewm(span=n, adjust=False).mean().values


def indicators(d):
    """Add the textbook reads to a candle frame (each row uses only that candle and earlier ones)."""
    d = d.copy().reset_index(drop=True)
    if not len(d): return d
    c, o, h, l = d.c.values, d.o.values, d.h.values, d.l.values
    d["e20"], d["e50"] = ema(c, 20), ema(c, 50)
    d["trend"] = np.where((c > d.e20) & (d.e20 > d.e50), "bullish", np.where((c < d.e20) & (d.e20 < d.e50), "bearish", "mixed"))
    dl = np.diff(c, prepend=c[0]); up_, dn_ = np.clip(dl, 0, None), np.clip(-dl, 0, None)
    ru, rd = pd.Series(up_).ewm(alpha=1 / 14, adjust=False).mean(), pd.Series(dn_).ewm(alpha=1 / 14, adjust=False).mean()
    d["rsi"] = (100 - 100 / (1 + ru / rd.replace(0, np.nan))).fillna(50).values
    m = ema(c, 12) - ema(c, 26); d["macd"] = m - ema(m, 9)
    hh = (h > np.roll(h, 1)) & (np.roll(h, 1) > np.roll(h, 2)); hl = (l > np.roll(l, 1)) & (np.roll(l, 1) > np.roll(l, 2))
    lh = (h < np.roll(h, 1)) & (np.roll(h, 1) < np.roll(h, 2)); ll = (l < np.roll(l, 1)) & (np.roll(l, 1) < np.roll(l, 2))
    d["struct"] = np.where(hh & hl, "HH/HL", np.where(lh & ll, "LH/LL", "range")); d.loc[:1, "struct"] = "range"
    body, rng = np.abs(c - o), np.maximum(h - l, 1e-12); top, bot = h - np.maximum(c, o), np.minimum(c, o) - l
    po, pc = np.roll(o, 1), np.roll(c, 1)
    pat = np.full(len(d), "", dtype=object)
    pat[body <= 0.1 * rng] = "doji"
    pat[(bot >= 2 * body) & (top <= 0.6 * body + 0.1 * rng) & (body > 0.1 * rng)] = "hammer"
    pat[(top >= 2 * body) & (bot <= 0.6 * body + 0.1 * rng) & (body > 0.1 * rng)] = "shooting star"
    pat[(c > o) & (pc < po) & (c >= po) & (o <= pc)] = "bullish engulfing"
    pat[(c < o) & (pc > po) & (c <= po) & (o >= pc)] = "bearish engulfing"
    g3 = (c > o) & (np.roll(c, 1) > np.roll(o, 1)) & (np.roll(c, 2) > np.roll(o, 2)) & (c > np.roll(c, 1)) & (np.roll(c, 1) > np.roll(c, 2))
    r3 = (c < o) & (np.roll(c, 1) < np.roll(o, 1)) & (np.roll(c, 2) < np.roll(o, 2)) & (c < np.roll(c, 1)) & (np.roll(c, 1) < np.roll(c, 2))
    pat[g3] = "3 white soldiers"; pat[r3] = "3 black crows"; pat[:2] = ""
    d["pat"] = pat
    hi20, lo20 = pd.Series(h).shift(1).rolling(20).max().values, pd.Series(l).shift(1).rolling(20).min().values
    d["brk"] = np.where(c > hi20, "breakout up", np.where(c < lo20, "breakdown", ""))
    d["col"] = np.where(c >= o, "green", "red")
    d.loc[:49, "trend"] = "mixed"
    return d


BULL_PAT, BEAR_PAT = {"bullish engulfing", "hammer", "3 white soldiers"}, {"bearish engulfing", "shooting star", "3 black crows"}


def lean(r):
    """Overall bullish/bearish score from one closed candle's reads (−5..+5)."""
    s = {"bullish": 1, "bearish": -1}.get(r["trend"], 0) + {"HH/HL": 1, "LH/LL": -1}.get(r["struct"], 0)
    s += (1 if r["macd"] > 0 else -1) + (1 if r["pat"] in BULL_PAT else -1 if r["pat"] in BEAR_PAT else 0)
    s += {"breakout up": 1, "breakdown": -1}.get(r["brk"], 0)
    return s


def asof(cd, tend, t):
    """Index of the last candle whose close time ≤ t (cd sorted by close time `tend`)."""
    i = np.searchsorted(tend, t, side="right") - 1
    return i


def text(r, tf):
    """'4h bullish · HH/HL · RSI 62 · MACD + · hammer' for one closed candle row."""
    bits = [f"{tf} {r['trend']}", r["struct"] if r["struct"] != "range" else "", f"RSI {r['rsi']:.0f}" + (" overbought" if r["rsi"] >= 70 else " oversold" if r["rsi"] <= 30 else ""),
            f"MACD {'+' if r['macd'] > 0 else '−'}", r["pat"], r["brk"]]
    return " · ".join(b for b in bits if b)
