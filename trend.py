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
    return coinbase_candles(prod, t0, t1, 3600)


def coinbase_candles(prod, t0, t1, g=3600):
    """Coinbase candles of g seconds (60/300/900/3600) [t0, t1] -> DataFrame ts(open), o, h, l, c (ascending)."""
    rows, a = [], int(t0) // g * g
    while a < t1:
        b = min(a + 299 * g, int(t1))
        for k in range(4):
            try:
                r = requests.get(f"https://api.exchange.coinbase.com/products/{prod}/candles", timeout=15,
                                 params=dict(granularity=g, start=datetime.fromtimestamp(a, timezone.utc).isoformat(),
                                             end=datetime.fromtimestamp(b, timezone.utc).isoformat()))
                if r.status_code == 200: rows += r.json(); break
                if r.status_code in (400, 404): return pd.DataFrame(columns=["ts", "o", "h", "l", "c"])
            except (requests.RequestException, ValueError): pass
            time.sleep(1 + k)
        a = b + g; time.sleep(0.15)
    d = pd.DataFrame(rows, columns=["ts", "l", "h", "o", "c", "v"]) if rows else pd.DataFrame(columns=["ts", "l", "h", "o", "c", "v"])
    return d[["ts", "o", "h", "l", "c", "v"]].astype(float).drop_duplicates("ts").sort_values("ts").reset_index(drop=True)


def hourly_yahoo(sym, days=720):
    """Yahoo 1h futures candles (up to ~730 days) -> DataFrame ts(open), o, h, l, c."""
    import yfinance as yf
    d = yf.Ticker(sym).history(period=f"{min(days, 729)}d", interval="1h", auto_adjust=False, prepost=True)
    if d is None or not len(d): return pd.DataFrame(columns=["ts", "o", "h", "l", "c"])
    d = d.rename(columns=str.lower)
    ts = (d.index.tz_convert("UTC") - pd.Timestamp(0, tz="UTC")).total_seconds().values   # unit-proof (pandas 3 uses µs)
    out = pd.DataFrame(dict(ts=ts, o=d.open.values, h=d.high.values, l=d.low.values, c=d.close.values))
    return out.dropna().astype(float).drop_duplicates("ts").sort_values("ts").reset_index(drop=True)


def yahoo_bars(sym, interval="5m", days=59):
    """Yahoo futures bars (5m: last ~60 days) -> DataFrame ts(open), o, h, l, c."""
    import yfinance as yf
    d = yf.Ticker(sym).history(period=f"{days}d", interval=interval, auto_adjust=False, prepost=True)
    if d is None or not len(d): return pd.DataFrame(columns=["ts", "o", "h", "l", "c"])
    d = d.rename(columns=str.lower); ts = (d.index.tz_convert("UTC") - pd.Timestamp(0, tz="UTC")).total_seconds().values
    out = pd.DataFrame(dict(ts=ts, o=d.open.values, h=d.high.values, l=d.low.values, c=d.close.values, v=d.volume.values if "volume" in d else 0.0))
    return out.dropna().astype(float).drop_duplicates("ts").sort_values("ts").reset_index(drop=True)


def resample(d, g):
    """Aggregate candles into g-second candles (aligned to the epoch: 5m/15m line up with Kalshi's windows)."""
    k = (d.ts.astype("int64") // g * g); x = d.assign(k=k.values).groupby("k")
    cols = dict(o=x.o.first(), h=x.h.max(), l=x.l.min(), c=x.c.last())
    if "v" in d: cols["v"] = x.v.sum()
    out = pd.DataFrame(cols).rename_axis("ts").reset_index()
    out["ts"] = out.ts.astype(float); return out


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


# ---------------- 📦 TradingView/"smart money" boxes: fair-value gaps, order blocks, swing lows/highs, liquidity sweeps ----
# FVG (fair-value gap): a 3-candle imbalance. Bullish when candle i's low is above candle i-2's high (box = that gap);
#   bearish when candle i's high is below candle i-2's low. It shrinks as price trades into it and is FILLED once crossed.
# Order block: the last opposite-colour candle before the impulse that left the gap (bullish OB = last red candle before
#   a bullish FVG; box = its low..high). Broken once a candle CLOSES through the far side.
# Swing low/high: a candle whose low/high is the extreme of ±n candles (known only n candles later: no peeking).
# Sweep: price wicks below the latest swing low (or above the swing high) and CLOSES back above (below) it.
def boxes(d, tf="1m", life=6 * 3600, n_sw=10, min_atr=0.3, snaps=None):
    """Walk candles d (ts=open, o,h,l,c; fixed spacing) in order. For each time in `snaps` (sorted epoch seconds), record the
    boxes still active from candles CLOSED by then: {t: dict(boxes=[(kind, dir, lo, hi, tf, t_made)], swl, swh, sweep)}."""
    if not len(d): return {}
    ts, o, h, l, c = (d[k].to_numpy(float) for k in ("ts", "o", "h", "l", "c"))
    g = float(np.median(np.diff(ts))) if len(ts) > 2 else 60.0; te = ts + g
    tr = np.maximum(h - l, np.maximum(abs(h - np.r_[c[0], c[:-1]]), abs(l - np.r_[c[0], c[:-1]])))
    atr = pd.Series(tr).ewm(alpha=1 / 14, adjust=False).mean().to_numpy()
    act, out, swl, swh, sweep, sw_t = [], {}, None, None, 0, 0.0
    LO, HI = [], []                                          # confirmed swing lows/highs (time, price) for trendlines
    snaps = np.asarray(sorted(snaps or []), float); j = 0
    for i in range(len(ts)):
        while j < len(snaps) and snaps[j] < te[i]:           # snapshot before candle i closes
            out[snaps[j]] = dict(boxes=[tuple(b) for b in act], swl=swl, swh=swh, sweep=sweep if snaps[j] - sw_t <= 900 else 0,
                                 lows=LO[-3:], highs=HI[-3:], atr=float(atr[i - 1]) if i else 0.0, last_lo=float(l[i - 1]) if i else None,
                                 last_hi=float(h[i - 1]) if i else None); j += 1
        hi_, lo_, cl_ = h[i], l[i], c[i]; keep = []
        for b in act:                                        # b = [kind, dir, lo, hi, tf, t_made]
            if te[i] - b[5] > life: continue
            if b[0] == "gap":
                if b[1] > 0:
                    if lo_ <= b[2]: continue                 # filled through the bottom
                    b[3] = min(b[3], lo_)
                else:
                    if hi_ >= b[3]: continue
                    b[2] = max(b[2], hi_)
                if b[3] <= b[2]: continue
            else:
                if (b[1] > 0 and cl_ < b[2]) or (b[1] < 0 and cl_ > b[3]): continue   # closed through: broken
            keep.append(b)
        act = keep
        if i >= 2:
            if l[i] > h[i - 2] and l[i] - h[i - 2] >= min_atr * atr[i]:
                act.append(["gap", 1, h[i - 2], l[i], tf, te[i]])
                k = next((k for k in (i - 2, i - 3, i - 4) if k >= 0 and c[k] < o[k]), None)
                if k is not None and not any(b[0] == "block" and b[2] == l[k] and b[3] == h[k] for b in act): act.append(["block", 1, l[k], h[k], tf, te[i]])
            if h[i] < l[i - 2] and l[i - 2] - h[i] >= min_atr * atr[i]:
                act.append(["gap", -1, h[i], l[i - 2], tf, te[i]])
                k = next((k for k in (i - 2, i - 3, i - 4) if k >= 0 and c[k] > o[k]), None)
                if k is not None and not any(b[0] == "block" and b[2] == l[k] and b[3] == h[k] for b in act): act.append(["block", -1, l[k], h[k], tf, te[i]])
        act = act[-60:]
        if i >= 2 * n_sw:                                    # swing confirmed n_sw candles after it printed
            m = i - n_sw; w = slice(m - n_sw, i + 1)
            if l[m] == l[w].min():
                swl = l[m]
                if LO and ts[m] - LO[-1][0] < n_sw * g:       # same swing (flat bottom): keep one point
                    if l[m] <= LO[-1][1]: LO[-1] = (float(ts[m]), float(l[m]))
                else: LO.append((float(ts[m]), float(l[m]))); del LO[:-6]
            if h[m] == h[w].max():
                swh = h[m]
                if HI and ts[m] - HI[-1][0] < n_sw * g:
                    if h[m] >= HI[-1][1]: HI[-1] = (float(ts[m]), float(h[m]))
                else: HI.append((float(ts[m]), float(h[m]))); del HI[:-6]
        if swl is not None and lo_ < swl and cl_ > swl: sweep, sw_t = 1, te[i]       # swept the lows, reclaimed
        if swh is not None and hi_ > swh and cl_ < swh: sweep, sw_t = -1, te[i]      # swept the highs, rejected
    while j < len(snaps):
        out[snaps[j]] = dict(boxes=[tuple(b) for b in act], swl=swl, swh=swh, sweep=sweep if snaps[j] - sw_t <= 900 else 0,
                             lows=LO[-3:], highs=HI[-3:], atr=float(atr[-1]), last_lo=float(l[-1]), last_hi=float(h[-1])); j += 1
    return out


def box_read(snap, px, strike, up):
    """Classify the boxes around a leading side. UP leads when price ≥ strike. Returns a dict of plain labels:
    guard = a box pointing the leader's way between the strike and the price (support for UP / resistance for DOWN);
    against = a box pointing the other way between them; cap = an opposing box just ahead (within the price-strike distance);
    inside = price sits inside a box (its direction); strike_in = the strike sits inside a box; sweep = recent sweep's direction."""
    if not snap or not px or not strike: return {}
    lo_, hi_ = min(px, strike), max(px, strike); d = abs(px - strike) or px * 1e-4; s = 1 if up else -1
    r = dict(guard=0, against=0, cap=0, inside=0, strike_in=0, gap_between=0)
    for kind, dr, lo, hi, tf, _ in snap["boxes"]:
        if hi > lo_ and lo < hi_:                            # overlaps the stretch between strike and price
            r["guard" if dr == s else "against"] += 1
            if kind == "gap": r["gap_between"] += 1
        if dr == -s and ((up and px < lo <= px + d) or (not up and px - d <= hi < px)): r["cap"] += 1
        if lo <= px <= hi: r["inside"] = dr
        if lo <= strike <= hi: r["strike_in"] = 1
    r["sweep"] = snap.get("sweep", 0) * s                    # +1 = the last sweep favours the leader
    return r


def tline(pts, t):
    """The trendline through the last two swing points [(time, price), …]: (value at time t, slope per hour) or None."""
    if not pts or len(pts) < 2: return None
    (t0, v0), (t1, v1) = pts[-2], pts[-1]
    if t1 <= t0: return None
    k = (v1 - v0) / (t1 - t0); return v0 + k * (t - t0), k * 3600


def line_read(snap, t, t_end, px, strike, up):
    """Diagonal trendlines like the ones drawn on TradingView: support = line through the last two swing lows, resistance =
    through the last two swing highs. For the leading side (support for UP, resistance for DOWN):
      hold   = where that line will be at the close vs the target ('beyond' = the line stays on the leader's side of the target)
      touch  = the last closed candle came within ~¼ ATR of the line; broken = price already closed through it
      slope  = the line is rising / falling."""
    if not snap or not px or not strike: return {}
    pts = snap.get("lows") if up else snap.get("highs")
    a = tline(pts, t); b = tline(pts, t_end)
    if not a or not b: return dict(line="no line")
    now_v, slope = a; end_v = b[0]; s = 1 if up else -1; atr = snap.get("atr") or px * 5e-4
    broken = (px - now_v) * s < 0
    ext = snap.get("last_lo") if up else snap.get("last_hi")
    touch = (not broken) and ext is not None and abs(ext - now_v) <= 0.25 * atr
    return dict(line="broken" if broken else "touching" if touch else "above it" if up else "below it",
                hold="line beyond the target at the close" if (end_v - strike) * s > 0 else "line crosses the target before the close",
                slope=("rising" if slope > 0 else "falling") + (" (with the leader)" if slope * s > 0 else " (against the leader)"))


# ---------------- 🎯 close projection: where the price ends at the window's close (research_project.py fits it) ----------------
PFEAT = ("r1", "r3", "r5", "r15", "r60", "jump", "vr", "volr", "turn", "tr4", "tr1", "boxb", "sweep", "lsup", "lres")


def proj_feats(d, t, t0, sv_n=60):
    """Features at time t from 1-candle data d (ts=open, o,h,l,c[,v]) using candles CLOSED by t; t0 = window start.
    Returns are in σ units (σ = per-candle volatility over the last sv_n candles × √k)."""
    ts = d.ts.to_numpy(float); g = float(np.median(np.diff(ts[-50:]))) if len(ts) > 2 else 60.0
    i = int(np.searchsorted(ts + g, t, side="right")) - 1
    if i < sv_n + 60: return None
    c = d.c.to_numpy(float); lr = np.diff(np.log(c[i - sv_n - 60:i + 1])); sv = float(np.std(lr[-sv_n:])) or 1e-6
    f = {"sv": sv, "g": g, "px": float(c[i])}
    for k, nm in ((1, "r1"), (3, "r3"), (5, "r5"), (15, "r15"), (60, "r60")):
        kk = max(1, int(round(k * 60 / g))) if g < 300 or k >= 5 else None
        f[nm] = float(np.log(c[i] / c[i - kk]) / (sv * np.sqrt(kk))) if kk and i - kk >= 0 else 0.0
    w = lr[-int(max(1, 900 / g)):]; f["jump"] = float(np.max(np.abs(w)) / sv) if len(w) else 0.0
    f["jump"] *= float(np.sign(w[np.argmax(np.abs(w))])) if len(w) else 0.0        # signed: size and direction of the biggest jump
    f["vr"] = float(np.std(lr[-int(max(2, 900 / g)):]) / sv) - 1.0                  # recent vol vs normal
    if "v" in d and d.v.notna().any():
        v = d.v.to_numpy(float); a = v[max(0, i - 4):i + 1].mean(); b = v[max(0, i - 60):i + 1].mean() or 1.0
        f["volr"] = float(np.log((a + 1e-9) / (b + 1e-9))) * np.sign(f["r5"])     # volume surge in the move's direction
    else: f["volr"] = 0.0
    j0 = int(np.searchsorted(ts, t0))                                                # turn of the candle: the window's first candle
    f["turn"] = float(np.log(c[j0] / d.o.to_numpy(float)[j0]) / sv) if 0 <= j0 <= i else 0.0
    return f
