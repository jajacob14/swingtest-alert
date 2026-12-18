#!/usr/bin/env python3
"""Kalshi COMMODITY scanner: whales, spikes, trends + 15-min UP/DOWN predictions. REPORTS ONLY (never trades, no key).

Markets: WTI, Brent, NatGas, gold, silver, copper, platinum, palladium (Kalshi 15-min up/down + hourly/daily markets).
  🎯 Edge call    model beats Kalshi's 15-min price by 4+ pts after fees on a PROVEN market
  📈 15-min board once per window: every commodity's UP/DOWN odds vs Kalshi + whale flow
  🐋 Whale        big money on any commodity market (sliced orders merged), bullish/bearish, what past whales did next
  ⚡ Spike        fast jump on a commodity market
  ✅/❌ Result     every edge call graded at settlement · 📊 digest every 6h
Data, all combined: (1) the commodity bot's 3-week Kalshi cache, (2) fresh Kalshi pulls of the last 3 weeks + past
months, (3) every window's trades (order flow + big-money flow), (4) whale history this scanner gathered live.
Model: p = σ(logit(Kalshi mid) + w·x), so it learns only what Kalshi's own price misses. Trained on 3 weeks, tested on the
newest 30%, then re-checked on past months it never saw. PROVEN = beats Kalshi on both. Retrains every 6h; live misses x1.5.

Switches: kwhale/switches.json (markets on/off, alert types on/off, pause_all), re-read every 5 min while live.
Commands: build | live | train | report | doctor | testnotify | selftest
"""
import glob, json, math, os, re, subprocess, sys, threading, time
from collections import defaultdict, deque
from statistics import NormalDist
from concurrent.futures import ThreadPoolExecutor
from datetime import datetime, timezone
from zoneinfo import ZoneInfo
import numpy as np, pandas as pd, requests

for _k, _v in list(os.environ.items()):  # tolerate secrets pasted with stray spaces/newlines
    if _v != _v.strip(): os.environ[_k] = _v.strip()


def E(k, d): return type(d)(os.getenv(k) or d)


API, WEB = "https://api.elections.kalshi.com/trade-api/v2", "https://kalshi.com/markets"
PROFILE = os.getenv("KW_PROFILE", "commodity")       # "crypto" = same engine on Kalshi's crypto 15-min markets + live spot
CRYPTO = PROFILE in ("crypto", "crypto9")             # crypto9 = second crypto channel: all 9 of Kalshi's 15-min crypto markets
DIR = E("KW_DIR", {"crypto": "kcrypto", "crypto9": "kcrypto9"}.get(PROFILE, "kwhale")); DATA = f"{DIR}/data"   # data/ lives in the Actions cache; model.json + report.md go in git
OLD_CACHE = "data"                                   # commodity bot's 3-week Kalshi cache (read only)
if PROFILE == "crypto9":
    COMMS = ("ETH", "BTC", "SOL", "XRP", "NEAR", "HYPE", "DOGE", "BNB", "ZEC")   # the model's order (feature columns): don't reorder
    SHOW = ("DOGE", "XRP", "ETH", "BTC", "SOL", "NEAR", "HYPE", "BNB", "ZEC")    # Kalshi's on-screen order (display only)
    KEYS = {c: (c,) for c in COMMS}
    SPOT = {c: f"{c}-USD" for c in COMMS}                  # Coinbase; a coin it doesn't list falls back to Kalshi-only features
    LBL, lbl, TOPIC_ENV = "Crypto all", "crypto", "KC_NTFY_TOPIC"   # same ntfy topic as the core crypto bot; the channel switch decides who pushes
elif CRYPTO:
    COMMS = ("BTC", "ETH", "SOL", "XRP", "DOGE")             # the markets on your Kalshi (BNB, HYPE dropped); model order
    SHOW = ("DOGE", "XRP", "ETH", "BTC", "SOL")              # Kalshi's on-screen order (display only)
    KEYS = {c: (c,) for c in COMMS}
    SPOT = {"BTC": "BTC-USD", "ETH": "ETH-USD", "SOL": "SOL-USD", "XRP": "XRP-USD", "DOGE": "DOGE-USD"}
    LBL, lbl, TOPIC_ENV = "Crypto", "crypto", "KC_NTFY_TOPIC"
else:
    COMMS = ("WTI", "BRENT", "NATGAS", "GOLD", "SILVER", "COPPER", "PLATINUM", "PALLADIUM")
    SHOW = ("GOLD", "SILVER", "WTI", "BRENT", "COPPER", "NATGAS", "PALLADIUM", "PLATINUM")  # Kalshi's on-screen order (display only; COMMS stays the model's order)
    KEYS = {"WTI": ("WTI", "OIL"), "BRENT": ("BRENT",), "NATGAS": ("NATGAS", "NG"), "GOLD": ("GOLD",), "SILVER": ("SILVER",),
            "COPPER": ("COPPER",), "PLATINUM": ("PLATINUM",), "PALLADIUM": ("PALLADIUM",)}
    SPOT = {}
    LBL, lbl, TOPIC_ENV = "Commodities", "commodity", "KW_NTFY_TOPIC"
K15 = {c: f"KX{c}15M" for c in COMMS}
FLOW = E("KW_FLOW", 0 if CRYPTO else 1) == 1  # per-window trade pulls (crypto windows have too many trades; spot carries the signal)
MIN_WHALE = E("KW_MIN_WHALE", 2000.0 if CRYPTO else 500.0)      # commodity markets are thin: $500+ merged order = whale
ALERT_WHALE = E("KW_ALERT_WHALE", 10000.0 if CRYPTO else 2000.0)
BIG = 100.0                               # single trade ≥ $100 counts toward big-money flow in 15-min windows
EDGE = E("KW_EDGE", 0.04)                 # model must beat Kalshi's ask by 4 pts after fees
KMAX = 0.70                               # never suggest paying over 70¢ (call it before Kalshi prices it in)
POLL, RPS = E("KW_POLL", 4 if CRYPTO else 8), E("KW_RPS", 10.0)   # crypto: poll Kalshi trades every 4 s
WEEKS_D, MONTHS_D, SAMPLE = E("KW_WEEKS_DAYS", 21), E("KW_MONTHS_DAYS", 90), E("KW_MONTHS_SAMPLE", 3)
CLUSTER_GAP, CK = 30, (12, 9, 6, 3)
# crypto 15-min books trade several times a second, so a 30-s gap would merge a whole window of strangers into one
# "whale": there a whale is one order's fills (prints ≤1 s apart, ≤5 s from its first print). Commodity unchanged.
CLUSTER_GAP, CLUSTER_SPAN, WHALE_V = (1, 5, 2) if CRYPTO else (CLUSTER_GAP, float("inf"), 1)
ET = ZoneInfo("America/New_York")
SESS = ("ASIA", "EU", "US")
SF = ("sgap", "sr1", "sr3", "sr5", "svz", "sok") if CRYPTO else ()   # crypto: live spot vs the window's target (digital fair value), spot momentum, vol
KF = ("dmid1", "dmid3", "dmid5", "spread", "kvol", "vcum", "tleft", "ext", "ofi3", "bigc") + tuple(f"s_{s}" for s in SESS) + tuple(f"m_{c}" for c in COMMS) + SF
KCOLS = ["ticker", "close", "strike", "up", "ts", "bid", "ask", "last", "vol", "yf", "nf", "bf"]


# ---------------- utils ----------------
def ts_of(s): return datetime.fromisoformat(str(s).replace("Z", "+00:00")).timestamp()
def fnum(x, d=0.0):
    try: return float(x)
    except (TypeError, ValueError): return d
def sig(z): return 1 / (1 + np.exp(-np.clip(z, -30, 30)))
def logit(p): p = np.clip(np.asarray(p, float), 0.01, 0.99); return np.log(p / (1 - p))
def fee(p): return math.ceil(7 * p * (1 - p) - 1e-9) / 100  # Kalshi taker fee per contract
def fees(a): return np.array([fee(x) for x in np.clip(np.asarray(a, float), 0.01, 0.99)])
def et(t, f="%-I:%M%p"): return datetime.fromtimestamp(t, ET).strftime(f).lower()
def money(x): return f"${x:,.0f}"
def cents(p): return f"{p * 100:.0f}¢"
def slog(v, s=100.0): return np.sign(v) * np.log1p(np.abs(v) / s)
def slug(s): return "-".join(w for w in "".join(c if c.isalnum() else " " for c in s.lower()).split())
def load_json(p, d):
    try: return json.load(open(p))
    except Exception: return d
def save_json(p, o):
    os.makedirs(os.path.dirname(p) or ".", exist_ok=True); tmp = p + ".tmp"; json.dump(o, open(tmp, "w"), indent=1, default=float); os.replace(tmp, p)
SW_DEFAULT = {"pause_all": False, "markets": {c: True for c in COMMS},
              "alerts": {"board": True, "edge_calls": True, "results": True, "whales": True, "spikes": True, "digest": True, "open_close": True, "low_spikes": True, "pred_results": True, "board_update": True, "waves": True, "scalps": True}}
_SW = {"sw": None, "t": 0}


def switches(force=False):
    """kwhale/switches.json: turn markets / alert types on or off, or pause everything. Edit it on GitHub; the live bot
    re-reads it from the remote branch every 5 min (no restart). Data collection and learning never stop."""
    if _SW["sw"] is not None and not force and time.time() - _SW["t"] < 300: return _SW["sw"]
    txt = None
    if os.getenv("GIT_PERSIST"):
        br = os.getenv("GITHUB_REF_NAME", "main")
        r = subprocess.run(f"git fetch -q origin {br} && git show origin/{br}:{DIR}/switches.json", shell=True, capture_output=True, text=True)
        txt = r.stdout if r.returncode == 0 else None
    try: sw = json.loads(txt) if txt else load_json(f"{DIR}/switches.json", {})
    except ValueError: sw = _SW["sw"] or {}; print("switches.json is not valid JSON: keeping previous switches", flush=True)
    out = json.loads(json.dumps(SW_DEFAULT))
    out["pause_all"] = bool(sw.get("pause_all", False))
    for k in ("markets", "alerts"): out[k].update({a: bool(b) for a, b in (sw.get(k) or {}).items() if a in out[k]})
    if _SW["sw"] and out != _SW["sw"]: print("switches changed:", out, flush=True)
    _SW.update(sw=out, t=time.time()); return out


def on(kind, comm=None):
    sw = switches()
    return not sw["pause_all"] and sw["alerts"].get(kind, True) and (comm is None or sw["markets"].get(comm, True))


def comm_of(tk):
    s = str(tk).split("-")[0].upper()
    if not s.startswith("KX"): return None
    s = s[2:]
    for c, ks in KEYS.items():
        if any(s.startswith(k) for k in ks): return c
    return None
def is15(tk, comm=None):
    comm = comm or comm_of(tk); return bool(comm) and str(tk).upper().startswith(K15[comm] + "-")


def label15(meta, tk):
    """'15-min · target $4,041.83' instead of the market's question text."""
    m = re.search(r"Target Price:\s*([^\]]+)", meta.get("title") or "")
    return "15-min window" + (f" · target {m.group(1).strip()}" if m else "")


SESS_NAME = {"US": "US session", "EU": "Europe session", "ASIA": "Asia session"}


def session(t):
    h = datetime.fromtimestamp(t, ET).hour
    return "US" if 9 <= h < 18 else ("EU" if 3 <= h < 9 else "ASIA")


# ---------------- Kalshi public API ----------------
SES = requests.Session(); SES.headers["User-Agent"] = "kalshi-commodity-scanner/2.0"
_LOCK, _LAST = threading.Lock(), [0.0]


def get(path, **params):
    for i in range(5):
        with _LOCK:
            w = 1 / RPS - (time.time() - _LAST[0])
            if w > 0: time.sleep(w)
            _LAST[0] = time.time()
        try:
            r = SES.get(API + path, params={k: v for k, v in params.items() if v is not None}, timeout=20)
            if r.status_code == 429: time.sleep(2 ** i); continue
            if r.status_code in (400, 404): return {}
            r.raise_for_status(); return r.json()
        except (requests.RequestException, ValueError) as e:
            if i == 4: print("GET failed", path, e, flush=True); return {}
            time.sleep(2 ** i)
    return {}


def parse(t):
    """Trade -> (ts, id, ticker, side +1 YES / -1 NO, yes_price, contracts, $ paid by taker)."""
    yp = fnum(t.get("yes_price_dollars"), None)
    if yp is None: yp = fnum(t.get("yes_price")) / 100
    npx = fnum(t.get("no_price_dollars"), None)
    if npx is None: npx = 1 - yp
    n = fnum(t.get("count_fp"), None)
    if n is None: n = fnum(t.get("count"))
    sd = 1 if (t.get("taker_side") or "").lower() == "yes" else -1
    return ts_of(t["created_time"]), t.get("trade_id", ""), t.get("ticker", ""), sd, yp, n, n * (yp if sd > 0 else npx)


def trades_since(t0, max_pages=30):
    """Commodity trades with ts >= t0, oldest first (the public feed covers every market; we keep commodities)."""
    out, cur = [], None
    for _ in range(max_pages):
        j = get("/markets/trades", limit=1000, min_ts=int(t0), cursor=cur); tr = j.get("trades") or []
        for x in tr:
            if comm_of(x.get("ticker", "")):
                try: out.append(parse(x))
                except Exception: pass
        cur = j.get("cursor")
        if not cur or not tr: break
    return sorted(out, key=lambda r: r[0])


_CUT = {}


def trade_cutoff():
    if "t" not in _CUT:
        j = get("/historical/cutoff"); v = j.get("trades_created_ts") or j.get("trades_cutoff_ts")
        _CUT["t"] = ts_of(v) if isinstance(v, str) else fnum(v, 0)
    return _CUT["t"]


def ticker_trades(tk, t0, t1):
    """All trades of one market in [t0, t1] (historical archive for old ones)."""
    paths = ("/historical/trades",) if t1 < trade_cutoff() else ("/markets/trades",)
    out = []
    for path in paths:
        cur = None
        for _ in range(20):
            j = get(path, ticker=tk, limit=1000, min_ts=int(t0), max_ts=int(t1) + 1, cursor=cur); tr = j.get("trades") or []
            mine = [x for x in tr if x.get("ticker", tk) == tk]
            if tr and not mine: break                     # endpoint ignored the ticker filter: don't page the whole exchange
            for x in mine:
                try: out.append(parse(x))
                except Exception: pass
            cur = j.get("cursor")
            if not cur or not tr: break
    return out


def minute_flow(trs):
    """Trades -> {candle end ts: [YES taker $, NO taker $, signed big-trade $]}."""
    f = defaultdict(lambda: [0.0, 0.0, 0.0])
    for ts, _, _, sd, _, _, usd in trs:
        b = f[int(math.ceil(ts / 60) * 60)]; b[0 if sd > 0 else 1] += usd
        if usd >= BIG: b[2] += sd * usd
    return f


def cval(cd, side, k="close"):
    d = cd.get(side) or {}
    v = d.get(f"{k}_dollars")
    if v is None:
        v = fnum(d.get(k), float("nan"))
        return v / 100 if v > 1.0 else v  # legacy cent fields
    return fnum(v, float("nan"))


def candles(series, tk, t0, t1):
    for path in (f"/series/{series}/markets/{tk}/candlesticks", f"/historical/markets/{tk}/candlesticks"):
        cs = get(path, start_ts=int(t0), end_ts=int(t1), period_interval=1).get("candlesticks") or []
        if cs: return cs
    return []


def window_rows(mkt, m, upto=None):
    """One 15-min window -> 1-min Kalshi quote rows + that minute's order flow (same schema offline and live)."""
    t1 = int(ts_of(m["close_time"])); t_end = min(t1, int(upto)) if upto else t1
    fl = minute_flow(ticker_trades(m["ticker"], t1 - 900, t_end)) if FLOW else {}
    out = []
    for cd in candles(K15[mkt], m["ticker"], t1 - 900, t_end):
        e = int(cd["end_period_ts"]); y, n, b = fl.get(e, (0.0, 0.0, 0.0))
        out.append(dict(ticker=m["ticker"], close=m["close_time"], strike=m.get("floor_strike"), up=int(m.get("result") == "yes"),
                        ts=e, bid=cval(cd, "yes_bid"), ask=cval(cd, "yes_ask"), last=cval(cd, "price"),
                        vol=fnum(cd.get("volume_fp", cd.get("volume"))), yf=round(y, 2), nf=round(n, 2), bf=round(b, 2)))
    return out


def settled_windows(mkt, since):
    """Settled 15-min windows closing after `since`: live listing, then the historical archive."""
    got = {}
    for path in ("/markets", "/historical/markets"):
        cur = None
        for _ in range(300):
            j = get(path, series_ticker=K15[mkt], status="settled" if path == "/markets" else None, limit=1000, cursor=cur, min_close_ts=int(since))
            ms = j.get("markets") or []
            for m in ms:
                if m.get("ticker", "").startswith(K15[mkt] + "-") and m.get("result") in ("yes", "no") and m.get("close_time") and ts_of(m["close_time"]) >= since: got.setdefault(m["ticker"], m)
            cur = j.get("cursor")
            if not cur or not ms or ts_of(ms[-1].get("close_time") or "2000-01-01T00:00:00Z") < since: break
        if got and min(ts_of(m["close_time"]) for m in got.values()) < since + 2 * 86400: break
    return sorted(got.values(), key=lambda m: m["close_time"])


def kpath(mkt): return f"{DATA}/k15_{mkt}.csv.gz"


def read_gz(p, cols=None):
    try: d = pd.read_csv(p)
    except Exception: return pd.DataFrame(columns=cols or [])
    for c in cols or []:
        if c not in d: d[c] = np.nan
    return d


def load_k(mkt):
    """Our cache (with order flow) ∪ the commodity bot's cache, deduped (ours wins)."""
    d = pd.concat([read_gz(kpath(mkt), KCOLS), read_gz(f"{OLD_CACHE}/k_{mkt}.csv.gz", KCOLS)], ignore_index=True)
    return d.drop_duplicates(["ticker", "ts"], keep="first") if len(d) else d


def kfetch(mkt, days, sample=1, recent_days=WEEKS_D, deadline=None):
    """Pull settled windows of the last `days` (every `sample`-th one older than `recent_days`) with trades, and
    add order flow to the commodity bot's windows we only have quotes for. Newest first, saved every chunk,
    stops at `deadline` (the next build continues where this one stopped)."""
    mine = read_gz(kpath(mkt), KCOLS); have = set(mine.ticker); now = time.time()
    ms = [m for m in settled_windows(mkt, now - days * 86400) if m["ticker"] not in have]
    ms = [m for i, m in enumerate(ms) if ts_of(m["close_time"]) >= now - recent_days * 86400 or i % sample == 0]
    old = read_gz(f"{OLD_CACHE}/k_{mkt}.csv.gz", KCOLS); old = old[~old.ticker.isin(have)]
    known = {m["ticker"] for m in ms}
    enrich = old.drop_duplicates("ticker")[["ticker", "close", "strike", "up"]]
    enrich = [dict(ticker=r.ticker, close_time=r.close, floor_strike=r.strike, result="yes" if r.up == 1 else "no")
              for r in enrich.itertuples() if r.ticker not in known]
    todo = sorted(ms + enrich, key=lambda m: m["close_time"], reverse=True); done = 0
    for i in range(0, len(todo), 150):
        if deadline and time.time() > deadline: break
        ch = todo[i:i + 150]
        with ThreadPoolExecutor(4) as ex: rows = [r for rs in ex.map(lambda m: window_rows(mkt, m), ch) for r in rs]
        done += len(ch)
        if rows:
            allr = pd.concat([read_gz(kpath(mkt), KCOLS), pd.DataFrame(rows, columns=KCOLS)], ignore_index=True).drop_duplicates(["ticker", "ts"])
            allr = allr[allr.close.map(ts_of) >= now - (MONTHS_D + 10) * 86400]
            os.makedirs(DATA, exist_ok=True); allr.to_csv(kpath(mkt), index=False, compression="gzip")
    print(f"KFETCH {mkt}: {done}/{len(todo)} windows pulled ({len(ms)} new, {len(enrich)} bot windows given order flow) · "
          f"total {load_k(mkt).ticker.nunique()}" + (" · stopped at time budget" if done < len(todo) else ""), flush=True)


def harvest():
    """Keep the commodity part of everything this scanner gathered before (all-markets runs), drop the rest."""
    wh = []
    for p in glob.glob(f"{DATA}/whales_*.csv.gz"):
        d = read_gz(p)
        if len(d): wh.append(d[d.tk.map(comm_of).notna()])
    n_marks = 0
    for p in glob.glob(f"{DATA}/marks_*.csv.gz"):
        d = read_gz(p); n_marks += int(d.tk.map(comm_of).notna().sum()) if len(d) else 0
    out = pd.concat([read_gz(f"{DATA}/c_whales.csv.gz")] + wh, ignore_index=True) if wh else read_gz(f"{DATA}/c_whales.csv.gz")
    if len(out): out.drop_duplicates(["t", "tk", "sd"]).to_csv(f"{DATA}/c_whales.csv.gz", index=False, compression="gzip")
    for p in glob.glob(f"{DATA}/*"):
        if not os.path.basename(p).startswith(("k15_", "c_whales", "meta", "state", "live_preds", "spot_", "flow_log", "scalp_log", "ticks", "calls_log", "scalp_calls", "pat_log", "bounce_log", "p5_log", "path5_live", "lock_log", "penny_log", "swing_log")): os.remove(p)
    print(f"HARVEST: {len(out)} commodity whale events kept · {n_marks} commodity snapshots seen", flush=True)
    return out


def whale_stats():
    """Per commodity: how whales did 15m / 1h later (from all whale history gathered so far)."""
    d = read_gz(f"{DATA}/c_whales.csv.gz")
    if not len(d) or "r15" not in d: return {}
    d["comm"] = d.tk.map(comm_of)
    return {c: [int(len(g)), float(g.r15.sum()), float(g.r60.sum())] for c, g in d.dropna(subset=["r15"]).groupby("comm")}


# ---------------- features + model (same code offline and live) ----------------
def kcols(kd):
    """1-min Kalshi quotes + flow -> per-minute features (shared by the settlement model and the cheap-spike model)."""
    kd = kd.dropna(subset=["bid", "ask"]).copy()
    if not len(kd): return kd
    for c in ("yf", "nf", "bf", "vol"): kd[c] = pd.to_numeric(kd.get(c, 0), errors="coerce").fillna(0)
    kd["mid"] = (kd.bid + kd.ask) / 2; kd = kd.sort_values(["ticker", "ts"]); g = kd.groupby("ticker")
    for n in (1, 3, 5): kd[f"dmid{n}"] = (kd.mid - g.mid.shift(n)).fillna(0)
    kd["spread"] = kd.ask - kd.bid
    r3 = lambda col: g[col].transform(lambda v: v.rolling(3, min_periods=1).sum())
    kd["kvol"] = np.log1p(r3("vol")); kd["vcum"] = np.log1p(g.vol.cumsum())
    y3, n3 = r3("yf"), r3("nf"); kd["ofi3"] = (y3 - n3) / (y3 + n3 + 1); kd["bigc"] = slog(g.bf.cumsum())
    kd["cl"] = kd.close.map(ts_of); kd["tl"] = (kd.cl - kd.ts) / 60
    return spot_feats(kd) if CRYPTO else kd


# ---------------- crypto: live spot (Coinbase 1-min, a constituent of the CF Benchmarks index Kalshi settles on) ----------------
_SPOT, _SPLOCK, _SPLAST = {}, threading.Lock(), [0.0]


def spot_get(c, a, b):
    """Coinbase 1-min candles [a, b] (≤300 per call) -> {minute_end_ts: close}."""
    with _SPLOCK:
        w = 0.15 - (time.time() - _SPLAST[0])
        if w > 0: time.sleep(w)
        _SPLAST[0] = time.time()
    try:
        r = requests.get(f"https://api.exchange.coinbase.com/products/{SPOT[c]}/candles", timeout=15,
                         params=dict(granularity=60, start=datetime.fromtimestamp(a, timezone.utc).isoformat(),
                                     end=datetime.fromtimestamp(b, timezone.utc).isoformat()))
        if r.status_code in (400, 404): return -1          # product not listed on Coinbase
        if r.status_code != 200: return None
        return {int(x[0]) + 60: float(x[4]) for x in r.json()}
    except (requests.RequestException, ValueError, IndexError, TypeError): return None


_SPOTLOCK = threading.RLock()


def ensure_spot(c, t0, t1):
    with _SPOTLOCK: return _ensure_spot(c, t0, t1)


def _ensure_spot(c, t0, t1):
    """Spot minute closes covering [t0, t1], cached in DATA/spot_<c>.csv.gz; minutes with no trades are kept as gaps."""
    if c not in SPOT: return pd.DataFrame(columns=["ts", "px"])
    if c not in _SPOT:
        d = read_gz(f"{DATA}/spot_{c}.csv.gz", ["ts", "px"]); _SPOT[c] = {int(t): p for t, p in zip(d.ts, d.px)}
    S = _SPOT[c]; a0, b0 = int(t0) // 60 * 60, int(min(t1, time.time() - 5)) // 60 * 60
    miss = [t for t in range(a0, b0 + 60, 60) if t not in S]
    if miss and SPOT.get(c):
        added = False
        for a in range(miss[0], miss[-1] + 60, 300 * 60):
            b = min(a + 299 * 60, miss[-1])
            if all(t in S for t in range(a, b + 60, 60)): continue
            got = spot_get(c, a - 60, b)
            if got == -1: SPOT[c] = None; print(f"spot: {c} not on Coinbase, Kalshi-only features", flush=True); break
            if got is None: continue
            S.update(got); added = True
            for t in range(a, b + 60, 60):
                if t not in S and t < time.time() - 300: S[t] = float("nan")   # no trades that minute (not a fetch gap)
        if added:
            os.makedirs(DATA, exist_ok=True)
            pd.DataFrame(sorted(S.items()), columns=["ts", "px"]).to_csv(f"{DATA}/spot_{c}.csv.gz", index=False, compression="gzip")
    d = pd.DataFrame([(t, S[t]) for t in range(a0 - 2400, b0 + 60, 60) if t in S], columns=["ts", "px"])
    return d


def spot_move(c, ts, n=3):
    """Spot % change over the last n minutes (crypto only; None otherwise)."""
    S = _SPOT.get(c) if CRYPTO else None
    if not S: return None
    t = int(ts) // 60 * 60; a, b = S.get(t - 60 * n), S.get(t)
    return (b / a - 1) if a and b and a == a and b == b else None


def ncdf(z): return 0.5 * (1 + np.vectorize(math.erf)(np.asarray(z, float) / math.sqrt(2)))


def spot_feats(kd):
    """Digital fair value from spot: P(average at close ≥ target) = N(ln(S/K) / (σ·√h)), h = minutes left − 0.5 (60-s
    settlement average). sgap = how far Kalshi's price is from it (log-odds); sr = spot returns in σ units; svz = log σ."""
    if not len(kd): return kd
    kd = kd.copy(); kd["mk_"] = kd.ticker.map(comm_of); parts = []
    for c, g in kd.groupby("mk_"):
        sp = ensure_spot(c, g.ts.min() - 2400, g.ts.max()).dropna().sort_values("ts")
        if len(sp) > 40:
            lr = np.log(sp.px).diff(); sp["sv"] = lr.rolling(30, min_periods=10).std()
            for n in (1, 3, 5): sp[f"r{n}"] = np.log(sp.px).diff(n)
            sp["ts"] = sp.ts.astype("int64"); g = g.assign(ts=g.ts.astype("int64")).sort_values("ts")
            g = pd.merge_asof(g, sp[["ts", "px", "sv", "r1", "r3", "r5"]], on="ts", direction="backward", tolerance=150)
        parts.append(g)
    kd = pd.concat(parts, ignore_index=True)
    for col in ("tl", "mid", "ts", "cl"): kd[col] = pd.to_numeric(kd[col], errors="coerce").astype(float)
    for col in ("px", "sv", "r1", "r3", "r5"):
        if col not in kd: kd[col] = np.nan
    K = pd.to_numeric(kd.strike, errors="coerce"); S = kd.px.astype(float); sv = kd.sv.astype(float).clip(lower=1e-5)
    ok = S.notna() & K.notna() & (K > 0) & kd.sv.notna()
    z = np.log(S / K) / (sv * np.sqrt((kd.tl - 0.5).clip(lower=0.25)))
    fair = pd.Series(np.where(ok, ncdf(z.fillna(0)), np.nan), index=kd.index)
    kd["sgap"] = np.where(ok, (logit(fair.fillna(0.5)) - logit(kd.mid)).clip(-4, 4), 0.0)
    for n in (1, 3, 5): kd[f"sr{n}"] = np.where(ok, (kd[f"r{n}"] / (sv * math.sqrt(n))).clip(-6, 6), 0.0)
    kd["svz"] = np.where(ok, np.log(sv * 1e4), 0.0); kd["sok"] = ok.astype(float)
    kd = kd.rename(columns={"px": "spx", "sv": "ssv"})       # kept for the scalp spike simulation (not model features)
    return kd.drop(columns=["mk_", "r1", "r3", "r5"]).sort_values(["ticker", "ts"]).reset_index(drop=True)


def spike_sim(S, K, sv, tl, up, target, n=4000, seed=None):
    """Simulate the coin's spot price (random walk at its recent 1-min volatility, fat-tailed) every 15 s until the
    close; the side's fair price at each step = N(ln(S/K) / (σ√(t_left-0.5))). Returns (chance the side's price reaches
    `target` before the close, median minutes until it does, chance the side settles a winner)."""
    rng = np.random.default_rng(seed); dt = 0.25; steps = max(int((tl - 0.5) / dt), 1)
    z = rng.standard_t(4, size=(n, steps)) / math.sqrt(2.0)            # t(4) scaled to unit variance: crypto's fat tails
    lp = math.log(S) + np.cumsum(z * sv * math.sqrt(dt), axis=1)
    h = np.maximum(tl - dt * np.arange(1, steps + 1) - 0.5, 0.25)
    fu = ncdf((lp - math.log(K)) / (sv * np.sqrt(h)))
    side = fu if up else 1 - fu; hit = side >= target; anyh = hit.any(1)
    first = np.where(anyh, hit.argmax(1), -1)
    eta = float(np.median(first[anyh] + 1) * dt) if anyh.any() else None
    win = (lp[:, -1] >= math.log(K)) if up else (lp[:, -1] < math.log(K))
    return float(anyh.mean()), eta, float(win.mean())


def kframe(kd, tlmax=12, live=False):
    """1-min Kalshi quotes + flow -> one row per window-minute with 3-12 min left: features, Kalshi mid, outcome.
    live=True (predicting, not training): also the window's opening minutes and near-certain prices."""
    kd = kcols(kd)
    if not len(kd): return kd
    lo, hi = (0.003, 0.997) if live else (0.02, 0.98)
    kd = kd[(kd.tl >= 3) & (kd.tl <= tlmax) & (kd.mid > lo) & (kd.mid < hi)].copy()
    kd["tleft"] = kd.tl / 12; kd["ext"] = (kd.mid - 0.5).abs()
    ss = kd.ts.map(session)
    for s in SESS: kd[f"s_{s}"] = (ss == s).astype(float)
    kd["mkt"] = kd.ticker.map(comm_of)
    for c in COMMS: kd[f"m_{c}"] = (kd.mkt == c).astype(float)
    return kd.replace([np.inf, -np.inf], np.nan).dropna(subset=list(KF) + ["mid"])


LOW, LEV = 0.20, 0.03   # cheap side = ask ≤ 20¢; alert when expected profit ≥ 3¢/contract after fees
WAVE = E("KW_WAVE_TGT", 0.12)   # wave: buy a side at 12-60¢ near its low, cash out +12¢ higher before the close
WAVES_ON = CRYPTO or E("KW_WAVES", 0) == 1
KINDS = {"low": dict(lo=0.02, hi=LOW, tlmin=2, tgt=lambda a: np.minimum(np.maximum(2 * a, a + 0.10), 0.99)),
         "wave": dict(lo=0.12, hi=0.60, tlmin=4, tgt=lambda a: np.minimum(a + WAVE, 0.99))}
LF = ("lask", "dmid1s", "dmid3s", "dmid5s", "spread", "kvol", "vcum", "tleft", "ofi3s", "bigcs") + \
     tuple(f"s_{s}" for s in SESS) + tuple(f"m_{c}" for c in COMMS)


def feev(a): a = np.clip(np.asarray(a, float), 0.01, 0.99); return np.ceil(7 * a * (1 - a) - 1e-9) / 100


def lframe(kd, kind="low"):
    """Cheap contracts (either side ≤ 20¢, 2-13 min left). Target = sell at 2x the entry (at least +10¢).
    hit = that side's bid reached the target later in the window; pnl = buy at ask + fee, sell at target (fee) if hit,
    otherwise hold to settlement."""
    kd = kcols(kd)
    if not len(kd): return kd
    kd = kd.sort_values(["ticker", "ts"]); g = kd.groupby("ticker")
    later_max = lambda v: v.iloc[::-1].cummax().iloc[::-1].shift(-1)
    kd["fyb"] = g.bid.transform(later_max); kd["nb"] = 1 - kd.ask; kd["fnb"] = kd.groupby("ticker").nb.transform(later_max)
    ss = kd.ts.map(session); mk = kd.ticker.map(comm_of); out = []
    for sgn in (1, -1):
        d = kd.assign(side=sgn, lask=kd.ask if sgn > 0 else 1 - kd.bid, fb=kd.fyb if sgn > 0 else kd.fnb,
                      win=(pd.to_numeric(kd.up, errors="coerce") == (1 if sgn > 0 else 0)).astype(float))
        K_ = KINDS[kind]; d = d[(d.tl >= K_["tlmin"]) & (d.tl <= 13) & (d.lask >= K_["lo"]) & (d.lask <= K_["hi"])].copy()
        for n in (1, 3, 5): d[f"dmid{n}s"] = d[f"dmid{n}"] * sgn
        d["ofi3s"], d["bigcs"] = d.ofi3 * sgn, d.bigc * sgn; out.append(d)
    d = pd.concat(out); d["tgt"] = KINDS[kind]["tgt"](d.lask)
    d["hit"] = (d.fb >= d.tgt - 1e-9).astype(float)
    d["cost"] = d.lask + feev(d.lask); d["pnl"] = np.where(d.hit == 1, d.tgt - feev(d.tgt), d.win) - d.cost
    d["tleft"] = d.tl / 12; ss = d.ts.map(session)
    for x in SESS: d[f"s_{x}"] = (ss == x).astype(float)
    d["mkt"] = d.ticker.map(comm_of)
    for c in COMMS: d[f"m_{c}"] = (d.mkt == c).astype(float)
    return d.replace([np.inf, -np.inf], np.nan).dropna(subset=list(LF))


def ltrain(D, w8=None, kind="low"):
    X = D[list(LF)].to_numpy(float); mu, sd = X.mean(0), np.maximum(X.std(0), 1e-4); y = D.hit.to_numpy(float)
    b = float(logit(np.clip(y.mean(), 0.01, 0.99)))
    w = fit_offset(np.clip((X - mu) / sd, -6, 6), y, np.full(len(y), b), w8)
    w0 = round(float(D.win[D.hit == 0].mean()), 4) if kind == "wave" and (D.hit == 0).any() else 0.0  # no wave: chance it still settles your way
    return dict(w0=w0, w=[round(float(v), 5) for v in w], mu=[round(float(v), 6) for v in mu], sd=[round(float(v), 6) for v in sd], b=round(b, 5))


def lp(M, D):
    Z = np.clip((D[list(LF)].to_numpy(float) - np.asarray(M["mu"])) / np.asarray(M["sd"]), -6, 6)
    return sig(M["b"] + Z @ np.asarray(M["w"]))


def lev(M, D):
    """Expected profit per contract: spike to target (sell) or, if not, assume it expires worthless (conservative)."""
    p = lp(M, D); return p, p * (D.tgt.to_numpy() - feev(D.tgt)) + (1 - p) * M.get("w0", 0.0) - D.cost.to_numpy()


def leval(M, D):
    """Betting test on unseen rows: first minute per window-side with expected profit ≥ LEV."""
    if not len(D): return {}
    p, ev = lev(M, D)
    B = D.assign(p=p, ev=ev)[ev >= LEV].sort_values("ts").groupby(["ticker", "side"]).head(1)
    r = dict(rows=int(len(D)), base=round(float(D.hit.mean()), 3), trades=int(len(B)))
    if len(B): r.update(hit=round(float(B.hit.mean()), 3), pred=round(float(B.p.mean()), 3), roi=round(float(B.pnl.sum() / B.cost.sum()), 3),
                        avg_ask=round(float(B.lask.mean()), 3))
    return r


def lproven(W, Mo, n_w=10, n_m=20):
    ok = lambda r, n: bool(r and r.get("trades", 0) >= n and (r.get("roi") or -1) > 0)
    return ok(W, n_w) and ok(Mo, n_m)


def fmt_low(r):
    if not r: return "no data"
    s = f"setups {r['rows']:,}, target reached normally {r['base']:.0%}"
    if r.get("trades"): s += f" · alerts {r['trades']}: hit {r['hit']:.0%} (model said {r['pred']:.0%}), ROI {r['roi']:+.0%} at avg {r['avg_ask'] * 100:.0f}¢"
    return s


def train_low(now, kind="low"):
    """Cheap-spike / wave model: weeks (older 70% → newest 30%) and months (weeks → older months), per market."""
    D = pd.concat([lframe(load_k(m), kind) for m in COMMS], ignore_index=True)
    if not len(D): return {}
    Wk, Mo = D[D.cl >= now - WEEKS_D * 86400], D[D.cl < now - WEEKS_D * 86400]
    wins = Wk.sort_values("cl").ticker.drop_duplicates().tolist(); cut = set(wins[int(len(wins) * 0.7):])
    tr, te = Wk[~Wk.ticker.isin(cut)], Wk[Wk.ticker.isin(cut)]
    Mw, Mwk = ltrain(tr, kind=kind), ltrain(Wk, kind=kind); Mdep = ltrain(D, np.asarray(0.5 ** ((D.cl.max() - D.cl) / (21 * 86400)), float), kind)
    by = lambda M, X: {str(k): leval(M, g) for k, g in X.groupby("mkt")} if len(X) else {}
    L = dict(weeks=dict(test=leval(Mw, te), test_by=by(Mw, te)), months=dict(test=leval(Mwk, Mo), test_by=by(Mwk, Mo)), model=Mdep)
    L["proven"] = {c: lproven(L["weeks"]["test_by"].get(c), L["months"]["test_by"].get(c)) for c in COMMS}
    return L


# ---------------- setup backtest: how often past ≥80% check-in calls with the same setup were right ----------------
# research_intervals.py (28-day walk-forward): 14-day history + 88% gate + ≥5 min left → 92% right, calls on ~61% of
# coin-windows, 95¢ take-profit reached ~72%, worst day ~85%; the table is rebuilt at every retrain (6 h)
SETUP_GATE = E("KW_SETUP_GATE", 0.88)    # send a ⭐ call only if its setup backtests ≥ this
SETUP_DAYS = E("KW_SETUP_DAYS", 14)      # setup history: the last 14 days
CALL_MINLEFT = E("KW_CALL_MINLEFT", 4.5) # no new calls with under ~5 min left (time to buy and take profit)
# 2026-12-14 (user: "I don't need immediate calls … I'd prefer the call came a few min later as opposed to flip at the 10-7
# min mark"): no new ⭐ call while more than CALL_MAXLEFT minutes are left — the window's trend gets digested first.
# research_timing.py (9 days crypto / 7 days commodity, both halves): first call at ≤7 min left cut flips 5.5% → 3.2% (crypto),
# 5.0% → 2.7% (crypto9), 3.4% → 1.3% (commodity); right % same on crypto (83-84%), up on commodity (86.6% → 89.7%); calls cost
# ~1¢ more, so −0.6 to −1.1 pts per $; ~35% fewer crypto calls.
CALL_MAXLEFT = E("KW_CALL_MAXLEFT", 7.0)


def setup_cols(x):
    """Setup buckets: price paid, minutes left, Kalshi 3-min trend, spot 3-min trend, volume influx, spot vs Kalshi."""
    return [("≤85" if x["px"] <= .85 else "85-90" if x["px"] <= .90 else "90-95" if x["px"] <= .95 else "95+"),
            ("9+" if x["tl"] >= 9.5 else "6-9" if x["tl"] >= 5.5 else "3-5"),
            ("K↑" if x["kt"] >= .05 else "K↓" if x["kt"] <= -.05 else "K→"),
            ("S↑" if x["st"] >= 1 else "S↓" if x["st"] <= -1 else "S→"),
            ("vol↑" if x["vz"] >= 1 else "vol↓" if x["vz"] <= -.5 else "vol~"),
            ("ahead" if x["sg"] >= .3 else "behind" if x["sg"] <= -.3 else "even")]


def setup_table():
    """From every stored window: first ≥80% call per window at the check-ins, its setup, right or wrong. Rates are
    shrunk toward the overall average (k=50) so thin setups can't look perfect. Rebuilt at every retrain."""
    D = pd.concat([kframe(load_k(m), 14.6, True) for m in COMMS], ignore_index=True)
    if not len(D): return {}
    for c_ in ("sr3", "sgap"):
        if c_ not in D: D[c_] = 0.0
    D["tlr"] = D.tl.round().astype(int); D["conf"] = np.maximum(D.mid, 1 - D.mid); D["side"] = D.mid >= 0.5
    vs = {m: (float(g.kvol.median()), float(g.kvol.std() or 1.0)) for m, g in D.groupby("mkt")}
    s_ = np.where(D.side, 1, -1)
    D = D.assign(kt=D.dmid3 * s_, st=D.sr3.fillna(0) * s_, sg=D.sgap.fillna(0) * s_,
                 vz=[(v - vs[m][0]) / (vs[m][1] + 1e-9) for v, m in zip(D.kvol, D.mkt)])
    C = D[D.tlr.isin([14, 11, 8, 5, 3]) & (D.conf >= 0.80) & (D.cl >= time.time() - SETUP_DAYS * 86400)]
    C = C.sort_values("tl", ascending=False).groupby("ticker").head(1)
    C = C.assign(px=np.where(C.side, C.ask, 1 - C.bid), won=(C.side == (C.up == 1)).astype(float))
    keys = ["|".join(setup_cols(r)) for r in C[["px", "tl", "kt", "st", "vz", "sg"]].to_dict("records")]
    g = pd.DataFrame(dict(k=keys, won=C.won.to_numpy())).groupby("k").won.agg(["sum", "size"])
    prior = float(C.won.mean())
    return dict(prior=round(prior, 4), n=int(len(C)), vol=vs,
                t={k: [round(float((r["sum"] + prior * 50) / (r["size"] + 50)), 4), int(r["size"])] for k, r in g.iterrows()})


def setup_rate(R, c, p, mid, q, px):
    """(backtest hit rate, past calls with this setup, setup text) for a call right now; None if no table yet."""
    T = (R or {}).get("setups") or {}
    if not T.get("t"): return None
    up = mid >= 0.5; s_ = 1 if up else -1; vm, vsd = (T.get("vol") or {}).get(c, (0.0, 1.0))
    x = dict(px=px, tl=q["tl"], kt=q.get("dmid3", 0.0) * s_, st=(q.get("sr3") or 0.0) * s_, sg=(q.get("sgap") or 0.0) * s_,
             vz=((q.get("kvol") or vm) - vm) / (vsd + 1e-9))
    cols = setup_cols(x); r, n = T["t"].get("|".join(cols), [T["prior"], 0])
    w = int(min(n, max(0, round(r * (n + 50) - T["prior"] * 50))))   # un-shrink: raw wins out of n
    if n < 30: r = min(r, T["prior"] - 0.02)          # too few past calls like it: needs evidence, never passes on the average alone
    return r, n, " ".join(cols[2:]), w


def fit_offset(X, y, off, w8=None, lam=0.02, iters=900):
    """Logistic regression with Kalshi's log-odds as a fixed offset: learns only what Kalshi's price misses."""
    w = np.zeros(X.shape[1]); w8 = np.ones(len(y)) if w8 is None else w8 / w8.mean()
    for _ in range(iters):
        p = sig(off + X @ w); w -= 0.3 * (X.T @ ((p - y) * w8) / len(y) + lam * w)
    return w


def train_on(D, w8=None):
    X = D[list(KF)].to_numpy(float); mu, sd = X.mean(0), np.maximum(X.std(0), 1e-4)  # constant columns stay finite after rounding
    w = fit_offset(np.clip((X - mu) / sd, -6, 6), D.up.to_numpy(float), logit(D.mid), w8)
    return dict(w=[round(float(v), 5) for v in w], mu=[round(float(v), 6) for v in mu], sd=[round(float(v), 6) for v in sd])


def p_of(M, D):
    Z = np.clip((D[list(KF)].to_numpy(float) - np.asarray(M["mu"])) / np.asarray(M["sd"]), -6, 6)
    return sig(logit(D.mid) + Z @ np.asarray(M["w"]))


def evaluate(M, D):
    """Model vs Kalshi on unseen rows + a betting test: first minute per window where the model beats the ask by EDGE
    after fees (ask ≤ 70¢), held to settlement."""
    if not len(D): return {}
    p = p_of(M, D); y = D.up.to_numpy(float); mid = D.mid.to_numpy()
    ll = lambda q: float(-np.mean(y * np.log(np.clip(q, 1e-6, 1)) + (1 - y) * np.log(np.clip(1 - q, 1e-6, 1))))
    up = p >= 0.5; ps = np.where(up, p, 1 - p); ask = np.where(up, D.ask, 1 - D.bid)
    B = pd.DataFrame(dict(ticker=D.ticker.to_numpy(), ts=D.ts.to_numpy(), up=up, y=y, ask=ask, edge=ps - ask - fees(ask)))
    bet = B[(B.edge >= EDGE) & (B.ask <= KMAX) & (B.ask > 0.03)].sort_values("ts").groupby("ticker").head(1)
    won = (bet.up == (bet.y == 1)).astype(float); cost = bet.ask + fees(bet.ask)
    return dict(windows=int(D.ticker.nunique()), rows=int(len(D)), ll_model=round(ll(p), 4), ll_kalshi=round(ll(mid), 4),
                acc_model=round(float((up == (y == 1)).mean()), 3), acc_kalshi=round(float(((mid >= 0.5) == (y == 1)).mean()), 3),
                trades=int(len(bet)), win=round(float(won.mean()), 3) if len(bet) else None,
                roi=round(float((won - cost).sum() / cost.sum()), 3) if len(bet) else None)


def eval_by(M, D, key): return {str(k): evaluate(M, g) for k, g in D.groupby(key)} if len(D) else {}


def proven(W, Mo, n_w=15, n_m=25):
    """Beats Kalshi on BOTH the newest weeks and the older months, with a profitable betting test on each."""
    ok = lambda r, n: bool(r and r.get("trades", 0) >= n and (r.get("roi") or -1) > 0 and r["ll_model"] <= r["ll_kalshi"])
    return ok(W, n_w) and ok(Mo, n_m)


def train(push=True):
    D = pd.concat([kframe(load_k(m)) for m in COMMS], ignore_index=True); old = load_json(f"{DIR}/model.json", {})
    if not len(D): print("train: no data"); return old
    now = time.time(); Wk, Mo = D[D.cl >= now - WEEKS_D * 86400], D[D.cl < now - WEEKS_D * 86400]
    if Wk.ticker.nunique() < 300: print(f"train: only {Wk.ticker.nunique()} recent windows (need 300)"); return old
    wins = Wk.sort_values("cl").ticker.drop_duplicates().tolist(); cut = set(wins[int(len(wins) * 0.7):])
    tr, te = Wk[~Wk.ticker.isin(cut)], Wk[Wk.ticker.isin(cut)]
    Mw, Mwk = train_on(tr), train_on(Wk)                    # weeks-only models (tested on newest weeks / on months)
    miss = set(load_json(f"{DATA}/state.json", {}).get("missed", []))
    w8 = 0.5 ** ((D.cl.max() - D.cl) / (21 * 86400)) * np.where(D.ticker.isin(miss), 1.5, 1.0)
    Mdep = train_on(D, np.asarray(w8, float))               # deployed: everything; recent + live misses weigh more
    flow_cov = float(((D.yf if "yf" in D else 0) + (D.nf if "nf" in D else 0) > 0).mean())
    R = dict(trained=int(now), flow_coverage=round(flow_cov, 3), whale_events=int(len(read_gz(f"{DATA}/c_whales.csv.gz"))),
             weeks=dict(windows=len(wins), test=evaluate(Mw, te), test_by=eval_by(Mw, te, "mkt")),
             months=dict(windows=int(Mo.ticker.nunique()), test=evaluate(Mwk, Mo), test_by=eval_by(Mwk, Mo, "mkt"),
                         by_month=eval_by(Mwk, Mo.assign(mon=pd.to_datetime(Mo.cl, unit="s").dt.strftime("%Y-%m")), "mon")))
    R["proven"] = {c: proven(R["weeks"]["test_by"].get(c), R["months"]["test_by"].get(c)) for c in COMMS}
    try: R["setups"] = setup_table()
    except Exception as e: print("setup table:", e, flush=True); R["setups"] = old.get("setups", {})
    R["model"] = Mdep; R["kf"] = list(KF); R["feats"] = sorted(((KF[i], Mdep["w"][i]) for i in range(len(KF))), key=lambda z: -abs(z[1]))[:5]
    try: R["low"] = train_low(now)
    except Exception as e: print("low-spike model:", e, flush=True); R["low"] = old.get("low", {})
    if WAVES_ON:
        try: R["wave"] = train_low(now, "wave")
        except Exception as e: print("wave model:", e, flush=True); R["wave"] = old.get("wave", {})
    save_json(f"{DIR}/model.json", R); write_report(R); print(summary(R), flush=True)
    if push: notify(f"🧠 {LBL} model retrained", summary(R), 3)
    return R


def fmt_eval(r):
    if not r: return "no data"
    s = f"{r['windows']} windows · right {r['acc_model']:.0%} vs Kalshi {r['acc_kalshi']:.0%} · logloss {r['ll_model']} vs {r['ll_kalshi']}"
    if r.get("trades"): s += f" · edge bets {r['trades']}: won {r['win']:.0%}, ROI {r['roi']:+.0%}"
    return s


def summary(R):
    L = [f"Last 3 weeks (newest 30%, unseen): {fmt_eval(R['weeks']['test'])}",
         f"Past months (unseen, {R['months']['windows']} windows): {fmt_eval(R['months']['test'])}"]
    pv = [c for c, v in R["proven"].items() if v]
    L.append("PROVEN (beats Kalshi in both): " + (", ".join(pv) if pv else "none yet: boards show odds, no edge calls"))
    L.append("Leans on: " + ", ".join(f"{k} {'+' if v > 0 else '−'}" for k, v in R["feats"]))
    lo = R.get("low") or {}
    if lo:
        L.append(f"Cheap-spike alerts · weeks: {fmt_low(lo['weeks']['test'])}")
        L.append(f"Cheap-spike alerts · months: {fmt_low(lo['months']['test'])}")
        pl = [c for c in SHOW if lo.get("proven", {}).get(c)]
        L.append("Cheap-spike PROVEN: " + (", ".join(pl) if pl else "none yet"))
    wv = R.get("wave") or {}
    if wv:
        L.append(f"Wave (buy the low, cash out +{WAVE * 100:.0f}¢) · weeks: {fmt_low(wv['weeks']['test'])}")
        L.append(f"Wave · months: {fmt_low(wv['months']['test'])}")
        pw = [c for c in SHOW if wv.get("proven", {}).get(c)]
        L.append("Wave PROVEN: " + (", ".join(pw) if pw else "none yet"))
    return "\n".join(L)


def write_report(R):
    L = [f"# Kalshi {lbl} 15-min model report", f"Trained {datetime.fromtimestamp(R['trained'], ET):%Y-%m-%d %H:%M} ET", "",
         "Model = Kalshi's own price + what it misses (quote changes, spread, volume, order flow, big-money flow, time left, session, market).",
         "**Weeks** = trained on the older 70% of the last 3 weeks, tested on the newest 30%. **Months** = trained on the 3 weeks, tested on "
         f"older months it never saw. Edge bets buy at the ask + fee when the model beats it by {EDGE * 100:.0f}+ pts (≤70¢), held to settlement.",
         f"Order-flow coverage: {R['flow_coverage']:.0%} of rows · commodity whale events on file: {R['whale_events']}", "",
         "| Market | Weeks test | Months test | Proven |", "|---|---|---|---|"]
    for c in SHOW:
        L.append(f"| {c} | {fmt_eval(R['weeks']['test_by'].get(c))} | {fmt_eval(R['months']['test_by'].get(c))} | {'✅' if R['proven'][c] else '—'} |")
    L += ["", f"**All weeks:** {fmt_eval(R['weeks']['test'])}", "", f"**All months:** {fmt_eval(R['months']['test'])}", "", "| Month | Result |", "|---|---|"]
    L += [f"| {k} | {fmt_eval(v)} |" for k, v in sorted(R["months"]["by_month"].items())]
    L += ["", "Strongest signals: " + ", ".join(f"`{k}` {v:+.3f}" for k, v in R["feats"])]
    lo = R.get("low") or {}
    if lo:
        L += ["", "## Cheap-spike alerts", f"Contracts at {LOW * 100:.0f}¢ or less, 2-13 min left. Buy at the ask + fee, sell at 2x (at least +10¢) "
              "if the bid gets there before the close, otherwise hold to settlement. Alert when expected profit ≥ "
              f"{LEV * 100:.0f}¢ per contract.", "", "| Market | Weeks test | Months test | Proven |", "|---|---|---|---|"]
        for c in SHOW:
            L.append(f"| {c} | {fmt_low(lo['weeks']['test_by'].get(c))} | {fmt_low(lo['months']['test_by'].get(c))} | {'✅' if lo['proven'].get(c) else '—'} |")
        L += ["", f"**All weeks:** {fmt_low(lo['weeks']['test'])}", "", f"**All months:** {fmt_low(lo['months']['test'])}"]
    wv = R.get("wave") or {}
    if wv:
        L += ["", "## Wave alerts (buy near the low, cash out before the close)", f"Either side at 12-60¢ with 4-13 min left. Buy at the ask + fee, "
              f"sell when the bid is {WAVE * 100:.0f}¢ higher, otherwise hold to settlement. Alert when expected profit ≥ {LEV * 100:.0f}¢.", "",
              "| Market | Weeks test | Months test | Proven |", "|---|---|---|---|"]
        for c in SHOW:
            L.append(f"| {c} | {fmt_low(wv['weeks']['test_by'].get(c))} | {fmt_low(wv['months']['test_by'].get(c))} | {'✅' if wv['proven'].get(c) else '—'} |")
    os.makedirs(DIR, exist_ok=True); open(f"{DIR}/report.md", "w").write("\n".join(L) + "\n")


# ---------------- live: whales, spikes, flow ----------------
class Meta:
    def __init__(self): self.m = load_json(f"{DATA}/meta.json", {}); self.se = {}; self.bad = set()

    def get(self, tk):
        if tk in self.m: return self.m[tk]
        if tk in self.bad: return None
        mk = get(f"/markets/{tk}").get("market")
        if not mk: self.bad.add(tk); return None
        s = tk.split("-")[0]
        if s not in self.se: self.se[s] = get(f"/series/{s}").get("series") or {}
        st = (mk.get("strike_type") or "").lower(); title = mk.get("title") or tk; sub = mk.get("yes_sub_title") or ""
        if sub and sub.lower() not in title.lower(): title = f"{title} [{sub}]"
        d = 1 if (s.upper().endswith("15M") or st.startswith("greater")) else (-1 if st.startswith("less") else 0)  # is YES bullish?
        e = mk.get("event_ticker", "")
        self.m[tk] = dict(title=title[:90], comm=comm_of(tk), dir=d, close=ts_of(mk["close_time"]) if mk.get("close_time") else 0,
                          link=f"{WEB}/{s.lower()}/{slug(self.se[s]['title'])}/{e.lower()}" if self.se[s].get("title") else f"{WEB}/{s.lower()}")
        return self.m[tk]

    def save(self):
        now = time.time(); self.m = {k: v for k, v in self.m.items() if v and (not v["close"] or v["close"] > now - 3 * 86400)}
        save_json(f"{DATA}/meta.json", self.m)


class Tk:
    __slots__ = ("mids", "bid", "bid_t", "ask", "ask_t", "last", "cl", "tr", "spike_t")
    def __init__(self): self.mids, self.tr = deque(), deque(); self.bid = self.ask = self.last = None; self.bid_t = self.ask_t = 0; self.cl = {}; self.spike_t = 0
    def fresh(self, t): return self.bid is not None and self.ask is not None and t - self.bid_t < 600 and t - self.ask_t < 600 and self.ask >= self.bid
    def mid(self, t): return (self.bid + self.ask) / 2 if self.fresh(t) else self.last
    def mid_at(self, t):
        for ts, m in reversed(self.mids):
            if ts <= t: return m
        return self.mids[0][1] if self.mids else None


class Live:
    def __init__(self, meta, st):
        self.meta, self.T = meta, defaultdict(Tk)
        if st.get("whale_v", 1) != WHALE_V:          # whale rule changed: drop flow/whales tallied under the old one
            st = {k: v for k, v in st.items() if k not in ("flow", "unw", "recent", "pend_w", "wstats")}
            if os.path.exists(f"{DATA}/c_whales.csv.gz") and CRYPTO: os.remove(f"{DATA}/c_whales.csv.gz")
        self.flow = st.get("flow", {})            # comm -> {hour: bullish $ (YES on up/above markets, NO on below)}
        self.unw = st.get("unw", {})              # comm -> [whales, opposite whales after (likely cash-outs), minutes, gain]
        self.recent = st.get("recent", {})        # ticker -> whales of last 3h
        self.pend_w = st.get("pend_w", [])        # whales awaiting 15m/60m grading
        self.wstats = whale_stats() or st.get("wstats", {})  # comm -> [n, sum r15, sum r60] from all whale history
        self.calls = st.get("calls", [])          # edge calls (graded at settlement)
        self.snaps = st.get("snaps", {})          # 15-min ticker -> checkpoint predictions
        self.missed = st.get("missed", []); self.rows = []
        self.wl = [w for w in st.get("wl", []) if len(w) > 4 and w[1] in COMMS]  # graded board leans: [t1, comm, lean right, kalshi right, bet?, bet won]
        self.res_pend = st.get("res_pend", {})    # window close -> graded rows waiting to be sent together
        self.shown = st.get("shown", {})          # ticker -> exactly what the board showed (graded at settlement)
        self.scalps = st.get("scalps", [])        # scalp alerts: entry, best price traded since, outcome at the close
        self.bnc = st.get("bnc", [])              # 🎯 deep-bounce picks (crypto): held to the close, graded at settlement
        self.locks = st.get("locks", [])          # 🔐 later-half locks (crypto): held to the close, graded at settlement
        self.swing = st.get("swing", [])          # 🚀 swing trial (silent): cheap side the swing model liked, graded, never pushed
        self.penny = st.get("penny", [])          # 🪙 1¢ sides (watch only): best price reached before the close, graded
        self.pat = st.get("pat", [])              # ⏰ time-pattern picks: graded at settlement, tallied separately
        self.lw = st.get("lw", [])                # lean record per window: [t1, market, right] (right only if EVERY lean shown was right)
        self.scalpc = st.get("scalpc", [])        # 💸 scalp CALLS shown to the user (graded: did it pop +10¢ within 5 min)
        self.waves = st.get("waves", [])          # wave alerts: buy pushed, waiting for the cash-out / settlement
        self.stats = st.get("stats", dict(trades=0, whales=0, vol=0.0)); self.quiet = 0; self.cool = {}; self.sent_h = defaultdict(int)

    def ingest(self, ts, tk, sd, yp, n, usd, alert=True):
        self.stats["trades"] += 1; k = self.T[tk]; m0 = k.mid(ts)
        if sd > 0: k.ask, k.ask_t = yp, ts
        else: k.bid, k.bid_t = yp, ts
        k.last = yp; m = k.mid(ts); k.mids.append((ts, m)); k.tr.append((ts, sd, usd))
        while len(k.mids) > 1 and k.mids[1][0] < ts - 3900: k.mids.popleft()
        while k.tr and k.tr[0][0] < ts - 300: k.tr.popleft()
        c = k.cl.get(sd)
        if c and ts - c[1] <= CLUSTER_GAP and ts - c[0] <= CLUSTER_SPAN: c[1] = ts; c[2] += usd; c[3] += 1; c[4] += n
        else:
            if c: self.close_whale(tk, sd, c, alert)
            k.cl[sd] = [ts, ts, usd, 1, n, m0 if m0 is not None else m]
        thr = 0.15 if tk.split("-")[0].upper().endswith("15M") else 0.05
        if alert and ts - k.spike_t > 900 and k.fresh(ts):
            a = k.mid_at(ts - 120)
            if a is not None and abs(m - a) >= thr and sum(x[2] for x in k.tr if x[0] >= ts - 120) >= 200:
                k.spike_t = ts; self.spike(tk, k, ts, a, m)

    def tick(self, now, alert=True):
        for tk, k in list(self.T.items()):
            for sd, c in list(k.cl.items()):
                if now - c[1] > CLUSTER_GAP: self.close_whale(tk, sd, c, alert); k.cl.pop(sd)
            if not k.cl and k.mids and k.mids[-1][0] < now - 7200: self.T.pop(tk)
        keep = []
        for e in self.pend_w:  # grade whales: price 15m / 60m later from their side's view
            if now < e["t"] + 3600: keep.append(e); continue
            k = self.T.get(e["tk"]); f = lambda t: (k.mid_at(t) if k and k.mids else None) or e["m1"]
            s = (lambda x: x) if e["sd"] > 0 else (lambda x: 1 - x)
            r15, r60 = s(f(e["t"] + 900)) - e["px"], s(f(e["t"] + 3600)) - e["px"]
            w = self.wstats.setdefault(e["comm"], [0, 0.0, 0.0]); w[0] += 1; w[1] += r15; w[2] += r60
            self.rows.append(dict(t=e["t"], tk=e["tk"], sd=e["sd"], usd=e.get("usd", 0), px=e["px"], r15=round(r15, 4), r60=round(r60, 4)))
        self.pend_w = keep

    def flush(self):
        if not self.rows: return
        p = f"{DATA}/c_whales.csv.gz"; os.makedirs(DATA, exist_ok=True)
        pd.DataFrame(self.rows).to_csv(p, mode="ab", index=False, header=not os.path.exists(p), compression="gzip"); self.rows = []

    def close_whale(self, tk, sd, c, alert):
        t0, t1, usd, nprints, cnt, m_before = c
        if usd < MIN_WHALE or t0 <= self.quiet: return
        meta = self.meta.get(tk) or {}; comm = meta.get("comm") or comm_of(tk); px = usd / max(cnt, 1e-9); k = self.T[tk]
        self.stats["whales"] += 1; self.stats["vol"] += usd
        bull = sd * meta.get("dir", 0)
        if bull: f = self.flow.setdefault(comm, {}); h = str(int(t1 // 3600)); f[h] = f.get(h, 0) + bull * usd
        u = self.unw.setdefault(comm, [0, 0, 0.0, 0.0]); u[0] += 1
        for w in self.recent.get(tk, []):
            if w[1] == -sd and len(w) == 4 and usd >= 0.5 * w[2]: u[1] += 1; u[2] += (t0 - w[0]) / 60; u[3] += (1 - px) - w[3]; w.append(1)
        self.recent.setdefault(tk, []).append([t0, sd, usd, px])
        self.pend_w.append(dict(t=t0, tk=tk, comm=comm, sd=sd, usd=round(usd, 2), px=px, m1=k.mid(t1)))
        print(f"WHALE {money(usd):>8} {'YES' if sd > 0 else 'NO '} @{cents(px):>4} x{nprints:<3} {meta.get('title', tk)[:70]}", flush=True)
        if not alert or usd < ALERT_WHALE or not is15(tk, comm) or not on("whales", comm): return
        # which window, and is there time to act? (2026-12-03: whale pushes landed as the window closed, with no window named)
        wc = meta.get("close") or 0; tl_now = (wc - time.time()) / 60 if wc else None
        if tl_now is not None and tl_now < 1.5:
            print(f"   whale on {tk} not pushed: {max(tl_now, 0):.1f} min left in its window", flush=True); return
        if not self.allow("whale", tk, 600, 6): return
        cur = _CUR.get(comm); nxt = bool(cur and cur != tk and wc > ((self.meta.get(cur) or {}).get("close") or 0))
        when = (f"NEXT window ({et(wc - 900)}–{et(wc)})" if nxt else f"{et(wc)} window · {tl_now:.0f} min left") if wc else "this window"
        side = "YES" if sd > 0 else "NO"; d_ = "UP" if bull > 0 else "DOWN" if bull < 0 else side
        tg = re.search(r"Target Price:\s*([^\]]+)", meta.get("title") or ""); tg = tg.group(1).strip() if tg else None
        ends = (f"ends {'above' if bull > 0 else 'below'} {tg}" if tg and bull else f"goes {d_}")
        L = [f"Someone bet {money(usd)} that {comm} {ends} this window (paid {cents(px)} a contract · {nprints} trades)"]
        pre = ((k.mid_at(t0 - 1) or m_before) - (k.mid_at(t0 - 600) or m_before)) * sd * 100
        if abs(pre) >= 3: L.append(f"They're {'chasing: the price already moved' if pre > 0 else 'betting against the move: the price went'} "
                                   f"{abs(pre):.0f}¢ {'their way' if pre > 0 else 'the other way'} in the last 10 min")
        tl = ((meta.get("close") or 0) - t1) / 60 if meta.get("close") else 7.0
        mid_now = k.mid(t1) if hasattr(k, "mid") else None; pnow = (mid_now if sd > 0 else 1 - mid_now) if mid_now is not None else px
        we = whale_edge(comm, px, tl)
        if we:
            wn, n_, ap, lab = we; wr = wn / n_; shr = n_ / (n_ + 200); edge = (wr - ap) * shr; est = min(max(pnow + edge, 0.01), 0.99)
            L.append(f"📊 Past {comm} whales buying {lab}: their side won {wr:.0%} vs {ap:.0%} priced ({n_:,} whales)")
            L.append(f"👉 ~{est:.0%} chance {comm} ends {d_} (Kalshi now {pnow:.0%}) · "
                     + (f"whales like this beat the price by {edge * 100:+.0f} pts: lean with them only if the ⭐ call agrees" if edge >= 0.03 else
                        f"whales like this did worse than the price ({edge * 100:+.0f} pts): don't copy" if edge <= -0.03 else
                        "no real edge: they win about as often as the price says, so bet the ⭐ calls"))
        else: L.append(f"📊 Not enough settled {comm} whales at this price yet to rate this one · bet the ⭐ calls")
        L.append(f"Whale money on {comm}: " + self.flow_txt(comm, plain=True))
        sh = (getattr(self, "shown", None) or {}).get(tk) or {}; f_ = sh.get("first"); rel = ""
        if f_ and bull:
            same = f_["up"] == (bull > 0); rel = f" · {'backs' if same else 'AGAINST'} your ⭐ {comm} {'UP' if f_['up'] else 'DOWN'}"
            L.append(f"⭐ This window's call is {'UP' if f_['up'] else 'DOWN'}: the whale is betting {'the same way (the call now shows 🐋)' if same else 'AGAINST it'}")
        L.insert(0, f"⏱ {when}")
        notify(f"🐋 {money(usd)} on {comm} {d_} · {cents(px)} · {when}{rel}", "\n".join(L), 4 if usd >= 4 * ALERT_WHALE or rel else 3, meta.get("link"))

    def spike(self, tk, k, ts, a, m):
        meta = self.meta.get(tk) or {}; comm = meta.get("comm") or comm_of(tk)
        if not is15(tk, comm) or not on("spikes", comm) or not self.allow("spike", tk, 900, 4): return
        bull = (1 if m > a else -1) * meta.get("dir", 0)
        notify(f"⚡ {comm} spike {'UP ' if bull > 0 else 'DOWN ' if bull < 0 else ''}{abs(m - a) * 100:.0f}¢",
               f"{label15(meta, tk)}\nYES {cents(a)} → {cents(m)} in 2m · {money(sum(x[2] for x in k.tr if x[0] >= ts - 120))} traded\nWhale flow: {self.flow_txt(comm)}",
               4, meta.get("link"))

    def allow(self, kind, tk, cool, cap):
        hr = int(time.time() // 3600)
        if time.time() - self.cool.get((kind, tk), 0) < cool or self.sent_h[(kind, hr)] >= cap: return False
        self.cool[(kind, tk)] = time.time(); self.sent_h[(kind, hr)] += 1; return True

    def flow_txt(self, comm, plain=False):
        h = int(time.time() // 3600); f = self.flow.get(comm, {})
        f1 = sum(v for k, v in f.items() if int(k) >= h); f24 = sum(v for k, v in f.items() if int(k) > h - 24)
        if plain:   # 'net $81,827 more on DOWN over 24 h'
            pt = lambda x, w: f"{money(abs(x))} more on {'UP' if x > 0 else 'DOWN'} {w}" if x else f"even {w}"
            return f"{pt(f1, 'this hour')} · {pt(f24, 'over 24 h')}"
        tag = lambda x: f"{'+' if x >= 0 else '−'}{money(abs(x))}{' bullish' if x > 0 else ' bearish' if x < 0 else ''}"
        return f"{tag(f1)} this hour · {tag(f24)} 24h"

    def state(self):
        h = int(time.time() // 3600) - 24
        self.flow = {c: {k: v for k, v in f.items() if int(k) > h} for c, f in self.flow.items()}
        self.recent = {t: [w for w in ws if w[0] > time.time() - 10800] for t, ws in self.recent.items() if ws}
        self.calls = [c for c in self.calls if c.get("won") is None or c["t"] > time.time() - 14 * 86400]
        return dict(whale_v=WHALE_V, score_day=getattr(self, "score_day", None), flow=self.flow, unw=self.unw, recent=self.recent, pend_w=self.pend_w, wstats=self.wstats, calls=self.calls,
                    snaps=self.snaps, missed=self.missed[-500:], stats=self.stats, last_ts=self.quiet,
                    wl=[w for w in self.wl if w[0] > time.time() - 7 * 86400], res_pend=self.res_pend,
                    shown={k: v for k, v in self.shown.items() if v["t1"] > time.time() - 7200},
                    waves=[w for w in self.waves if w["t1"] > time.time() - 3 * 86400],
                    scalps=[x for x in self.scalps if x["t1"] > time.time() - 3 * 86400],
                    scalpc=[x for x in self.scalpc if x["t1"] > time.time() - 7 * 86400],
                    lw=[x for x in self.lw if x[0] > time.time() - 7 * 86400],
                    pat=[x for x in self.pat if x["t1"] > time.time() - 7 * 86400],
                    bnc=[x for x in self.bnc if x["t1"] > time.time() - 7 * 86400],
                    locks=[x for x in self.locks if x["t1"] > time.time() - 7 * 86400],
                    penny=[x for x in self.penny if x["t1"] > time.time() - 7 * 86400],
                    swing=[x for x in getattr(self, "swing", []) if x["t1"] > time.time() - 7 * 86400])


# ---------------- live: 15-min predictions ----------------
def open_window(c):
    ms = get("/markets", series_ticker=K15[c], status="open", limit=5).get("markets") or []
    ms = [m for m in ms if m.get("floor_strike") is not None and ts_of(m["close_time"]) > time.time() + 30]  # a window that just closed can still list as open
    return min(ms, key=lambda m: m["close_time"]) if ms else None


_ROWS = {}


def low_live(R, c, kind="low"):
    """Best setup of this kind in the window right now -> (side, ask, target, p_hit, base, ev, ok)."""
    M = (R.get(kind) or {}).get("model"); rows = _ROWS.get(c)
    if not M or not rows: return None
    D = lframe(pd.DataFrame(rows, columns=KCOLS), kind)
    if not len(D): return None
    D = D[D.ts == D.ts.max()]
    if not len(D): return None
    p, ev = lev(M, D); i = int(np.argmax(ev)); r = D.iloc[i]
    base = ((R[kind]["weeks"]["test_by"].get(c) or {}).get("base")) or float(sig(M["b"]))
    return dict(side="YES (UP)" if r.side > 0 else "NO (DOWN)", up=bool(r.side > 0), ask=float(r.lask), tgt=float(r.tgt), p=float(p[i]),
                base=float(base), ev=float(ev[i]), tl=float(r.tl), ok=bool(ev[i] >= LEV))


def live_pred(R, c, w):
    """Latest complete minute of this window -> (p_up, mid, quote) using the exact training feature code."""
    now = time.time(); rows = [r for r in window_rows(c, {**w, "result": ""}, upto=now) if r["ts"] <= now]
    _ROWS[c] = rows
    D = kframe(pd.DataFrame(rows, columns=KCOLS), *((14.6, True) if COMPACT else ())) if rows else []
    if not len(D): return None
    r = D.iloc[[-1]]; p = float(p_of(R["model"], r)[0]) if R.get("model") else float(r.mid.iloc[0])
    return p, float(r.mid.iloc[0]), dict(bid=float(r.bid.iloc[0]), ask=float(r.ask.iloc[0]), tl=float(r.tl.iloc[0]), t1=ts_of(w["close_time"]),
                                                  dmid3=float(r.dmid3.iloc[0]), dmid1=float(r.dmid1.iloc[0]), dmid5=float(r.dmid5.iloc[0]), spot3=spot_move(c, float(r.ts.iloc[0])),
                                                  sr1=float(r.sr1.iloc[0]) if "sr1" in r else None, sr5=float(r.sr5.iloc[0]) if "sr5" in r else None,
                                                  svz=float(r.svz.iloc[0]) if "svz" in r else None,
                                                  sgap=float(r.sgap.iloc[0]) if "sgap" in r and float(r.sok.iloc[0]) > 0 else None,
                                                  sr3=float(r.sr3.iloc[0]) if "sr3" in r else None, kvol=float(r.kvol.iloc[0]),
                                                  spx=float(r.spx.iloc[0]) if "spx" in r and r.spx.notna().iloc[0] else None,
                                                  ssv=float(r.ssv.iloc[0]) if "ssv" in r and r.ssv.notna().iloc[0] else None,
                                                  strike=float(pd.to_numeric(r.strike, errors="coerce").iloc[0]),
                                                  churn=float(D.dmid1.abs().tail(3).sum()) if "dmid1" in D else 0.0,
                                                  ofi3=float(r.ofi3.iloc[0]) if "ofi3" in r else 0.0, bigc=float(r.bigc.iloc[0]) if "bigc" in r else 0.0)


def kmoney(x):
    a = abs(x); return ("−" if x < 0 else "+") + (f"${a / 1e6:.1f}M" if a >= 1e6 else f"${a / 1e3:.0f}k" if a >= 1e3 else f"${a:.0f}")


def flow_h(L_, c):
    f = L_.flow.get(c, {}); h = int(time.time() // 3600); v = sum(x for k, x in f.items() if int(k) >= h)
    return f"whales {kmoney(v)}/h" + (" 🐂" if v > 0 else " 🐻" if v < 0 else "")


def trend_txt(q, d_up):
    """Kalshi odds move (and spot move for crypto) over the last 3 min, read toward UP."""
    k = q.get("dmid3", 0.0) * 100; d = "UP" if d_up else "DOWN"
    t = "trend → flat" if abs(k) < 2 else f"trend {'↑' if k > 0 else '↓'} K {'toward' if (k > 0) == d_up else 'against'} {d} {abs(k):.0f} pts/3m"
    if q.get("spot3") is not None: t += f" · spot {q['spot3'] * 100:+.2f}%/3m"
    if abs(k) >= 8: t += " ⚡fast"
    return t


TIERS = E("KW_TIERS", 1) == 1   # both scanners (commodity backtest: ≥80% first call right 88.6%, every market 88-89%); grade leans by how sure they are (backtest: ≥80% sure → right ~87%, <65% → ~55-65%)
STRONG, TOSS = 0.80, 0.65


def tier_tag(ps, d):
    """Board label for a NO BET lean: ⭐ STRONG (≥80% sure), plain lean, or toss-up (<65%)."""
    if not TIERS: return f"(leans {d})"
    return f"· ⭐ STRONG {d}" if ps >= STRONG else f"(leans {d})" if ps >= TOSS else f"· toss-up (leans {d})"


def tiers_txt(w):
    """Strong leans and toss-ups graded separately (entries carry the board's confidence at index 7)."""
    if not TIERS: return ""
    g = [x for x in w if len(x) > 7 and x[7] is not None]
    st, ts = [x for x in g if x[7] >= STRONG], [x for x in g if x[7] < TOSS]
    f = lambda a: f"{sum(x[2] for x in a)}-{len(a) - sum(x[2] for x in a)} ({sum(x[2] for x in a) / len(a):.0%})" if a else "none yet"
    return f"⭐ Strong leans (≥{STRONG:.0%}): {f(st)} · toss-ups (<{TOSS:.0%}): {f(ts)}" if g else ""


def scorecard(L_):
    """Model vs Kalshi on every graded board lean today (ET), per market in Kalshi's order, plus bets."""
    since = datetime.now(ET).replace(hour=0, minute=0, second=0, microsecond=0).timestamp()
    w = [x for x in L_.wl if x[0] > since]
    if not w: return ["📊 Scorecard today: no settled windows yet"]
    per = []
    for c in SHOW:
        g = [x for x in w if x[1] == c]
        if g: m, k = sum(x[2] for x in g), sum(x[3] for x in g); per.append(f"{c} {m}-{len(g) - m} (K {k}-{len(g) - k})")
    m, k = sum(x[2] for x in w), sum(x[3] for x in w)
    out = ["━━━━━━━━━━", f"📊 Scorecard today · model vs Kalshi (K)",
           f"All: model {m}-{len(w) - m} ({m / len(w):.0%}) · K {k}-{len(w) - k} ({k / len(w):.0%}) · 🟢 bets {bets_txt(L_)}"]
    out += [" · ".join(per[i:i + 3]) for i in range(0, len(per), 3)]
    if (tt := tiers_txt(w)): out.append(tt)
    if (u := u9_txt(L_)): out.append(f"9-min updates: {u}")
    wv = [x for x in L_.waves if x["t"] > since and not x.get("open")]
    if wv:
        pnl = sum(x["exit"] - x["entry"] - fee(min(max(x["entry"], .01), .99)) - (fee(min(max(x["exit"], .01), .99)) if x["hit"] else 0) for x in wv)
        out.append(f"🌊 Waves: {sum(x['hit'] for x in wv)} cashed out / {len(wv)} · {pnl * 100:+.0f}¢ per contract total after fees")
    return out


# ---------------- compact pushes (quick to read: did the last window hit, today's W-L, this window's picks) ----------------
COMPACT = E("KW_COMPACT", 1) == 1


def _today():
    return datetime.now(ET).replace(hour=0, minute=0, second=0, microsecond=0).timestamp()


FIRST_ONLY = E("KW_FIRST_ONLY", 1) == 1   # grade only the first (locked) call; later flips never count
SELECT = TIERS   # crypto: only ≥80%-sure picks are calls (backtest ~87% at the open, ~92% at the final); the rest show as "no call"


def call_wl(x):
    """A graded window's call: its FIRST ≥80% call (right?); None = no call. Older entries: final, else opening call."""
    if SELECT and FIRST_ONLY: return x[10] if len(x) > 12 and x[12] == 3 else None   # only locked-rule calls count
    if len(x) > 9 and x[9] is not None and x[9] >= STRONG and x[8] is not None: return x[8]
    if len(x) > 10: return x[10]
    if len(x) > 9 and x[9] is not None and x[9] >= STRONG and x[8] is not None: return x[8]
    if len(x) > 7 and x[7] is not None and x[7] >= STRONG: return x[2]
    return None


def call_r(r):
    """Same for a results row: (right?, minutes left when the first call was made) or None."""
    if SELECT and FIRST_ONLY: return (int(r["first"]["up"] == bool(r["up"])), r["first"]["tl"]) if r.get("v") == 3 and "first" in r else None
    if SELECT and "p5" in r and max(r["p5"], 1 - r["p5"]) >= STRONG: return int((r["p5"] >= 0.5) == bool(r["up"])), "final"
    if SELECT and "first" in r: return int(r["first"]["up"] == bool(r["up"])), r["first"]["tl"]
    if SELECT and "p" in r and "first" not in r and r.get("v", 0) >= 2: return None
    if "p5" in r and max(r["p5"], 1 - r["p5"]) >= STRONG: return int((r["p5"] >= 0.5) == bool(r["up"])), "final"
    if max(r["p"], 1 - r["p"]) >= STRONG: return int((r["p"] >= 0.5) == bool(r["up"])), "open"
    return None


CALL_T = E("KW_CALL_T", 0.80)   # a ⭐ call needs ≥80% at a check-in (backtest: first call right ~88%, earlier and cheaper than 85%×2 min)
# ⭐ self-tuning call bar (2026-12-05, user: "keep track of what % the call was at and if it was right or wrong … slowly
# work down the percent you're able to call at"). Every minute the bot logs what the call rule sees (model %, Kalshi mid,
# bid/ask) and every call logs the % it was made at and whether it was right. After each close the rule is replayed on
# the last 21 days at bars 70-80%: the bar steps DOWN 2 points (at most once a day) only when the lower bar would have won
# more often than its price after fees AND made money in BOTH the older and newer half of those days, with ≥60 calls in
# each half and ≥75% right. It steps back UP at once when the current bar loses money on the newer half or live calls.
ADAPT = True                                   # log every call's % + result and every minute's reading (all profiles)
TUNE = E("KW_ADAPT_T", 1 if CRYPTO else 0) == 1   # the self-tuning bar itself: crypto only
CALL_T0, CALL_TMIN, CALL_TSTEP = CALL_T, E("KW_CALL_TMIN", 0.70), 0.02
MIN_COLS = ("t1", "c", "tl", "p", "mid", "bid", "ask", "up")                              # minute_log.csv.gz (never change)
CALL2_COLS = ("t1", "c", "up", "won", "ps", "ms", "px", "said", "tl", "bar")               # calls2_log.csv.gz (never change)
_CT = {"t": 0, "rep": ""}


def bar_replay(M, T):
    """First minute per window the rule fires at bar T → DataFrame(won, cost, day)."""
    up = M.p >= 0.5; ps = np.where(up, M.p, 1 - M.p); ms = np.where(up, M["mid"], 1 - M["mid"]); px = np.where(up, M.ask, 1 - M.bid)
    ok = (ps >= T) & (ms >= T) & ((M["mid"] >= 0.5) == up) & (M.tl >= CALL_MINLEFT) & (M.tl <= CALL_MAXLEFT + 0.05) & (px <= CALL_MAXP)
    x = M.assign(won=(up == (M.up == 1)).astype(float), cost=px + feev(px))[ok].sort_values(["t1", "tl"], ascending=[True, False])
    return x.groupby(["t1", "c"]).head(1)


def callt_adapt(force=False):
    global CALL_T
    if not ADAPT: return
    now = time.time()
    if not force and now - _CT["t"] < 600: return
    _CT["t"] = now
    try: call_guard(now)
    except Exception as e: print("call_guard:", e, flush=True)
    if not TUNE: return
    st = load_json(f"{DATA}/callt.json", {"T": CALL_T0, "t": 0, "hist": []})
    CALL_T = float(np.clip(st.get("T", CALL_T0), CALL_TMIN, CALL_T0))
    M = read_gz(f"{DATA}/minute_log.csv.gz", list(MIN_COLS))
    if not len(M): return
    for k in MIN_COLS[2:]: M[k] = pd.to_numeric(M[k], errors="coerce")
    M["t1"] = pd.to_numeric(M.t1, errors="coerce"); M = M.dropna()
    M = M[M.t1 > now - 21 * 86400]; days = np.sort(M.t1.floordiv(86400).unique())
    if len(days) < 6: _CT["rep"] = f"⭐ call bar {CALL_T:.0%} · self-tuning needs 6+ days of minute logs (have {len(days)})"; return
    cut = days[len(days) // 2]; out = {}
    for T in np.round(np.arange(CALL_T0, CALL_TMIN - 1e-9, -CALL_TSTEP), 2):
        x = bar_replay(M, T); a, b = x[x.t1.floordiv(86400) < cut], x[x.t1.floordiv(86400) >= cut]
        sc = lambda y: (len(y), float(y.won.mean()) if len(y) else 0.0, float(y.cost.mean()) if len(y) else 1.0,
                        float((y.won - y.cost).sum() / y.cost.sum()) if len(y) else -1.0)
        out[T] = (sc(a), sc(b))
    good = lambda T: all(n >= 60 and w > c_ and pl > 0 and w >= 0.75 for n, w, c_, pl in out[T])
    tgt = CALL_T0
    for T in sorted(out, reverse=True):          # walk down from the base bar; stop at the first bar that fails
        if not good(T): break
        tgt = T
    live = read_gz(f"{DATA}/calls2_log.csv.gz", list(CALL2_COLS))
    lv = None
    if len(live):
        for k in ("t1", "won", "px", "bar"): live[k] = pd.to_numeric(live[k], errors="coerce")
        lv = live[(live.t1 > now - 7 * 86400) & (live.bar <= CALL_T + 1e-9)].dropna(subset=["won", "px"])
    cur = round(CALL_T, 2); nb = out.get(cur, (None, (0, 0, 1, -1)))[1]
    live_bad = lv is not None and len(lv) >= 30 and float((lv.won - lv.px - feev(lv.px)).sum() / (lv.px + feev(lv.px)).sum()) < -0.02
    new = cur
    if cur < CALL_T0 and ((nb[0] >= 40 and nb[3] < 0) or live_bad): new = round(cur + CALL_TSTEP, 2)     # failing: step back up now
    elif tgt < cur and now - st.get("t", 0) >= 20 * 3600: new = round(cur - CALL_TSTEP, 2)            # evidence: one step down a day
    (a_, b_) = out.get(new, out[CALL_T0])
    _CT["rep"] = (f"⭐ call bar {new:.0%} (lowest the last 21 days support: {tgt:.0%}) · replay at {new:.0%}: "
                  f"older {a_[1]:.0%} right vs {a_[2] * 100:.0f}¢ ({a_[3]:+.1%}/$, n {a_[0]}) · newer {b_[1]:.0%} vs {b_[2] * 100:.0f}¢ ({b_[3]:+.1%}/$, n {b_[0]})")
    if new != cur:
        st["hist"] = (st.get("hist") or [])[-50:] + [dict(t=int(now), frm=cur, to=new, why="up: losing" if new > cur else "down: evidence")]
        st.update(T=new, t=now); save_json(f"{DATA}/callt.json", st); CALL_T = new
        notify(f"⭐ Call bar {'lowered' if new < cur else 'raised'} to {new:.0%} (was {cur:.0%})",
               ("Calls will now come earlier and cheaper: " if new < cur else "Recent calls at the lower bar lost money, so calls wait for a surer price again: ")
               + _CT["rep"] + "\nChecked again after every close; it moves 2 points at a time.", 3)


if TUNE: CALL_T = float(np.clip(load_json(f"{DATA}/callt.json", {}).get("T", CALL_T0), CALL_TMIN, CALL_T0))   # resume the tuned bar

# 🛡 CALL GUARD (2026-12-06; user: "it is constantly flipping and contradicting calls … constantly analyze calls made and
# their accuracy at the end of each 15-min market … for all calls"). In 18 h of crypto: 247 calls, 80% right; calls at
# ≤82¢ were right 71% and 31% of them got a 🚨 flip push; calls that got a flip push won 12%, the rest 100%.
# After EVERY close the guard re-grades the last 3 days of calls by price band × minutes left. A band is BLOCKED (no
# calls from it) while it is right < 85% or losing > 3% per $ after fees; it is RESUMED once it is back to ≥ 87% right
# and not losing > 1% (a gap so it doesn't flip-flop), and never within 60 min of being paused. Each change is pushed,
# and every W/L shows the bands.
# v2 (2026-12-07): v1 graded every call ever made, but most of those were made while the setup gate was off (before
# 2026-12-06 22:03 UTC) and it paused every crypto band overnight. It now grades only calls the CURRENT rule makes: the
# live calls whose setup score passes SETUP_GATE, plus the calls the guard itself held back (guard_log: graded at the
# close as if they'd been sent, so a paused band can earn its way back). The bare-rule replay of every logged minute
# (no setup gate, so harsher) is used only for a band with < 15 such calls.
G_PX = ((0.0, 0.82, "≤82¢"), (0.82, 0.86, "83-86¢"), (0.86, 0.90, "87-90¢"), (0.90, 1.0, "91¢+"))
G_TL = ((0.0, 7.0, "<7 min"), (7.0, 10.0, "7-10 min"), (10.0, 15.1, "10+ min"))
G_MIN_RIGHT, G_DAYS = E("KW_GUARD_RIGHT", 0.85), E("KW_GUARD_DAYS", 3)
G_RESUME_RIGHT, G_BLOCK_PL, G_RESUME_PL, G_HOLD = G_MIN_RIGHT + 0.02, -0.03, -0.01, 3600
_GUARD = {"blocked": {}, "since": {}, "txt": "", "t": 0}
# v3 (2026-12-14): two more groups, by the CLOSED 4h / 1h chart trend at the moment of the call (with / against / mixed).
# research_trend4h.py: the bot's real calls WITH the trend were right 80% (crypto, 4h) and 92.5% (commodity) vs 87% / 97.8%
# AGAINST it, in both the older and newer half of the log; 1h WITH 79% / 91% vs AGAINST 92% / 98.5%. Same pause/resume rule.
G_CHART = E("KW_GUARD_CHART", 1) == 1
_CHART = {"t": 0, "m": {}, "err": ""}   # 📈 closed-candle chart reads, filled by chart_refresh() (see below)


def gbands(px, tl):
    """The bands a call belongs to: its price, its minutes left, and the two together (each graded on its own)."""
    a = next((n for lo, hi, n in G_PX if lo < px <= hi + 1e-9), G_PX[-1][2]); b = next((n for lo, hi, n in G_TL if lo <= tl < hi), G_TL[-1][2])
    return (f"{a} · {b}", f"{a} (any time)", f"{b} left (any price)")


def guard_block(px, tl, c=None, up=None):
    """'' if the call may go out, else the reason shown on the sheet."""
    ks = list(gbands(px, tl)) + (chart_keys(c, up, time.time()) if c and up is not None else [])
    k = next((k for k in ks if k in _GUARD["blocked"]), None)
    return f", 🛡 guard: {k} calls paused ({_GUARD['blocked'][k]})" if k else ""


def call_guard(now):
    if CALL_MODE == "lag": _GUARD.update(blocked={}, txt="", t=now); return    # ⏱ lag calls: the guard was built for the 90%-bar calls
    old = dict(_GUARD["blocked"]); since = now - G_DAYS * 86400; src = {}
    lv = pd.concat([read_gz(f"{DATA}/{fn}", list(CALL2_COLS)) for fn in ("calls2_log.csv.gz", "guard_log.csv.gz")], ignore_index=True)
    if len(lv):
        for k in ("t1", "won", "px", "tl", "said"): lv[k] = pd.to_numeric(lv[k], errors="coerce")
        lv = lv[(lv.t1 > since) & (lv.said.fillna(1.0) >= SETUP_GATE)].dropna(subset=["won", "px", "tl"])   # calls the current rule makes
        if len(lv):
            src["live"] = pd.DataFrame(dict(px=lv.px, tl=lv.tl, won=lv.won, cost=lv.px + feev(lv.px)))
            ck = [chart_keys(c_, int(u_) == 1, t1_ - tl_ * 60) for c_, u_, t1_, tl_ in zip(lv.c, pd.to_numeric(lv.up, errors="coerce").fillna(-1), lv.t1, lv.tl)]
            src["live"]["k3"] = [x[0] if len(x) > 0 else None for x in ck]; src["live"]["k4"] = [x[1] if len(x) > 1 else None for x in ck]
    M = read_gz(f"{DATA}/minute_log.csv.gz", list(MIN_COLS))
    if len(M):
        for k in MIN_COLS[2:]: M[k] = pd.to_numeric(M[k], errors="coerce")
        M["t1"] = pd.to_numeric(M.t1, errors="coerce"); M = M.dropna(); M = M[M.t1 > since]
        x = bar_replay(M, CALL_T) if len(M) else M
        if len(x): src["replay"] = pd.DataFrame(dict(px=np.where(x.p >= 0.5, x.ask, 1 - x.bid), tl=x.tl.to_numpy(), won=x.won.to_numpy(), cost=x.cost.to_numpy(), k3=None, k4=None))
    for nm, d in src.items(): src[nm] = d.assign(k0=[gbands(a, b)[0] for a, b in zip(d.px, d.tl)], k1=[gbands(a, b)[1] for a, b in zip(d.px, d.tl)],
                                                k2=[gbands(a, b)[2] for a, b in zip(d.px, d.tl)])
    stats, blocked = {}, {}
    def grade(lev, keep=None):
        for nm, d in src.items():
            d = d if keep is None else d[~d.k1.isin(keep)]
            if f"k{lev}" not in d: continue
            for key, g in d.groupby(f"k{lev}"):
                stats.setdefault(key, {})[nm] = (len(g), float(g.won.mean()), float((g.won - g.cost).sum() / g.cost.sum()))
        for key, s_ in stats.items():
            if key in blocked or (lev == 1) != key.endswith("(any time)") or (lev == 2) != key.endswith("(any price)") or (lev == 0) != ("·" in key): continue
            if (lev == 3) != key.startswith("4h trend") or (lev == 4) != key.startswith("1h trend"): continue
            nm = "live" if s_.get("live", (0,))[0] >= 15 else "replay" if s_.get("replay", (0,))[0] >= 20 else None
            if not nm: continue                                # too few calls to judge: leave it as it was
            n, w, pl = s_[nm]; was = key in old
            bad = (w < G_RESUME_RIGHT or pl < G_RESUME_PL or now - _GUARD["since"].get(key, 0) < G_HOLD) if was else (w < G_MIN_RIGHT or pl < G_BLOCK_PL)
            if bad: blocked[key] = f"{nm} {w:.0%} right, {pl:+.0%}/$ on {n}"
    grade(1)                                                   # price bands first
    bp = {k for k in blocked if k.endswith("(any time)")}
    grade(2, bp); grade(0, bp)                                 # timing bands judged on the calls still allowed
    if G_CHART: grade(3, bp); grade(4, bp)                     # 📈 with / against the closed 4h and 1h chart trend
    for k in set(old) - set(blocked):                          # a band with too few calls to judge stays as it was
        if not any(src_n >= (15 if nm_ == "live" else 20) for nm_, (src_n, *_r) in stats.get(k, {}).items()): blocked[k] = old[k]
    for k in blocked: _GUARD["since"].setdefault(k, now)
    for k in set(_GUARD["since"]) - set(blocked): _GUARD["since"].pop(k)
    _GUARD.update(blocked=blocked, t=now)
    rows = [(k, s_) for k, s_ in stats.items() if "·" not in k] + sorted(((k, s_) for k, s_ in stats.items() if "·" in k and k in blocked))
    _GUARD["txt"] = (f"🛡 Call guard (last 3 days of calls passing today's rules, re-checked after every close; right % live/replay (n); pauses under "
                     f"{G_MIN_RIGHT:.0%} or losing, resumes at {G_RESUME_RIGHT:.0%}): " + " · ".join(
        f"{'⛔' if k in blocked else '✓'} {k} " + "/".join(f"{v[1]:.0%}({v[0]})" for v in s_.values()) for k, s_ in rows)) if rows else ""
    new, gone = set(blocked) - set(old), set(old) - set(blocked)
    if (new or gone) and _GUARD.get("init"):
        notify(f"⭐ Call guard: {'paused ' + ', '.join(sorted(new)) if new else ''}{' · ' if new and gone else ''}{'resumed ' + ', '.join(sorted(gone)) if gone else ''}",
               ("\n".join(f"⛔ {k}: {blocked[k]}" for k in sorted(new)) + ("\n" if new else "") +
                "\n".join(f"✅ {k}: back to {G_RESUME_RIGHT:.0%}+ right and not losing" for k in sorted(gone))) +
               "\n(live = calls that pass today's rules, incl. ones the guard held back · replay = the bare call rule re-run on every logged minute,"
               " used only when there are too few live calls; checked again after each close)", 3)
    _GUARD["init"] = True


def calls_by_pct(L_=None):
    """'⭐ Calls by % (21d): said 80-85% → right 86% (37) · …' from calls2_log: is the stated % honest?"""
    d = read_gz(f"{DATA}/calls2_log.csv.gz", list(CALL2_COLS)) if ADAPT else pd.DataFrame()
    if not len(d): return "\n".join(x for x in (_CT["rep"], _GUARD["txt"]) if x)
    for k in ("t1", "won", "said", "ms"): d[k] = pd.to_numeric(d[k], errors="coerce")
    d = d[d.t1 > time.time() - 21 * 86400].dropna(subset=["won", "ms"])
    bands = [(lo, hi, g) for lo, hi in ((0.70, 0.80), (0.80, 0.85), (0.85, 0.90), (0.90, 1.01)) if len(g := d[(d.ms >= lo) & (d.ms < hi)])]
    txt = " · ".join(f"Kalshi {lo:.0%}-{min(hi, 1):.0%} at the call → right {g.won.mean():.0%} ({int(g.won.sum())}-{int(len(g) - g.won.sum())})" for lo, hi, g in bands)
    return "\n".join(x for x in ((f"⭐ Calls by % (21d): {txt}" if txt else ""), _CT["rep"], _GUARD["txt"]) if x)


CALL_STABLE = E("KW_CALL_STABLE", 0) == 1   # 1 = also require ≥ CALL_T a minute earlier (≈95% right but calls come at ~90¢)


# 2026-12-04 (user: the Nov 22 bot told me where it was heading BEFORE the market moved; now calls come at 95¢):
# back to that timing on crypto — a ⭐ call goes out at the FIRST check-in a side is ≥80% on the model and Kalshi, never
# above 90¢. The setup score and 🧠 self-check are shown on the call, no longer a gate (live since the 88% gate: 82% of
# calls were bought above 90¢, 2 in 3 with under 8 min left; walk-forward: no gate = ~88¢ avg, ~87% right, same −2% per $).
EARLY = E("KW_EARLY", 1 if CRYPTO else 0) == 1
CALL_MAXP = E("KW_CALL_MAXP", 0.90 if EARLY else 0.99)   # price cap on a call (0.90 = skip calls that are already too expensive)
# 2026-12-05 (user: make the crypto bot read like oilalerts, call earlier, push live changes): crypto runs "oil style" —
# every ⭐ call is its own push the minute a coin reaches the bar, each open call gets live ⚠️/🚨/✅ updates, results
# come as their own W/L push right after the close, and the opening card is the skip list / in play.
OIL = E("KW_OIL", 1 if CRYPTO else 0) == 1
MINUTE_CALLS = E("KW_MINUTE_CALLS", 1 if OIL else 0) == 1
# 2026-12-05 (user: "only output extra than the normal callsheets if it is a necessary quick or projected flip call ect …
# a lock or trending to be a lock"): QUIET = outside the call sheets (opening skip list, check-ins, final, W/L) the only
# separate pushes are a new ⭐ call, 🚨 flipped / ⚠️ at-risk on an open call, 🔄 projected flip and 🔐 locks. Everything
# else (early leans, spikes, move updates, wild-market notes, scalps, bounces, whales…) shows on the next call sheet.
QUIET = E("KW_QUIET", 1 if OIL else 0) == 1
QUIET_OK = ("All coins", "🔄", "🏁", "W/L", "🚨", "⚠️", "🔐", "⭐", "📊 Daily", "🔀", "🔔", "🔕", "🧠", "Kalshi")   # 1 = call the minute a side crosses (earlier, ~85% right); 0 = at the 3-min check-ins (~88-95%)
# after a ⭐ call: how often the side's bid reached a take-profit before the close, and typical minutes to get there
# (research_sellplan.py, 12k past crypto calls, minute closes = lower bound). key (min left bucket, price bucket)
SELL = {(14, 0): (.67, 7, .62, 8), (14, 1): (.64, 6, .61, 7), (11, 0): (.64, 5, .55, 6), (11, 1): (.77, 4, .69, 5), (11, 2): (.87, 2, .81, 4),
        (8, 0): (.60, 3, .48, 4), (8, 1): (.72, 3, .61, 4), (8, 2): (.85, 2, .77, 3)}


_SWING = load_json(f"{DIR}/swing.json", {})   # research_swing.py: next-5-min highs by price and minutes left (crypto)


_SCM = load_json(f"{DIR}/scalp_model.json", {})   # research_scalpmodel.py: P(cheap side's bid +10¢ within 5 min); AUC 0.66, calibrated
SCALP_P, SCALP_TLMIN_C = E("KW_SCALP_P", 0.45), E("KW_SCALP_TL", 4.0)   # flag ≥45% (top ~20%: popped ~47% vs 32% base); none under 4 min left


def scalp_prob(R, c, q, up, ask, spread):
    """Spike odds for one side from everything at this minute: price, time left, Kalshi 1/3/5-min moves, spread, volume,
    spot 1/3/5-min moves, spot volatility, spot vs Kalshi, and how close spot is to the target in σ units."""
    spot = "az" in (_SCM or {}).get("F", [])          # crypto model uses the coin's live price; commodity model is Kalshi-only
    if not _SCM or (spot and None in (q.get("spx"), q.get("ssv"), q.get("strike"))): return None
    s_ = 1 if up else -1; vm, vsd = (((R or {}).get("setups") or {}).get("vol") or {}).get(c, (q.get("kvol") or 0.0, 1.0))
    zd = math.log(q["spx"] / q["strike"]) / (max(q["ssv"], 1e-5) * math.sqrt(max(q["tl"] - 0.5, 0.25))) if spot else 0.0
    x = dict(ask=ask, tl=q["tl"], m1=q.get("dmid1", 0) * s_, m3=q.get("dmid3", 0) * s_, m5=q.get("dmid5", 0) * s_, am3=abs(q.get("dmid3", 0)),
             am5=abs(q.get("dmid5", 0)), spread=spread, kvz=((q.get("kvol") or vm) - vm) / (vsd + 1e-9), s1=(q.get("sr1") or 0) * s_,
             s3=(q.get("sr3") or 0) * s_, s5=(q.get("sr5") or 0) * s_, svz=q.get("svz") or 0.0, sg=(q.get("sgap") or 0) * s_, az=abs(zd), sz=zd * s_)
    z = np.clip((np.array([x[f] for f in _SCM["F"]], float) - np.array(_SCM["mu"])) / np.array(_SCM["sd"]), -6, 6)
    return float(sig(_SCM["w"][0] + z @ np.array(_SCM["w"][1:])))


# ---------------- 💸 tick scalp model (research_scalptick.py, 2026-12-02) ----------------
# Same inputs the research used, from the live order book every 2-3 s: price, spread, book sizes, the side's moves over
# the last 10/30/60/120 s, 60-s churn, time left (+ coin moves for crypto). Called the instant it reaches 70%, once per
# market per window, with a 3-min hold: on unseen days those calls popped +10¢ ~63% (median wait ~25 s) — but scalps
# still lost ~19% per $ on average even selling with a limit order, so they stay small and graded separately.
_SCT = load_json(f"{DIR}/scalp_tick.json", {})
SCALP_LOG_COLS = ("t", "c", "tk", "up", "entry", "tgt", "p", "t1", "until", "best", "hit")   # scalp_calls.csv.gz layout (never change the order)


def tick_prob(c, tk, t1):
    """(pop chance within 3 min, up?, ask, minutes left) for the cheap side right now, from the live book; None if unknown."""
    h = _BH.get(tk); now = time.time()
    if not _SCT or not h or len(h) < 10 or now - h[-1][0] > 8 or not t1: return None
    ts, yb, ya, qb, qa = h[-1]; up = ya <= 1 - yb; ask = ya if up else 1 - yb; tl = (t1 - ts) / 60
    if not (0.03 <= ask <= 0.35) or not _SCT.get("TLMIN", 1) <= tl <= 14: return None
    s = 1 if up else -1; mids = [(x[0], (x[1] + x[2]) / 2) for x in h]; m0 = mids[-1][1]
    def back(sec):
        j = next(((t, m) for t, m in mids if t >= ts - sec), None)
        return (m0 - j[1]) * s if j and j[0] < ts else 0.0
    w60 = [m for t, m in mids if t >= ts - 60]; churn = float(np.abs(np.diff(w60)).sum()) if len(w60) > 1 else 0.0
    bsz, asz = (qb, qa) if up else (qa, qb); imb = (bsz - asz) / (bsz + asz + 1) if bsz is not None and asz is not None else 0.0
    sp = list(_SH.get(c) or [])
    def sret(sec):
        if not sp or now - sp[-1][0] > 10: return 0.0
        j = next(((t, v) for t, v in sp if t >= ts - sec), None)
        return float(math.log(sp[-1][1] / j[1]) * 1e4 * s) if j and j[0] < sp[-1][0] and j[1] > 0 else 0.0
    x = dict(ask=ask, tl=tl, spread=ya - yb, d10=back(10), d30=back(30), d60=back(60), d120=back(120), churn=churn, imb=imb,
             s10=sret(10), s30=sret(30), s60=sret(60))
    if "HB" in _SCT:   # 2026-12-04 model (research_scalp3.py): + 5-s move, bounce shape, time of day, minutes-left / price buckets, market
        w5 = [m * s + (0 if up else 1) for t, m in mids if t >= ts - 300]; hr = datetime.fromtimestamp(ts, ET).hour
        x.update(d5=back(5), fall5=max(w5) - w5[-1], rise5=w5[-1] - min(w5), hs=math.sin(2 * math.pi * hr / 24), hc=math.cos(2 * math.pi * hr / 24))
        x.update({f"h{a}": float(a <= hr < b) for a, b in _SCT["HB"]}); x.update({f"t{a}": float(a <= tl < b) for a, b in _SCT["TB"]})
        x.update({f"p{int(a * 100)}": float(a <= ask < b) for a, b in _SCT["PB"]}); x.update({f"m_{m}": float(m == c) for m in COMMS})
    z = np.clip((np.array([x[f] for f in _SCT["F"]], float) - np.array(_SCT["mu"])) / np.array(_SCT["sd"]), -6, 6)
    return float(sig(_SCT["w"][0] + z @ np.array(_SCT["w"][1:]))), up, ask, tl


def tick_scalp(L_, c, tk, t1):
    """Make the 💸 call if the tick model is at/over its bar and this market has none this window; returns the line or ''."""
    if not _SCT or any(x["tk"] == tk for x in L_.scalpc): return ""
    ll = (_LL.get("scalp") or {}).get(c) or {}
    if ll.get("off"): return ""                                           # 🧠 this market's scalps kept failing this week
    r = tick_prob(c, tk, t1)
    if not r or r[0] < _SCT.get("T", 0.70) + ll.get("bump", 0.0): return ""
    p, up, ask, tl = r; now = time.time(); until = min(now + _SCT.get("H", 180), t1 - 15); tg = round(min(ask + 0.10, 0.99), 2)
    # logged 'p' = the chance the push states (tested rate) so the 🧠 self-check grades what you were told
    L_.scalpc.append(dict(t=now, c=c, tk=tk, up=up, entry=round(ask, 2), tgt=tg, p=round(_SCT.get("rec", p), 3), t1=t1, until=until, best=round(ask, 2), open=True, m="tick"))
    # shown chance = how often calls like this ACTUALLY popped on unseen days (the model's own % ran ~8 pts high), corrected by the live record
    ps = float(np.clip((_SCT.get("rec") or p) + ll.get("adj", 0.0), 0.05, 0.95))
    return f"💸 SCALP {c} {'UP' if up else 'DOWN'} ≤{cents(ask)} → sell {cents(tg)} by {et(until, '%-I:%M:%S%p')} (~{ps:.0%} pop{' 🧠' if ll.get('adj') else ''})"


def live_scalps(L_, now):
    """Every loop (seconds): any market whose cheap side just reached the bar gets its 💸 call pushed immediately."""
    if not _SCT: return
    lines = [ln for tk, sh in list(L_.shown.items()) if sh.get("c") and now < sh.get("t1", 0) - 60
             for ln in [tick_scalp(L_, sh["c"], tk, sh["t1"])] if ln]
    if lines:
        short = [ln.replace("💸 SCALP ", "").split(" → ")[0] for ln in lines]
        notify("💸 SCALP NOW " + ", ".join(short), "\n".join(ln.replace("💸 SCALP ", "💸 ") for ln in lines) +
               "\nBuy, then set a LIMIT sell at the target right away; if it hasn't filled by the time shown, sell at the bid.\n"
               f"Tested on unseen days: calls like this popped ~{_SCT.get('rec', 0.63):.0%} within {_SCT.get('H', 180) // 60} min, but scalps still lose on average "
               f"({_SCT.get('pl', -0.19):+.0%} per $): small size.", 4)


def scalp_call(L_, R, c, q, tk):  # noqa
    """Flag a scalp (once per coin per window) when the cheap side's spike odds are high; returns the push line or ''."""
    if _SCT:
        x = next((x for x in L_.scalpc if x["tk"] == tk), None)
        if x: return (f"💸 SCALP {c} {'UP' if x['up'] else 'DOWN'} ≤{cents(x['entry'])} → sell {cents(x['tgt'])} by "
                      f"{et(x['until'], '%-I:%M:%S%p')}" + (" · ✅ popped" if x.get("hit") else " · ❌ no pop" if x.get("open") is False else " · open")
                      + f" (called {et(x['t'], '%-I:%M:%S%p')})")
        return tick_scalp(L_, c, tk, q.get("t1"))
    if not _SCM or q["tl"] < SCALP_TLMIN_C or any(x["tk"] == tk for x in L_.scalpc): return ""
    yb, ya = live_book(tk) or (q["bid"], q["ask"]); up = ya <= 1 - yb; ask = ya if up else 1 - yb
    if not (0.03 <= ask <= 0.35): return ""
    p = scalp_prob(R, c, q, up, ask, ya - yb)
    if p is None or p < SCALP_P: return ""
    now = time.time(); until = min(now + 300, q["t1"] - 30); tg = round(min(ask + 0.10, 0.99), 2)
    L_.scalpc.append(dict(t=now, c=c, tk=tk, up=up, entry=round(ask, 2), tgt=tg, p=round(p, 3), t1=q["t1"], until=until, best=round(ask, 2), open=True))
    return f"💸 SCALP {c} {'UP' if up else 'DOWN'} ≤{cents(ask)} → sell {cents(tg)} by {et(until)} (~1 in 2 pop)"   # flagged ones popped ~47% on unseen data


COIN_ICON = {"BTC": "🟠", "ETH": "🔷", "SOL": "🟣", "XRP": "⚫", "DOGE": "🐶", "NEAR": "🟩", "HYPE": "⚪", "BNB": "🟡", "ZEC": "🟧"}
SPARKC = "▁▂▃▄▅▆▇█"


def spot_head(c, strike=None):
    """Live coin price, 5-min change, 12-min sparkline and a plain trend word (Coinbase)."""
    S = _SPOT.get(c) or {}; now = time.time(); t = int(now // 60) * 60
    pts = [S.get(t - 60 * k) for k in range(12, 0, -1)]; live = _LSPOT.get(c)
    px = live[1] if live and now - live[0] < 30 else next((v for v in reversed(pts) if v and v == v), None)
    if px is None: return ""
    pts = [v for v in pts if v and v == v] + [px]
    p5 = S.get(t - 300) or (pts[-6] if len(pts) >= 6 else pts[0]); ch = px / p5 - 1 if p5 else 0.0
    lo, hi = min(pts), max(pts); sp = "".join(SPARKC[int((v - lo) / (hi - lo + 1e-12) * 7)] for v in pts[-12:])
    lr = np.diff(np.log(pts)) if len(pts) > 3 else np.array([0.0]); sd = float(np.std(lr)) or 1e-9
    z = math.log(px / p5) / (sd * math.sqrt(5)) if p5 else 0.0
    word = "⚡ spiking up" if z >= 2.5 else "⚡ dropping fast" if z <= -2.5 else "rising" if z >= 1 else "falling" if z <= -1 else "steady"
    fmt = f"${px:,.0f}" if px >= 1000 else f"${px:,.2f}" if px >= 10 else f"${px:.4f}" if px >= 0.1 else f"${px:.5f}"
    tgt = ""
    if strike:
        dd = px - strike; f2 = (lambda v: f"${v:,.0f}" if strike >= 1000 else f"${v:,.2f}" if strike >= 10 else f"${v:.4f}" if strike >= 0.1 else f"${v:.5f}")
        tgt = f"  · target {f2(strike)} ({'+' if dd >= 0 else '−'}{f2(abs(dd))} {'above' if dd >= 0 else 'below'})"
    return f"{fmt}  {ch * 100:+.2f}% in 5 min  {sp}  {word}{tgt}"


_PATH = load_json(f"{DIR}/path.json", {})   # research_path.py: highs each side's bid reached before the close, by price & minutes left


def path_line(q, tk):
    """Forecast range for both sides before the close: half the time it reaches X, a quarter of the time Y."""
    if not _PATH: return ""
    yb, ya = live_book(tk) or (q["bid"], q["ask"]); tl = q["tl"]; tb = 13 if tl >= 11.5 else 10 if tl >= 8.5 else 7 if tl >= 5.5 else 4
    out = []
    for nm, ask in (("UP", ya), ("DOWN", 1 - yb)):
        r = _PATH.get(f"{tb}|{int(min(max(ask, .01), .99) * 20) * 5}")
        if not r or ask >= 0.97: continue
        h2, h4 = min(r[0], .99), min(r[1], .99); parts = []
        if h2 >= ask + 0.02: parts.append(f"{cents(h2)} (1 in 2)")
        if h4 >= ask + 0.02 and h4 > h2: parts.append(f"{cents(h4)} (1 in 4)")
        if parts: out.append(f"{nm} {cents(ask)} → " + " · ".join(parts))
    return ("🔮 highs before close: " + " | ".join(out)) if out else ""


SPIKE_BASE = (((10, 0.39), (6, 0.33), (4, 0.26), (0, 0.15)) if CRYPTO else    # how often a cheap side pops +10¢ in 5 min, by minutes left
              ((10, 0.35), (6, 0.29), (4, 0.20), (0, 0.12)))                     # commodities: research_scalpmodel.py 2026-11-25


CALLS_HEAD = "━━ 📈 CALLS ━━"


def scalp_first(sw):
    """Scalps lead every card: 💸 calls first, then ⚠️/⚡ watches, then ➖ reads; the calls section follows."""
    if not sw: return []
    rank = lambda x: 0 if x.startswith(("🎯", "💸")) else 1 if x.startswith(("⚠️", "⚡")) else 2
    return [SCALP_HEAD] + sorted(sw, key=rank) + ["", CALLS_HEAD]


def scalp_title(sw):
    """'💸 SCALP COPPER DOWN ≤32¢ · ' for the push title when there are live scalp calls, so they hit the lock screen first."""
    live = [x[2:].split(" → ")[0].strip() for x in sw if x.startswith("💸 ")]
    return ("💸 SCALP " + ", ".join(live) + " · ") if live else ""


def scalp_row(L_, R, c, q, tk, final=False):
    """One scalp line per market on every card: a 💸 call, else (final card) the ⚠️ late-pop watch, else the spike read."""
    if not tk: return ""
    if (b_ := next((x for x in getattr(L_, "bnc", []) if x["tk"] == tk), None)):
        return f"🎯 {c} {'UP' if b_['up'] else 'DOWN'} bounce ≤{cents(b_['px'])} called {et(b_['t'], '%-I:%M:%S%p')} · hold to the close"
    if (sl := scalp_call(L_, R, c, q, tk)): return sl.replace("💸 SCALP ", "💸 ")
    if final and (lw := late_watch(c, q, tk)): return lw
    em, rest = spike_read(L_, R, c, q, tk).split(" ", 1)
    return f"{em} {c} · {rest}"


def spike_read(L_, R, c, q, tk):
    """Spike / no-spike read for the cheap side (spike model), vs what's normal at this point in the window."""
    yb, ya = live_book(tk) or (q["bid"], q["ask"]); up = ya <= 1 - yb; ask = ya if up else 1 - yb
    base = next(v for t_, v in SPIKE_BASE if q["tl"] >= t_)
    if ask > 0.35: return f"➖ no cheap side to scalp (both sides {cents(min(ya, 1 - yb))}-{cents(max(ya, 1 - yb))})"
    if ask < 0.03: return "➖ no scalp: already decided (cheap side under 3¢)"
    tp = tick_prob(c, tk, q.get("t1")) if _SCT else None
    if tp:
        d = "UP" if tp[1] else "DOWN"; bar = _SCT.get("T", 0.70)
        return (f"⚠️ spike {d} building: {tp[0]:.0%} pop chance in 3 min (calls at {bar:.0%})" if tp[0] >= bar - 0.10 else
                f"➖ no spike expected: {tp[0]:.0%} pop chance in 3 min (calls at {bar:.0%})")
    p = scalp_prob(R, c, q, up, ask, ya - yb)
    if p is None: return "➖ spike read: waiting for data"
    d = "UP" if up else "DOWN"
    if q["tl"] < SCALP_TLMIN_C: return f"➖ late: {p:.0%} chance of a +10¢ pop {d} · late pops are brief and lose money on average"
    if p >= SCALP_P: return f"⚡ SPIKE {d} likely: {p:.0%} (normally {base:.0%})"
    if p >= base * 1.25: return f"⚠️ spike {d} possible: {p:.0%} (normally {base:.0%})"
    return f"➖ no spike expected: {p:.0%} (normally {base:.0%})"


SCALP_HEAD = "━━ 💸 SCALPS (separate from calls) ━━"


def scalp_sub(L_, c, tk, sl):
    """The market's scalp line(s), shown right under its call: 💸 / 🎯 / ⚠️ / ⚡ / ➖, then the 🪙 1¢ watch if any."""
    out = []
    if sl and not sl.startswith("➖"): out.append(SC_TAG + sl.replace(f"💸 {c} ", f"💸 SCALP {c} ", 1))
    if (pt := penny_txt(L_, tk)): out.append(SC_TAG + pt.replace("🪙 ", f"🪙 {c} ", 1))
    return out


SC_TAG = "§SC§"   # marks a scalp line so arrange() can move it to the 💸 section at the bottom
CALL_HEADS = ("⭐", "🔒", "🔐", "🚨", "🟢", "⚡")


def arrange(rows):
    """Card order (2026-12-03, user: 'calls first, all scalps together at the bottom'): the ⭐/🔒/🔐/🚨 calls with
    their details, then one short line per market with no call (its 📍 filler dropped; ⏰ picks and the 🔮 heading kept), then
    every live scalp / bounce / 1¢ watch in one 💸 section at the bottom."""
    top, calls, no, sc, blocks, skip, sk_rows = [], [], [], [], [], {}, []
    for r in rows:
        for x in str(r).split("\n"):
            if x.startswith(SC_TAG): sc.append(x[len(SC_TAG):]); continue
            if not x.strip() or x.startswith("━━ 💸"): continue
            if x.startswith(" ") and blocks: blocks[-1].append(x)
            else: blocks.append([x])
    for b in blocks:
        h = b[0]
        if h.startswith(CALL_HEADS): calls += b
        elif h.startswith("🚫") and SK_TAG in h:      # 2026-12-04: oilalerts-style 👀 in play / 🙈 skip
            h0, why = h.split(SK_TAG, 1); nm = h0.split(" · ")[0].replace("🚫", "").strip()
            k, dt_, pr = (why.split("|") + ["", ""])[:3]; pr = f" · {pr}" if pr else ""
            subs = [x for x in b[1:] if "⏰" in x or "🔮" in x or "🎯" in x]
            if k:                                     # 2026-12-09: skipped markets still show their lean + prediction
                skip.setdefault(k, []).append(f"{nm} {dt_}".strip())
                sk_rows.append([h0.replace("🚫", "🙈", 1).replace(" · don't buy", f" · skip ({k})", 1) + pr] + subs); continue
            no += [h0.replace("🚫", "👀", 1).replace(" · don't buy", " · no call yet", 1) + pr] + subs
        elif h.startswith("🚫"): no += [h] + [x for x in b[1:] if "⏰" in x or "🔮" in x or "🎯" in x]   # 🔮 = where it's heading (2026-12-04)
        else: top += b
    out = top + calls
    if no: out += ([""] if calls else []) + (["👀 In play · no call yet, could still turn into one:"] if any(x.startswith("👀") for x in no) else []) + no
    if skip: out += ([""] if calls or no else []) + ["🙈 Skip · " + " · ".join(f"{k}: {', '.join(v)}" for k, v in skip.items())]
    try:
        if (cl_ := chart_lines()): out += [""] + cl_
    except Exception as e: print("chart_lines:", e, flush=True)
    if skip:                                          # each skipped market's lean, prediction and 🔮 range (ntfy caps a push at 4 KB)
        for r_ in sk_rows:
            if len("\n".join(out + r_).encode()) > 2800: r_ = r_[:1]
            if len("\n".join(out + r_).encode()) > 2800: break
            out += r_
    if sc: out += ["", "━━ 💸 Scalps · quick in-and-out, small size ━━"] + sc
    return out


# 📈 chart trend from CLOSED 1h/4h candles (2026-12-14, user: "ensure the four hour time frames … are integrated … bearish
# and bullish trends … candles closing and the textbook trends"). TradingView-style reads (EMA20/50 trend, higher highs/
# lows, RSI, MACD, engulfing/hammer/shooting star/doji, 20-candle breakouts) built from the bot's own feeds in trend.py:
# Coinbase hourlies for crypto, Yahoo futures hourlies for commodities. research_trend4h.py (101 days): no chart read beats
# Kalshi's price on its own (57+58 cells, 2 contrarian crypto passes ≈ chance), but the bot's own calls WITH the 1h/4h trend
# were right far less often than calls AGAINST it, so the 🛡 call guard grades those groups (G_CHART). The rest is display.

def chart_refresh():
    """Background loop: refresh every market's closed-candle reads (crypto every 5 min, commodities every 10)."""
    import trend as T
    while True:
        out = {}
        for c in COMMS:
            try:
                if CRYPTO:
                    if not SPOT.get(c): continue
                    h = T.hourly_coinbase(SPOT[c], time.time() - 600 * 3600, time.time())
                elif c in T.YF: h = T.hourly_yahoo(T.YF[c], days=60)
                else: continue
                if len(h) < 220: continue
                now = time.time(); r = {}
                for tf, cd in (("4h", T.to_4h(h, CRYPTO)), ("1h", T.to_1h(h))):
                    cd = T.indicators(cd); i = int(np.searchsorted(cd.te.values, now, side="right") - 1)
                    if i < 50: continue
                    r.setdefault("cd", {})[tf] = (cd.te.values[50:i + 1].astype(float), cd.trend.values[50:i + 1])
                    x = cd.iloc[i]; r[tf] = dict(trend=x.trend, struct=x.struct, rsi=float(x.rsi), macd=float(x.macd), pat=x.pat,
                                                 brk=x.brk, col=x.col, te=int(x.te), lean=int(T.lean(x)), txt=T.text(x, tf))
                    if tf == "4h" and i + 1 < len(cd): r["sofar"] = "green" if h.c.iloc[-1] >= cd.o.iloc[i + 1] else "red"
                if r: out[c] = r
            except Exception as e: _CHART["err"] = f"{c}: {e}"
            time.sleep(0.3)
        if out: _CHART["m"], _CHART["t"] = out, time.time()
        time.sleep(300 if CRYPTO else 600)


def chart_keys(c, up, t):
    """['4h trend with the call', '1h trend against the call'] for a call on c (side up) made at time t — from the closed
    candles at that moment; [] if the chart isn't loaded."""
    r = (_CHART["m"].get(c) or {}).get("cd") if G_CHART and time.time() - _CHART["t"] < 3600 else None
    if not r or "4h" not in r or "1h" not in r: return []
    out = []
    for tf in ("4h", "1h"):
        te, tr = r[tf]; i = int(np.searchsorted(te, t, side="right") - 1)
        if i < 0: return []
        v = {"bullish": 1, "bearish": -1}.get(tr[i], 0)
        out.append(f"{tf} trend " + ("mixed" if not v else "with the call" if v == (1 if up else -1) else "against the call"))
    return out


# 📦 chart boxes (2026-12-14, user sent photos of a TradingView chart: "These gaps and grey boxes at the trend lines for lows
# … integrated into the backtesting for calls"). Fair-value gaps, order blocks, swing lows/highs and liquidity sweeps from
# CLOSED candles (trend.boxes): crypto from Coinbase 1-min candles (+5-min), refreshed every minute; commodities from Yahoo
# 5-min futures (+15-min, Yahoo's feed can lag a few minutes), every 5 minutes. research_smc.py (58 days, 81k crypto + 59k
# commodity checks): no box read beat Kalshi's price in both halves (0 of 59 / 0 of 43), nor split the bot's real calls
# consistently, so this line is information only — not in the call rules or the guard.
_BOX = {"t": 0, "m": {}, "err": ""}


def box_refresh():
    import trend as T
    while True:
        now = time.time(); out = {}
        for c in COMMS:
            try:
                if CRYPTO:
                    if not SPOT.get(c): continue
                    d1 = T.coinbase_candles(SPOT[c], now - 8 * 3600, now, 60); tfs = (("1m", d1, 10), ("5m", T.resample(d1, 300), 4))
                elif c in T.YF: d1 = T.yahoo_bars(T.YF[c], "5m", 2); tfs = (("5m", d1, 6), ("15m", T.resample(d1, 900), 3))
                else: continue
                if len(d1) < 60: continue
                bx, sw, lows_highs, sn0 = [], 0, (None, None), {}
                for k_, (tf, d, n) in enumerate(tfs):
                    sn = T.boxes(d, tf, n_sw=n, snaps=[now]).get(now) or {}
                    bx += sn.get("boxes", []); sw = sw or sn.get("sweep", 0)
                    if k_ == 0 and sn: lows_highs = (sn.get("swl"), sn.get("swh")); sn0 = dict(sn, tf=tf)
                g = float(np.median(np.diff(d1.ts.values))); done = d1[d1.ts + g <= now]
                out[c] = dict(boxes=bx, sweep=sw, sw=lows_highs, snap=sn0, d1=d1, px=float(done.c.iloc[-1]) if len(done) else None,
                              opens=dict(zip(d1.ts.astype(int), d1.o)))
            except Exception as e: _BOX["err"] = f"{c}: {e}"
            time.sleep(0.2)
        if out: _BOX["m"], _BOX["t"] = out, time.time()
        time.sleep(max(5.0, (60 if CRYPTO else 300) - (time.time() - now)))


def box_target(c, q):
    """The price the window must beat: Kalshi's strike for crypto; for commodities the futures price at the window's start."""
    if CRYPTO: return q.get("strike")
    r = _BOX["m"].get(c) or {}; t0 = int(q.get("t1", 0)) - 900
    return (r.get("opens") or {}).get(t0)


def box_sub(c, q, up):
    """'📦 1m gap 87,410–87,455 under the price guards UP · 5m supply block 87,610–87,640 just ahead · swept the lows'."""
    import trend as T
    r = _BOX["m"].get(c) if time.time() - _BOX["t"] < (180 if CRYPTO else 900) else None
    if not r: return ""
    px = (spot_now(c, q, time.time()) if CRYPTO else None) or r.get("px"); st = box_target(c, q)
    if not px: return ""
    rd = T.box_read(dict(boxes=r["boxes"], sweep=r["sweep"]), px, st, up) if st else {}
    s = 1 if up else -1; lo_, hi_ = (min(px, st), max(px, st)) if st else (px, px); d = abs(px - st) if st else px * 0.002
    nm = lambda b: f"{b[4]} {'demand' if b[1] > 0 else 'supply'} {'gap' if b[0] == 'gap' else 'block'} {sfmt(b[2])}–{sfmt(b[3])}"
    bits = []
    between = [b for b in r["boxes"] if st and b[3] > lo_ and b[2] < hi_]
    g = [b for b in between if b[1] == s]; a = [b for b in between if b[1] == -s]
    if g: bits.append(f"✅ {nm(g[-1])} between price and target guards {'UP' if up else 'DOWN'}" + (f" (+{len(g) - 1} more)" if len(g) > 1 else ""))
    if a: bits.append(f"⚠ {nm(a[-1])} between price and target points the other way")
    ahead = [b for b in r["boxes"] if b[1] == -s and ((up and px < b[2] <= px + d) or (not up and px - d <= b[3] < px))]
    if ahead: bits.append(f"⚠ {nm(ahead[-1])} just ahead")
    if rd.get("inside"): bits.append(f"price inside a {'demand' if rd['inside'] > 0 else 'supply'} box")
    if r.get("sweep"): bits.append("swept the lows and reclaimed" if r["sweep"] > 0 else "swept the highs and rejected")
    sn = r.get("snap") or {}; now_ = time.time()
    if st and q.get("t1") and (ln := T.tline(sn.get("lows") if up else sn.get("highs"), now_)) and (le := T.tline(sn.get("lows") if up else sn.get("highs"), q["t1"])):
        lr = T.line_read(sn, now_, q["t1"], px, st, up); nm_ = "support" if up else "resistance"
        bits.append(f"📐 {sn.get('tf', '')} {nm_} line {'rising' if ln[1] > 0 else 'falling'} at {sfmt(ln[0])} ({lr.get('line')})"
                    f" · ~{sfmt(le[0])} by the close, " + (("stays above" if up else "stays below") if (le[0] - st) * (1 if up else -1) > 0 else ("drops below" if up else "rises above")) + " the target")
    if not bits:
        nb = sorted(r["boxes"], key=lambda b: min(abs(b[2] - px), abs(b[3] - px)))[:1]
        if nb: bits.append(f"nearest {nm(nb[0])}")
    return ("📦 " + " · ".join(bits)) if bits else ""


# 🎯 close projection (2026-12-14, user: "once a pattern or trend is spotted … identified for the value/position the market
# will end at the 15 min interval"). research_project.py fits it: expected move to the close (μ, in volatility units) from
# patterns the research literature reports at these horizons + the chart reads, and a calibrated range. Its numbers live in
# {DIR}/proj.json; with use_drift false (the patterns didn't beat Kalshi on unseen days) it projects with μ = 0.
_PROJ = load_json(f"{DIR}/proj.json", {})


def projection(c, q, up=None):
    """dict(px, mid, lo80, hi80, p_up) for the close of q's window, or None."""
    import trend as T
    r = _BOX["m"].get(c) if time.time() - _BOX["t"] < (180 if CRYPTO else 900) else None
    if not r or r.get("d1") is None or not q.get("t1"): return None
    now = time.time(); t1 = q["t1"]; f = T.proj_feats(r["d1"], now, t1 - 900)
    if not f: return None
    px = (spot_now(c, q, now) if CRYPTO else None) or f["px"]; st = box_target(c, q)
    hc = max((t1 - now) / f["g"], 0.5); sh = f["sv"] * math.sqrt(hc)
    pj = _PROJ or {}; mu = 0.0; s_ = float(pj.get("sA", 1.0))
    if pj.get("use_drift") and pj.get("beta"):
        ch = (_CHART["m"].get(c) or {}) if time.time() - _CHART["t"] < 3600 else {}
        f["tr4"] = {"bullish": 1.0, "bearish": -1.0}.get((ch.get("4h") or {}).get("trend"), 0.0)
        f["tr1"] = {"bullish": 1.0, "bearish": -1.0}.get((ch.get("1h") or {}).get("trend"), 0.0)
        w = 2 * sh * px; bx = r.get("boxes") or []
        f["boxb"] = float(sum(1 for b in bx if b[1] > 0 and px - w <= b[3] <= px) - sum(1 for b in bx if b[1] < 0 and px <= b[2] <= px + w))
        f["sweep"] = float(r.get("sweep") or 0); sn = r.get("snap") or {}
        ls, lr_ = T.tline(sn.get("lows"), now), T.tline(sn.get("highs"), now)
        f["lsup"] = float(np.sign(ls[1])) if ls else 0.0; f["lres"] = float(np.sign(lr_[1])) if lr_ else 0.0
        z = [(f.get(k, 0.0) - m_) / (sd or 1) for k, m_, sd in zip(pj["feats"], pj["mean"], pj["std"])]
        mu = float(pj.get("b0", 0.0) + np.dot(z, pj["beta"])); s_ = float(pj.get("sB", s_))
    q80 = float(pj.get("q80", 1.2816 * s_))                 # 80% range half-width (σ units), sized to the coverage seen on unseen days
    out = dict(px=px, mid=px * math.exp(mu * sh), lo80=px * math.exp((mu - q80) * sh), hi80=px * math.exp((mu + q80) * sh))
    if st: out["p_up"] = float(ncdf((math.log(px / st) / sh + mu) / s_))
    bl = pj.get("blend"); bk = live_book(q.get("tk")) if q.get("tk") else None
    km = ((bk[0] + bk[1]) / 2 if bk else (q["bid"] + q["ask"]) / 2 if q.get("bid") is not None and q.get("ask") is not None else None)
    if bl and km is not None:                                # best-calibrated: Kalshi's price + the pattern drift (fitted on older days)
        km = min(max(km, 0.01), 0.99); x = bl[0] + bl[1] * math.log(km / (1 - km)) + bl[2] * mu / s_
        out["p_up"] = 1 / (1 + math.exp(-x)); out["k"] = km
    return out


def proj_sub(c, q):
    """'🎯 close ≈ 87,512 (80%: 87,380–87,640) · ends UP 71% (target 87,450)'."""
    p = projection(c, q)
    if not p: return ""
    st = box_target(c, q)
    return (f"🎯 close ≈ {sfmt(p['mid'])} (80%: {sfmt(p['lo80'])}–{sfmt(p['hi80'])})"
            + (f" · ends {'UP' if p['p_up'] >= 0.5 else 'DOWN'} {max(p['p_up'], 1 - p['p_up']):.0%} vs target {sfmt(st)}" if "p_up" in p else "")
            + (" · patterns: recent moves tend to pull back" if (_PROJ or {}).get("use_drift") else " · price + volatility (patterns tested: no steady edge)"))


def chart_word(r):
    return {"bullish": "▲ bullish", "bearish": "▼ bearish"}.get(r["trend"], "↔ mixed")


def chart_lines():
    """'📈 4h trend: DOGE ▲ bullish · …' + '🕯 1h: …' + what the 4h candle that just closed printed (textbook patterns)."""
    M = _CHART["m"]
    if not M or time.time() - _CHART["t"] > 3600: return []
    cs = [c for c in SHOW if c in M]; out = []
    for tf, nm in (("4h", "📈 4h trend"), ("1h", "🕐 1h trend")):
        xs = [f"{c} {chart_word(M[c][tf])}" + (f" RSI {M[c][tf]['rsi']:.0f}" if M[c][tf]["rsi"] >= 70 or M[c][tf]["rsi"] <= 30 else "") for c in cs if tf in M[c]]
        if xs: out.append(f"{nm} (closed candles): " + " · ".join(xs))
    now = time.time(); just, te_ = [], now
    for c in cs:
        r = M[c].get("4h")
        if r and now - r["te"] < 900:
            te_ = r["te"]; just.append(f"{c} {r['col']}" + "".join(f" · {v}" for v in (r["pat"], r["brk"], r["struct"] if r["struct"] != "range" else "") if v))
    if just: out.append(f"🕯 4h candle just closed ({et(te_)}): " + " | ".join(just))
    return out


def chart_sub(c, up):
    """Under a ⭐/🔒/🔐 line: does the 4h/1h chart agree with this side?"""
    r = _CHART["m"].get(c) if time.time() - _CHART["t"] < 3600 else None
    if not r or "4h" not in r: return ""
    def rel(x):
        t = {"bullish": 1, "bearish": -1}.get(x["trend"], 0)
        return "with" if t == (1 if up else -1) else "against" if t else "mixed"
    s = f"📈 4h {chart_word(r['4h'])} ({rel(r['4h'])} this side)"
    if "1h" in r: s += f" · 1h {chart_word(r['1h'])} ({rel(r['1h'])})"
    if r["4h"]["pat"]: s += f" · last 4h candle: {r['4h']['pat']}"
    return s


SK_TAG = "§SK§"   # end of a 🚫 line: "§SK§" = in play, "§SK§reason|detail" = skip (arrange() groups them)


# ⏱ LAG (research_lag.py, 2026-12-14; user: the terminal "called down and … indicated … a lag call showing it's a
# discounted buy"). Kalshi still prices the model's side ≥10¢ under the model's own chance. Tested 6 days of graded
# sheet predictions (pred_log, live asks only): see LAG_REC. The same idea from the coin's price alone (spot vs Kalshi,
# 2-second ticks, 22 days) LOST money at every size, so the tag is driven by the model, never by price math alone.
# Clean test (live-ask rows only, 2026-12-09 → 12-14, one pick per window, taker fee): model − ask ≥ 10¢ on the DOWN side
# won 64% at 52¢, +18%/$ (5-coin, n 97; older +21% / newer +13%) and 60% at 51¢, +13%/$ (9-coin, n 235; +12% / +17%).
# UP-side lags lost money in the older half on both (−18% / −33%), so only DOWN is tagged (KW_LAG_SIDES). Info, not a ⭐ call;
# pred_log keeps grading it (daily review re-runs research_lag_c.py).
LAG_MIN = E("KW_LAG_MIN", 0.10)
LAG_SIDES = E("KW_LAG_SIDES", "DOWN")
LAG_WIN = (E("KW_LAG_TL_LO", 4.0), E("KW_LAG_TL_HI", 8.0))           # 2026-12-14 re-test: DOWN · 4-8 min left · paid 40-70¢
LAG_PX = (E("KW_LAG_PX_LO", 0.40), E("KW_LAG_PX_HI", 0.70))            # 68% right at 53¢, +25%/$ (9-coin, n 145; older +16% / newer +46%)
LAG_REC = " · tested 6 days: 68% right at ~53¢, +25%/$"
# 2026-12-14 (user: "go with the lag calls ... once a call is made it does not flip or switch off"): on crypto the ⭐ call
# IS the ⏱ lag rule above. The 90%-bar model call was ~93% right but lost ~1%/$ after fees, so it no longer calls (its
# leans still show as 👀/🙈). A lag call is final: no 🚨/⚠️ trouble pushes, it stays on every sheet as 🔒 to the close.
CALL_MODE = os.getenv("KW_CALL_MODE", "lag" if CRYPTO else "model")
# 2026-12-18 (user: "switch to data only for anything that drops below our normal" → yes for the ⭐ LAG calls): live since the
# switch they went 54-55% at ~53¢ (about break-even, vs 68% tested), so crypto ⭐ LAG calls are WATCH-ONLY: the rule still
# runs and every would-be call is graded at the close (gshadow), but nothing is pushed as a ⭐ call. KW_CALL_WATCH=0 restores them.
CALL_WATCH = CRYPTO and os.getenv("KW_CALL_WATCH", "1") == "1"


def lag_tag(p, up, px, tl):
    if not CRYPTO or px is None or ("UP" if up else "DOWN") not in LAG_SIDES: return ""
    ps = p if up else 1 - p; disc = ps - px
    if disc < LAG_MIN or not LAG_PX[0] <= px <= LAG_PX[1] or not LAG_WIN[0] <= tl <= LAG_WIN[1]: return ""
    return f" · ⏱ LAG {disc * 100:.0f}¢ cheap (model {ps:.0%} vs ask {cents(px)}{LAG_REC})"


def lag_head(rows):
    """' · ⏱ BTC↓, SOL↑' for the push title when any sheet line carries a ⏱ LAG tag."""
    out = []
    for x in rows:
        if "⏱ LAG" not in x: continue
        m_ = re.match(r"^\S+\s+([A-Z0-9]+) ·.*?\b(UP|DOWN)\b", x)
        if m_ and m_.group(1) not in [o[:-1] for o in out]: out.append(m_.group(1) + ("↑" if m_.group(2) == "UP" else "↓"))
    return (" · ⏱ " + ", ".join(out[:4])) if out else ""


def skip_why(L_, c, p, mid, q, sh):
    """Why no ⭐ call can come from this market this window ('' after the tag = still in play), like the oilalerts
    skip list: holiday hours · 🧠 paused · already decided (over the call price cap) · too late (no new calls under
    ~5 min) · wide spread · quiet (the 🔮 table's 1-in-4 spike for either side stays under 80¢ over the next 5 min)."""
    if not SELECT: return ""
    if (sh or {}).get("first"): return SK_TAG
    tk = q.get("tk"); up = p >= 0.5; k, dt_, px = "", "", None
    try:
        px = buy_px(L_, tk, up, q) if tk else min(max(q["ask"] if up else 1 - q["bid"], 0.01), 0.99)
        if not CRYPTO and holiday_now(): k = "holiday hours"
        elif ((_LL.get("calls") or {}).get(c) or {}).get("off") and not EARLY: k = "🧠 paused (lost this week)"
        elif px > min(CALL_MAXP, 0.95): k, dt_ = "decided", cents(px)
        elif q.get("tl", 15) < CALL_MINLEFT: k = "too late for a call"
        else:
            yb, ya = live_book(tk) or (q["bid"], q["ask"])
            if ya - yb >= 0.05: k, dt_ = "wide spread", cents(ya - yb)
            elif (x := p5_core(c, tk, q)):
                hi, lo = x["m"] + _P5S["sh"] * (x["hi"] - x["m"]), x["m"] + _P5S["sl"] * (x["lo"] - x["m"])
                if hi < CALL_T and lo > 1 - CALL_T: k = f"quiet, unlikely to reach {CALL_T * 100:.0f}¢ in 5 min"
    except Exception as e: print("skip_why:", c, e, flush=True)
    m = live_mid(tk, p if mid is None else mid); ps, ms = max(p, 1 - p), (m if up else 1 - m)   # same live book as the ask
    pred_note(c, tk, q, up, p, m, px, ("skip: " + k) if k else "in play", sh)
    return (SK_TAG + f"{k}|{dt_}|predicts {'UP' if up else 'DOWN'} · model {ps:.0%} · Kalshi {ms * 100:.0f}¢" + (f" · ask {cents(px)}" if px else "")
            + (lag_tag(p, up, px, q.get("tl", 0)) if k in ("", "too late for a call") or k.startswith("quiet") else ""))


# 📝 every lean the sheets show (calls, 👀 in play, 🙈 skipped) with its prediction, graded at the close (2026-12-09,
# user: "even if the window is skipped include … the indications or calls predicted … for further backtesting and
# improving models"). One row per market per sheet minute: pred_log.csv.gz.
PRED_COLS = ("t", "t1", "c", "tk", "tl", "up", "p", "mid", "px", "st", "won")   # pred_log.csv.gz layout (never change)
_PRED = {}


def pred_note(c, tk, q, up, p, m, px, st, sh=None):
    if not tk: return
    rows = _PRED.setdefault(tk, []); tl = round(float(q.get("tl", 0)), 1)
    if rows and abs(rows[-1]["tl"] - tl) < 0.75 and rows[-1]["st"] == st: return          # same sheet minute: once
    rows.append(dict(t=round(time.time()), t1=q.get("t1"), c=c, tk=tk, tl=tl, up=int(up), p=round(float(p), 3), mid=round(float(m), 3),
                     px=round(float(px), 3) if px is not None else None, st=st))


def today_line(L_):
    rec, _ = wl_line(L_); return f"📊 Calls today {rec} · full scorecard on each window's first push" if rec else ""


# 🪙 1¢ watch (research_penny.py / research_penny2.py, 2026-12-03): a side at ≤1¢ at ANY point in the window — how often
# its price bounces to 3/5/10/15/20¢ before the close (however it settles), by minutes left. Order-book ticks for crypto,
# minute data for commodities (misses brief spikes, so low). Every target lost money on average (−45% to −90% per $), so
# it's a WATCH with the real odds, graded live — never a buy call.
PENNY_TL = 0.25
_PN2 = load_json(f"{DIR}/penny2.json", {})
PENNY_COLS = ("t", "c", "tk", "up", "px", "tl", "t1", "best", "won")   # penny_log.csv.gz layout (never change)


# 🚀 swing trial — research_swing2.py (2026-12-03): could we call cheap-side (15-40¢) comebacks BEFORE they happen?
# Walk-forward: 5-coin model and commodities = nothing beyond the price; the 9-coin model's top 2% with 6-13 min left
# held +10-13%, but fading (early weeks +20%, recent +2%). So it runs SILENTLY: logged and graded, never pushed, until
# the live record shows it's real (daily review checks it; ~2 weeks).
_SWG = load_json(f"{DIR}/swing2.json", {})
SWING_COLS = ("t", "c", "tk", "up", "px", "p", "tl", "t1", "best", "won")   # swing_log.csv.gz layout (never change)


def swing_note(L_, c, tk, q, now):
    """Once a minute per coin: score the cheap side with the swing model; log the first top-2% pick per window."""
    if not _SWG or not tk or any(x["tk"] == tk for x in L_.swing): return
    tl = q["tl"]
    if not 6 <= tl <= 13: return
    up = (q["bid"] + q["ask"]) / 2 < 0.5; sg_ = 1 if up else -1
    ask = q["ask"] if up else 1 - q["bid"]
    if not 0.15 <= ask <= 0.40: return
    px, st, sv = spot_now(c, q, now), q.get("strike"), q.get("ssv")
    zd = sup = wall = 0.0
    if px and st and sv:
        zd = math.log(px / st) / (max(sv, 1e-5) * math.sqrt(max(tl - 0.5, 0.25))) * sg_
        lows, highs = zones(c, now); back = [v for v in lows if v < px] if up else [v for v in highs if v > px]
        sup = min(min(abs(math.log(v / px)) for v in back) / max(sv, 1e-5), 9.0) if back else 9.0
        wall = float(sum(px < v < st for v in highs) if up else sum(st < v < px for v in lows))
    nz = lambda v: float(v) if v is not None and v == v else 0.0
    f = dict(ask=ask, tl=tl, spread=q["ask"] - q["bid"], m1=nz(q.get("dmid1")) * sg_, m3=nz(q.get("dmid3")) * sg_, m5=nz(q.get("dmid5")) * sg_,
             churn=nz(q.get("churn")), kvz=0.0, ofi=nz(q.get("ofi3")) * sg_, bigc=nz(q.get("bigc")) * sg_, sg=nz(q.get("sgap")) * sg_,
             s1=nz(q.get("sr1")) * sg_, s3=nz(q.get("sr3")) * sg_, s5=nz(q.get("sr5")) * sg_, svz=nz(q.get("svz")), zd=zd, sup=sup, wall=wall)
    z = [min(max((f[k] - m) / (sd or 1), -6), 6) for k, m, sd in zip(_SWG["F"], _SWG["mu"], _SWG["sd"])]
    lg = math.log(min(max(ask, .01), .99) / (1 - min(max(ask, .01), .99))) + _SWG["w"][0] + sum(w * v for w, v in zip(_SWG["w"][1:], z))
    p = 1 / (1 + math.exp(-lg)); edge = p - ask - fee(ask)
    if edge < _SWG["T"]: return
    bk = live_book(tk); buy = (bk[1] if up else 1 - bk[0]) if bk else ask
    L_.swing.append(dict(t=round(now), c=c, tk=tk, up=up, px=round(buy, 2), p=round(p, 3), tl=round(tl, 1), t1=q["t1"],
                         best=round((bk[0] if up else 1 - bk[1]) if bk else ask, 3)))


def swing_track(L_, now):
    """Every loop: the best price each trial pick could have been sold at (for the +20¢ check)."""
    for x in getattr(L_, "swing", []):
        if "won" in x or now >= x["t1"]: continue
        bk = live_book(x["tk"])
        if bk: x["best"] = round(max(x["best"], bk[0] if x["up"] else 1 - bk[1]), 3)


def swing_tally(L_):
    g = [x for x in getattr(L_, "swing", []) if "won" in x and x["t1"] > time.time() - 7 * 86400]
    if not g: return ""
    w = sum(x["won"] for x in g); co = sum(x["px"] + fee(x["px"]) for x in g); pl = sum(x["won"] - x["px"] - fee(x["px"]) for x in g)
    return f"🧪 🚀 swing trial (silent, not a signal yet) 7d: {w}-{len(g) - w} at ~{sum(x['px'] for x in g) / len(g) * 100:.0f}¢ · {pl / max(co, 1e-9):+.0%} per $ held"


def penny_watch(L_, now):
    """Every loop: track the best price each watched 1¢ side reaches; start watching a side the first time it's ≤1¢ with
    6+ min left (one per window)."""
    for tk, sh in list(L_.shown.items()):
        c, t1 = sh.get("c"), sh.get("t1", 0)
        if not c or now >= t1: continue
        bk = live_book(tk)
        if not bk: continue
        for x in L_.penny:
            if x["tk"] == tk and "won" not in x: x["best"] = round(max(x["best"], bk[0] if x["up"] else 1 - bk[1]), 3)
        tl = (t1 - now) / 60
        if tl < PENNY_TL or tl > 14.8 or any(x["tk"] == tk for x in L_.penny): continue
        for up in (True, False):
            ask = bk[1] if up else 1 - bk[0]
            if 0 < ask <= 0.01 + 1e-9:
                L_.penny.append(dict(t=round(now), c=c, tk=tk, up=up, px=round(ask, 2), tl=round(tl, 1), t1=t1, best=round(bk[0] if up else 1 - bk[1], 3)))
                break


def penny_txt(L_, tk):
    x = next((x for x in getattr(L_, "penny", []) if x["tk"] == tk), None)
    if not x: return ""
    lv = (_LL.get("penny") or {}); rec = f" · live: 5¢ {lv['h5']}/{lv['n']}, 15¢ {lv['h']}/{lv['n']}" if lv.get("n") else ""
    tl = x["tl"]; b = "0.25-1" if tl < 1 else "1-3" if tl < 3 else "3-6" if tl < 6 else "6-9"
    r = (_PN2.get("t") or {}).get(b) or {}
    odds = " · ".join(f"{k}¢ ~1 in {1 / r[k]:.0f}" for k in ("5", "10", "15") if r.get(k)) if r else ""
    return (f"🪙 {'UP' if x['up'] else 'DOWN'} {cents(x['px'])} at {et(x['t'])} ({tl:.1f} min left) · best {cents(x['best'])}"
            + (f" · bounce odds: {odds}{' (rough)' if _PN2.get('src') == 'minutes' else ''}" if odds else "") + f"{rec} · watch only")


def penny_tally(L_):
    g = [x for x in getattr(L_, "penny", []) if "won" in x]
    if not g: return ""
    t = [x for x in g if x["t1"] > _today()]; w7 = [x for x in g if x["t1"] > time.time() - 7 * 86400]
    h = lambda xs, v: sum(x["best"] >= v - 1e-9 for x in xs)
    return (f"🪙 1¢ watch today: {len(t)} · bounced to 5¢ {h(t, .05)} · 15¢ {h(t, .15)}"
            + (f" · 7d {len(w7)}: 5¢ {h(w7, .05)} · 15¢ {h(w7, .15)}" if len(w7) > len(t) else ""))


def spot_brief(c, strike=None):
    """'$61,461 (+$61 vs target)' — live Coinbase price and distance to the price it must beat."""
    S = _SPOT.get(c) or {}; now = time.time(); live = _LSPOT.get(c)
    px = live[1] if live and now - live[0] < 30 else next((S[t] for t in sorted(S, reverse=True)[:3] if S[t] == S[t]), None)
    if px is None: return ""
    f2 = lambda v, ref: f"${v:,.0f}" if ref >= 1000 else f"${v:,.2f}" if ref >= 10 else f"${v:.4f}" if ref >= 0.1 else f"${v:.5f}"
    out = f2(px, px)
    if strike: dd = px - strike; out += f" ({'+' if dd >= 0 else '−'}{f2(abs(dd), strike)} vs target)"
    return out


def path_brief(q, tk):
    """'🔮 UP 53¢→81¢ · DOWN 49¢→72¢' — the level each side reaches half the time before the close."""
    if not _PATH: return ""
    yb, ya = live_book(tk) or (q["bid"], q["ask"]); tl = q["tl"]; tb = 13 if tl >= 11.5 else 10 if tl >= 8.5 else 7 if tl >= 5.5 else 4; out = []
    for nm, ask in (("UP", ya), ("DOWN", 1 - yb)):
        r = _PATH.get(f"{tb}|{int(min(max(ask, .01), .99) * 20) * 5}")
        if r and ask < .97:
            h = max(min(r[0], .99), ask) if r[0] >= ask + .02 else min(r[1], .99)
            if h >= ask + .02: out.append(f"{nm} {cents(ask)}→{cents(h)}" + ("" if r[0] >= ask + .02 else "*"))
    return ("🔮 " + " · ".join(out)) if out else ""


def col(pr, good=0.80, bad=0.60):
    """No markers (the user asked for no colored bubbles; ntfy can't color text)."""
    return ""


def tested(st, why=""):
    """' · 92% to hit · 🧪 46/50' — the chance THIS call ends right, from past calls with the same setup (last SETUP_DAYS
    days, shrunk toward the average so thin setups can't look perfect). Calibrated: said 90% → won 92%, said 93% → won 98% live."""
    if not st or len(st) < 4 or st[3] is None: return ""
    if not st[1]: return f" · never tested{why}"
    r = st[4] if len(st) > 4 and st[4] is not None else st[0]          # [4] = after the 🧠 live correction
    return f" · {col(r, SETUP_GATE, SETUP_GATE)}{r:.0%} to hit · 🧪 {st[3]}/{st[1]}{' 🧠' if r != st[0] else ''}{why}"


_LL = {"t": 0, "calls": {}, "scalp": {}, "pat": {}, "pcal": {}}
LL_DAYS, LL_PAUSE_DAYS = 21, 7


def read_scalp_calls():
    """scalp_calls.csv.gz, tolerant of the rows written 2026-12-01/02 with an extra 'm' field."""
    import csv, gzip
    rows = []
    try:
        with gzip.open(f"{DATA}/scalp_calls.csv.gz", "rt") as fh:
            for r in csv.reader(fh):
                if not r or r[0] == "t": continue
                if len(r) == 12: r = r[:10] + r[11:]
                if len(r) == 11: rows.append(r)
    except Exception: pass
    d = pd.DataFrame(rows, columns=list(SCALP_LOG_COLS))
    for k in ("t", "p", "hit"): d[k] = pd.to_numeric(d[k], errors="coerce")
    return d.dropna(subset=["t", "hit", "p"])


def _wl(won): return f"{int(won.sum())}-{int(len(won) - won.sum())}"


def live_learn(force=False):
    """🧠 Like oilalerts: every call, scalp, ⏰ pick and lean is graded when its window settles, and the results feed
    straight back (re-read at most every 5 min, after each settle):
      ⭐ calls per market — stated % corrected by the live record; bar raised when live falls short of what was said
         (lowered a little when it beats it); new calls paused for a market losing money on its last 7 days of calls.
      💸 scalps per market — same: stricter bar when pops come in under the stated chance, paused if they keep failing.
      ⏰ patterns — muted when a pattern's live record turns negative.
      leans — per market, how much of the model's move away from Kalshi's price is kept (cut when it hurts live)."""
    now = time.time()
    if not force and now - _LL["t"] < 300: return
    _LL["t"] = now; since, since7 = now - LL_DAYS * 86400, now - LL_PAUSE_DAYS * 86400
    try:
        c = read_gz(f"{DATA}/calls_log.csv.gz", ["t1", "c", "won", "ps", "px", "setup"])
        for k in ("t1", "won", "ps", "px", "setup"): c[k] = pd.to_numeric(c[k], errors="coerce")
        c = c.dropna(subset=["t1", "won"]).drop_duplicates(["t1", "c"]); c = c[c.t1 >= since]; out = {}
        for m, g in c.groupby("c"):
            n = len(g); rate = float(g.won.mean()); ex = float(g.setup.fillna(g.ps).clip(0.5, 0.995).mean()); gap = rate - ex
            r7 = g[g.t1 >= since7]; paid = r7.px.fillna(r7.ps)
            bump = 0.0 if n < 8 else float(np.clip(-0.5 * gap, -0.02 if n >= 15 else 0.0, 0.06))
            out[m] = dict(n=n, rec=_wl(g.won), rate=rate, exp=ex, adj=gap * n / (n + 10), bump=bump, r7=_wl(r7.won),
                          off=bool(len(r7) >= 10 and r7.won.mean() < paid.mean() - 0.08))
        _LL["calls"] = out
    except Exception as e: print("live_learn calls:", e, flush=True)
    try:
        d = read_scalp_calls(); d = d[d.t >= max(now - 14 * 86400, PAT_V2 if "rec" in _SCT else 0)]; out = {}   # current model's calls only
        for m, g in d.groupby("c"):
            n = len(g); hit = float(g.hit.mean()); pm = float(g.p.mean()); g7 = g[g.t >= since7]
            out[m] = dict(n=n, rec=_wl(g.hit), hit=hit, p=pm, adj=(hit - pm) * n / (n + 15),
                          bump=float(np.clip(-0.5 * (hit - pm), 0, 0.10)) if n >= 15 else 0.0,
                          off=bool(len(g7) >= 10 and g7.hit.mean() < 0.35))
        _LL["scalp"] = out
    except Exception as e: print("live_learn scalps:", e, flush=True)
    try:   # 🪙 1¢ watch: live record (how many reached 15¢)
        d = read_gz(f"{DATA}/penny_log.csv.gz", list(PENNY_COLS))
        for k in ("t1", "best"): d[k] = pd.to_numeric(d[k], errors="coerce")
        d = d.dropna(subset=["t1", "best"]); d = d[d.t1 >= now - 30 * 86400]
        _LL["penny"] = dict(n=int(len(d)), h=int((d.best >= 0.15 - 1e-9).sum()), h5=int((d.best >= 0.05 - 1e-9).sum())) if len(d) else {}
    except Exception as e: print("live_learn penny:", e, flush=True)
    try:   # 🔐 locks: paused if the last 14 days of live locks (60+) lost money
        d = read_gz(f"{DATA}/lock_log.csv.gz", list(LOCK_COLS))
        for k in ("t1", "px", "won"): d[k] = pd.to_numeric(d[k], errors="coerce")
        d = d.dropna(subset=["t1", "px", "won"]); d = d[d.t1 >= now - 14 * 86400]
        if len(d):
            pl = float((d.won - d.px - fees(d.px)).sum())
            _LL["lock"] = dict(n=len(d), rec=_wl(d.won), rate=float(d.won.mean()), paid=float(d.px.mean()), pl=pl, off=bool(len(d) >= 60 and pl < 0))
    except Exception as e: print("live_learn locks:", e, flush=True)
    try:
        d = read_gz(f"{DATA}/pat_log.csv.gz", ["t1", "c", "h", "won"])
        for k in ("t1", "h", "won"): d[k] = pd.to_numeric(d[k], errors="coerce")
        d = d.dropna(subset=["t1", "h", "won"]); d = d[d.t1 >= max(now - 30 * 86400, PAT_V2)]      # confirmed-rule picks only
        _LL["pat"] = {f"{m}|{int(h)}": dict(n=len(g), rec=_wl(g.won), off=bool(len(g) >= 10 and g.won.mean() < 0.65))   # tested 81-91%
                      for (m, h), g in d.groupby(["c", "h"])}
    except Exception as e: print("live_learn patterns:", e, flush=True)
    try:   # leans: up ~ σ(a + logit(Kalshi) + b·(logit(model) − logit(Kalshi))), pulled toward a=0, b=1 (trust the model as built)
        d = read_gz(f"{DATA}/live_preds.csv.gz", ["t", "c", "p", "mid", "up"])
        for k in ("t", "p", "mid", "up"): d[k] = pd.to_numeric(d[k], errors="coerce")
        d = d.dropna(subset=["t", "p", "mid", "up"]); d = d[d.t >= since]; out = {}
        for m, g in d.groupby("c"):
            if len(g) < 150: continue
            off, x, y = logit(g.mid.to_numpy()), logit(g.p.to_numpy()) - logit(g.mid.to_numpy()), g.up.to_numpy(float)
            w = np.array([0.0, 1.0]); X = np.c_[np.ones(len(g)), x]; lam = 20.0
            for _ in range(25):
                pr = sig(off + X @ w); H = (X * (pr * (1 - pr))[:, None]).T @ X + lam * np.eye(2)
                w -= np.linalg.solve(H, X.T @ (pr - y) + lam * (w - np.array([0.0, 1.0])))
            bm, bk = float(np.mean((g.p - y) ** 2)), float(np.mean((g.mid - y) ** 2))
            out[m] = dict(a=float(np.clip(w[0], -0.5, 0.5)), b=float(np.clip(w[1], 0.0, 1.5)), n=len(g), bm=round(bm, 4), bk=round(bk, 4))
        _LL["pcal"] = out
        try:                                                     # shared with the Dell dashboard (it runs this same model code)
            pc = {"pcal": {m: dict(a=round(v["a"], 2), b=round(v["b"], 2)) for m, v in out.items()}}
            if load_json(f"{DIR}/pcal.json", {}).get("pcal") != pc["pcal"]: save_json(f"{DIR}/pcal.json", dict(pc, t=int(now)))
        except Exception as e: print("pcal.json:", e, flush=True)
    except Exception as e: print("live_learn leans:", e, flush=True)


def live_cal(c, p, mid):
    """The lean after the live correction for this market (unchanged until it has 150 graded check-ins)."""
    k = (_LL.get("pcal") or {}).get(c)
    if not k: return p
    lm = float(logit(mid)); return float(sig(k["a"] + lm + k["b"] * (float(logit(p)) - lm)))


def learn_txt():
    """🧠 one or two lines on the scorecard: what the live record changed."""
    out = []
    C = _LL.get("calls") or {}
    if C:
        n = sum(v["n"] for v in C.values()); w = sum(round(v["rate"] * v["n"]) for v in C.values()); ex = sum(v["exp"] * v["n"] for v in C.values()) / max(n, 1)
        tags = [f"⏸ {m} paused ({v['r7']} this week)" for m, v in C.items() if v["off"]]
        tags += [f"stricter on {m}" for m, v in C.items() if not v["off"] and v["bump"] >= 0.02]
        out.append(f"🧠 ⭐ live {w}-{n - w} ({w / max(n, 1):.0%}) vs {ex:.0%} said, {LL_DAYS}d" + (" · " + " · ".join(tags[:4]) if tags else " · on track"))
    S = _LL.get("scalp") or {}
    if S:
        n = sum(v["n"] for v in S.values()); h = sum(v["hit"] * v["n"] for v in S.values()) / max(n, 1); pm = sum(v["p"] * v["n"] for v in S.values()) / max(n, 1)
        tags = [f"⏸ {m}" for m, v in S.items() if v["off"]] + [f"stricter {m}" for m, v in S.items() if not v["off"] and v["bump"] >= 0.03]
        out.append(f"🧠 💸 popped {h:.0%} vs {pm:.0%} said (n {n})" + (" · " + " · ".join(tags[:4]) if tags else ""))
    if _P5S.get("inside") is not None:
        f_ = [(nm, _P5S[k]) for nm, k in (("range", "s"), ("spike", "sh"), ("dip", "sl")) if not 0.93 <= _P5S[k] <= 1.07]
        adj = (" → corrected: " + " · ".join(f"{nm} ×{v:.2f}" for nm, v in f_)) if f_ else ""
        out.append(f"🧠 🔮 uncorrected ranges held {_P5S['inside']:.0%} (aim 50%) · spike hit {_P5S['reach']:.0%} · dip {_P5S['dip']:.0%} (aim 25%) · n {_P5S['n']}{adj}")
    K_ = _LL.get("lock")
    if K_: out.append(f"🧠 🔐 locks live {K_['rec']} ({K_['rate']:.1%}) vs {K_['paid']:.0%} paid · {K_['pl'] * 100:+.0f}¢/contract, 14d" + (" · ⏸ paused (losing money)" if K_["off"] else ""))
    P = _LL.get("pcal") or {}
    cut = [m for m, v in P.items() if v["b"] < 0.7]
    if cut: out.append("🧠 leans trimmed toward Kalshi's price on " + ", ".join(cut[:5]) + " (model's extra read hurt live)")
    return out


_LEAN = {"T": None, "t": 0, "busy": False}
LEAN_TL = (14, 11, 8, 5, 3)


def lean_band(x):
    return next(lab for hi, lab in ((0.2, "0-20"), (0.3, "20-30"), (0.4, "30-40"), (0.5, "40-50"), (0.6, "50-60"), (0.7, "60-70"),
                                    (0.8, "70-80"), (0.85, "80-85"), (0.9, "85-90"), (0.95, "90-95"), (9, "95+")) if x < hi)


def lean_build():
    """Lean record: in the last SETUP_DAYS days, how often a side priced like this, this many minutes before the close,
    went on to win — per market. Built in the background from the stored windows; refreshed every 6 h."""
    try:
        D = pd.concat([kframe(load_k(m), 14.6, True) for m in COMMS], ignore_index=True)
        D["tlr"] = D.tl.round().astype(int)
        C = D[D.tlr.isin(LEAN_TL) & (D.cl >= time.time() - SETUP_DAYS * 86400)].dropna(subset=["mid", "up"])
        up = (pd.to_numeric(C.up, errors="coerce") == 1).astype(int)
        parts = [pd.DataFrame(dict(k=C.mkt + "|" + C.tlr.astype(str) + "|" + px.map(lean_band), w=won))
                 for px, won in ((C.mid, up), (1 - C.mid, 1 - up))]
        g = pd.concat(parts).groupby("k").w.agg(["sum", "size"])
        _LEAN.update(T={k: [int(r["sum"]), int(r["size"])] for k, r in g.iterrows()}, t=time.time())
        try: _LEAN["W"] = whale_edge_build(D)
        except Exception as e: print("whale_edge_build:", e, flush=True)
        try: p5_build()
        except Exception as e: print("p5_build:", e, flush=True)
        print(f"lean record: {len(_LEAN['T'])} cells from {C.ticker.nunique()} windows", flush=True)
    except Exception as e: print("lean_build:", e, flush=True); _LEAN["t"] = time.time()
    finally: _LEAN["busy"] = False


def wband(px): return "0-20" if px < .2 else "20-40" if px < .4 else "40-60" if px < .6 else "60-80" if px < .8 else "80-90" if px < .9 else "90+"
def wtb(tl): return "late" if tl < 4 else "mid" if tl < 8 else "early"
WTB_TXT = {"late": "under 4 min left", "mid": "4-8 min left", "early": "8+ min left"}


def whale_edge_build(D):
    """Every past whale on a 15-min window joined to how that window settled: per market × price paid × time left,
    how often the whale's side won vs the price they paid. Rebuilt with the lean record every 6 h."""
    W = read_gz(f"{DATA}/c_whales.csv.gz")
    if not len(W): return {}
    o = D.groupby("ticker").agg(up=("up", "first"), cl=("cl", "first"))
    W = W[W.tk.isin(o.index)].copy()
    if not len(W): return {}
    W["up"] = pd.to_numeric(W.tk.map(o.up), errors="coerce"); W["cl"] = W.tk.map(o.cl); W = W.dropna(subset=["up", "px"])
    W["won"] = ((W.sd > 0) == (W.up == 1)).astype(int); W["mkt"] = W.tk.map(comm_of); W["tl"] = (W.cl - W.t) / 60
    W["b"] = W.px.map(wband); W["tb"] = W.tl.map(wtb); T = {}
    for keys in (["mkt", "b", "tb"], ["mkt", "b"]):
        for k, g in W.groupby(keys): T["|".join(k)] = [int(g.won.sum()), int(len(g)), round(float(g.px.sum()), 3)]
    print(f"whale record: {len(W):,} settled whales", flush=True)
    return T


def whale_edge(c, px, tl):
    """(wins, n, avg price paid, label) for whales like this one, most specific bucket with ≥60 cases; else None."""
    T = _LEAN.get("W") or {}
    for k, lab in ((f"{c}|{wband(px)}|{wtb(tl)}", f"at {wband(px)}¢ with {WTB_TXT[wtb(tl)]}"), (f"{c}|{wband(px)}", f"at {wband(px)}¢")):
        r = T.get(k)
        if r and r[1] >= 60: return r[0], r[1], r[2] / r[1], lab
    return None


def lean_rec(c, tl, price):
    """[won, tested] for the leaning side right now, or None (still building)."""
    if not _LEAN["busy"] and time.time() - _LEAN["t"] > 6 * 3600:
        _LEAN["busy"] = True; threading.Thread(target=lean_build, daemon=True).start()
    T = _LEAN["T"]
    if not T or tl is None or price is None: return None
    return T.get(f"{c}|{min(LEAN_TL, key=lambda b: abs(b - tl))}|{lean_band(price)}")


def hold_txt(c, f, mid, tl):
    """🔒 lines: the chance the held call ends right NOW (tested record for this market/time/price), plus what it was called at."""
    up = f["up"]; px = None if mid is None else (mid if up else 1 - mid); r = lean_rec(c, tl, px) if px is not None else None
    st = f.get("setup"); at = f" (called at {st[0]:.0%} · 🧪 {st[3]}/{st[1]})" if st and len(st) > 3 and st[1] else ""
    if not r or r[1] < 20: return tested(st)
    pe = (r[0] + 20 * px) / (r[1] + 20)
    return f" · {col(pe)}{pe:.0%} ends {'UP' if up else 'DOWN'} now{at}"


def gated_txt(sh, p, mid=None, tl=None, c=None):
    """Don't-buy line's 🧪: the setup's record if it tested under the bar, else how often this lean (price, time left) won."""
    if sh.get("gated") in ("guard", "watch") and not sh.get("first"): return sh.get("gated_why", "")
    if sh.get("gated") and max(p, 1 - p) >= CALL_T and not sh.get("first"): return tested(sh.get("gated"), sh.get("gated_why", ", under the bar"))
    m = mid if mid is not None else p; px = m if p >= 0.5 else 1 - m; r = lean_rec(c or sh.get("c"), tl, px)
    if not r or r[1] < 20: return ""
    pe = (r[0] + 20 * px) / (r[1] + 20)   # tested record for this market/time/price, nudged toward the price when thin
    return f" · {col(pe)}{pe:.0%} ends {'UP' if p >= 0.5 else 'DOWN'} · 🧪 {r[0]:,}/{r[1]:,}"


def coin_block(L_, R, c, p, mid, q, ev_, sh):
    """Same line style as the commodity scanner: MARKET · decision · lean; buy plan and 🔮 range indented under it.
    The scalp read is returned separately for its own section."""
    up = p >= 0.5; d = "UP" if up else "DOWN"; f = sh.get("first"); tk = q["tk"]; sub = []
    lk = next((x for x in getattr(L_, "locks", []) if x["tk"] == tk), None)
    lk_txt = (f"🔐 LOCK {'UP' if lk['up'] else 'DOWN'}{whale_tag(L_, tk, lk['up'])} ≤{cents(lk['px'])} {arrow(q, lk['up'])} · " +
              (f"{ZONE_REC['zw'] / ZONE_REC['zn']:.0%} to hit · 📍 zone-guarded · 🧪 {ZONE_REC['zw']}/{ZONE_REC['zn']}" if lk.get("zb") else
               f"{ZONE_REC['nw'] / ZONE_REC['nn']:.0%} to hit · no zone guard (weaker) · 🧪 {ZONE_REC['nw']}/{ZONE_REC['nn']}")) if lk else ""
    lk_sub = f"hold to the close · {c} was {lk['z']:.1f} moves past the strike with {lk['tl']:.0f} min left · a loss costs ~25-30 wins" if lk else ""
    if ev_ == "new":
        bp = buy_px(L_, tk, up, q); st = sh.get("setup")
        sh["pushed"] = time.time()
        line = f"⭐ {c} · BUY {d}{whale_tag(L_, tk, up)} ≤{cents(bp)} {arrow(q, up)}" + tested(st) + lag_tag(p, up, bp, q.get("tl", 0))
        sub.append(sell_plan(bp, q["tl"], q["t1"]).replace(" → ", "", 1) + spread_note(q))
    elif f and ev_ in ("flip", "against"):
        fd = "UP" if f["up"] else "DOWN"; fs = p if f["up"] else 1 - p
        line = f"🚨 {c} · {fd} call stays {fd} · in trouble ({fd} {fs:.0%}) · hold or sell, no new call" + gated_txt({}, p, mid, q["tl"], c)
    elif f:
        fd = "UP" if f["up"] else "DOWN"; fs = p if f["up"] else 1 - p
        line = f"🔒 {c} · {fd}{whale_tag(L_, tk, f['up'])} holding {arrow(q, f['up'])}" + (" (shaky)" if fs < 0.5 else "") + hold_txt(c, f, mid, q.get("tl"))
    elif lk:                                          # no ⭐ call but a 🔐 lock: the lock IS the call
        line = f"🔐 {c} · {lk_txt[2:]}"; sub.append(lk_sub)
    else:
        bp = buy_px(L_, tk, up, q)
        late = " · already " + cents(bp) + ", too late to buy" if EARLY and bp > CALL_MAXP and max(p, 1 - p) >= CALL_T else ""
        line = f"🚫 {c} · don't buy · {'↓DOWN' if not up else '↑UP'} {arrow(q, up)}" + late + gated_txt(sh, p, mid, q["tl"], c) + skip_why(L_, c, p, mid, q, sh)
    if f or lk:                                       # 📝 calls / holds / locks are tabulated with the rest
        try: pred_note(c, tk, q, f["up"] if f else lk["up"], p, mid if mid is not None else p, f.get("px") if f else lk["px"],
                       ("call" if ev_ == "new" else "flipped" if ev_ in ("flip", "against") else "holding") if f else "lock", sh)
        except Exception as e: print("pred_note:", c, e, flush=True)
    if lk and not line.startswith("🔐"): sub.insert(0, f"{lk_txt} · {lk_sub}")
    if f or lk or ev_ == "new":
        try:
            if (ct_ := chart_sub(c, f["up"] if f else lk["up"] if lk else up)): sub.append(ct_)
        except Exception as e: print("chart_sub:", e, flush=True)
        try:
            if (bx_ := box_sub(c, q, f["up"] if f else lk["up"] if lk else up)): sub.append(bx_)
        except Exception as e: print("box_sub:", e, flush=True)
    try:
        if (pj_ := proj_sub(c, q)): sub.append(pj_)
    except Exception as e: print("proj_sub:", e, flush=True)
    yb, ya = live_book(tk) or (q["bid"], q["ask"])
    if (pn := pattern_note(L_, c, q, tk)): sub.append(pn)
    if (pb := path5_txt(c, tk, q, f["up"] if f else up)): sub.append(pb)
    try:
        if CRYPTO and (zt := zone_txt(c, q, lk["up"] if lk else f["up"] if f else up, time.time())): sub.append(zt)
    except Exception as e: print("zone_txt:", e, flush=True)
    sl = scalp_call(L_, R, c, q, tk)
    em, rest = spike_read(L_, R, c, q, tk).split(" ", 1)
    scalp = sl.replace("💸 SCALP ", "💸 ") if sl else f"{em} {c} · {rest}"
    return [line] + ["   ↳ " + x for x in sub], scalp


def market_wl(L_):
    """Per-market W/L today: ⭐ calls and 💸 scalps, kept separate."""
    t0 = _today(); w = [x for x in L_.wl if x[0] > t0]; out = []
    cw = [(x[1], call_wl(x)) for x in w]; cw = [(c, z) for c, z in cw if z is not None]
    if cw: out.append("📊 Calls W/L: " + " · ".join(f"{c} {sum(z for cc, z in cw if cc == c)}-{sum(1 - z for cc, z in cw if cc == c)}" for c in SHOW if any(cc == c for cc, _ in cw)))
    sc = [x for x in getattr(L_, "scalpc", []) if x["t"] > t0 and not x.get("open")]
    if sc: out.append("💸 Scalps W/L: " + " · ".join(f"{c} {sum(x['hit'] for x in sc if x['c'] == c)}-{sum(1 - x['hit'] for x in sc if x['c'] == c)}" for c in SHOW if any(x["c"] == c for x in sc)))
    return out


# ---------------- 🎯 deep bounce (research_bounce.py, 2026-12-02; crypto only) ----------------
# The rare cheap side (3-15¢) the model rates in its top 1% to come back and WIN. On unseen days those won ~23% at ~15¢,
# about +34% to +89% per $ held to the close (each test day positive); selling into +20/+30¢ bounces lost money, so the
# play is: small fixed stake, hold to settlement, expect to lose the stake ~4 times in 5. Commodities tested negative.
_BNC = load_json(f"{DIR}/bounce.json", {}) if CRYPTO else {}
BNC_COINS = ("BTC", "ETH", "SOL", "XRP", "DOGE")   # tested coins only (NEAR, HYPE, BNB, ZEC have no test yet)


def bounce_prob(c, tk, t1):
    """(P(cheap side wins at the close), up?, ask, minutes left) from the live book; None if not a 3-15¢ setup."""
    h = _BH.get(tk); now = time.time()
    if not _BNC or not h or len(h) < 20 or now - h[-1][0] > 8 or not t1: return None
    ts, yb, ya, qb, qa = h[-1]; up = ya <= 1 - yb; ask = ya if up else 1 - yb; tl = (t1 - ts) / 60
    if not (0.03 <= ask <= 0.15) or not 1 <= tl <= 14: return None
    side = [(x[0], (x[1] + x[2]) / 2 if up else 1 - (x[1] + x[2]) / 2) for x in h]; s0 = side[-1][1]
    def back(sec):
        j = next(((t, m) for t, m in side if t >= ts - sec), None)
        return s0 - j[1] if j and j[0] < ts else 0.0
    w5 = [m for t, m in side if t >= ts - 300]; w60 = [m for t, m in side if t >= ts - 60]
    bsz, asz = (qb, qa) if up else (qa, qb); imb = (bsz - asz) / (bsz + asz + 1) if bsz is not None and asz is not None else 0.0
    x = dict(ask=ask, tl=tl, spread=ya - yb, d10=back(10), d30=back(30), d60=back(60), d120=back(120), fall5=max(w5) - s0, rise5=s0 - min(w5),
             churn=float(np.abs(np.diff(w60)).sum()) if len(w60) > 1 else 0.0, imb=imb)
    z = np.clip((np.array([x[f] for f in _BNC["F"]], float) - np.array(_BNC["mu"])) / np.array(_BNC["sd"]), -6, 6)
    return float(sig(_BNC["w"][0] + z @ np.array(_BNC["w"][1:]))), up, ask, tl


def live_bounces(L_, now):
    """Every loop: a market whose cheap side enters the model's top 1% gets one 🎯 push, immediately (once per window)."""
    if not _BNC: return
    out = []
    for tk, sh in list(L_.shown.items()):
        c, t1 = sh.get("c"), sh.get("t1", 0)
        if not c or c not in BNC_COINS or now >= t1 - 60 or any(x["tk"] == tk for x in L_.bnc): continue
        r = bounce_prob(c, tk, t1)
        if not r or r[0] < _BNC["T"]: continue
        p, up, ask, tl = r
        L_.bnc.append(dict(t=now, c=c, tk=tk, up=up, px=round(ask, 2), p=round(p, 3), t1=t1))
        out.append(f"🎯 {c} {'UP' if up else 'DOWN'} ≤{cents(ask)} · hold to the {et(t1)} close · pays $1 if it comes back ({1 / max(ask, .01):.0f}×)")
    if out and _BNC.get("watch"): return              # watch-only (user, 2026-12-18): picks still logged and graded, no push
    if out:
        notify("🎯 BOUNCE " + ", ".join(o.split(" · ")[0][2:] for o in out), "\n".join(out) +
               "\nRare deep-bounce setup (the model's top 1%). On unseen days these won ~1 in 4-5 at ~15¢ → about +30-90% per $ "
               "held to the close — but you lose the stake most times, and long losing streaks will happen. Small fixed stake; "
               "don't sell into small bounces (that lost money): hold to settlement.", 4)


# 🔐 LOCK (research_lock.py / research_lock2.py, 2026-12-03): with 3-8 min left, the coin is ≥2.5 typical moves (its own
# recent volatility × √minutes left) past the strike on the side Kalshi has at 80-97¢. The only later-half setup that won
# MORE often than its price after fees, in both halves of the data and on both crypto bots. Commodities: nothing did.
LOCK_Z, LOCK_LO, LOCK_HI, LOCK_TL = 2.5, 0.80, 0.97, (3.0, 8.0)
LOCK_REC = {"crypto": dict(w=688, n=710, roi="+1.3%", days="83%"), "crypto9": dict(w=505, n=516, roi="+2.3%", days="85%")}.get(PROFILE, dict(w=688, n=710, roi="+1.3%", days="83%"))
LOCK_COLS = ("t", "c", "tk", "up", "px", "z", "tl", "t1", "won")   # lock_log.csv.gz layout (never change)
_LQ = {}   # coin -> latest minute quote for its open window (strike, coin volatility, close time)


# 📍 zones — research_zones.py (2026-12-03; crypto 101 days, crypto9 68 days, both halves agree). Swing lows (demand)
# and swing highs (supply) of the coin's own minute price over the last 6 h: the lowest/highest price within ±15 min,
# only known 15 min later. A zone "guards" the leader when it sits between the price and the strike (UP: a demand level
# above the strike, under the price; DOWN: a supply level under the strike, above the price) — the price has to break
# through it to flip. The 🔐 rule (≥2.5 moves past the strike, 3-8 min left) split by it:
#   crypto  guarded 235/239 won (lost 1 in 60) · not guarded 296/310 (lost 1 in 22, about break-even after fees)
#   crypto9 guarded 187/189 (1 in 95)           · not guarded 206/214 (1 in 27)
# Leaders 60-95¢ in general: guarded wins 2-4 pts more than unguarded, but still not more than the price after fees.
# Confirmed earlier (8-15 min left) was NOT reliable: it flipped sign between the halves.
ZONE_H, ZONE_W = 6 * 3600, 15
ZONE_REC = {"crypto9": dict(zw=187, zn=189, nw=206, nn=214)}.get(PROFILE, dict(zw=235, zn=239, nw=296, nn=310))
_ZN = {}


def zones(c, now):
    """(demand levels, supply levels) for coin c over the last 6 h, refreshed every 2 min."""
    z = _ZN.get(c)
    if z and now - z[0] < 120: return z[1], z[2]
    lows, highs = [], []
    try:
        d = ensure_spot(c, now - ZONE_H - 1800, now)
        if len(d) > 60:
            s = pd.Series(pd.to_numeric(d.px, errors="coerce").to_numpy(float), index=d.ts.astype(int).to_numpy())
            s = s[~s.index.duplicated()].sort_index(); s = s.reindex(np.arange(s.index.min(), s.index.max() + 60, 60)).interpolate(limit=5)
            W = 2 * ZONE_W + 1; lo_ = s.rolling(W, center=True, min_periods=W).min(); hi_ = s.rolling(W, center=True, min_periods=W).max()
            rec = s.index >= now - ZONE_H - ZONE_W * 60
            lows = sorted(set(s[(s == lo_) & rec].dropna().tolist())); highs = sorted(set(s[(s == hi_) & rec].dropna().tolist()))
    except Exception as e: print("zones:", e, flush=True)
    _ZN[c] = (now, lows, highs); return lows, highs


def spot_now(c, q, now):
    sp = _SH.get(c); return sp[-1][1] if sp and now - sp[-1][0] <= 10 else q.get("spx")


def zone_guard(c, px, strike, up, now):
    """Zone levels between the coin's price and the strike on the leader's side (empty = nothing guards it)."""
    if not px or not strike: return []
    lows, highs = zones(c, now)
    return [v for v in lows if strike < v < px] if up else [v for v in highs if px < v < strike]


def sfmt(v): return f"{v:,.0f}" if v >= 1000 else f"{v:,.2f}" if v >= 10 else f"{v:.4f}" if v >= 0.1 else f"{v:.5f}"


def zone_txt(c, q, up, now):
    """📍 nearest demand under / supply over the coin's price, and whether a zone guards the side that's ahead."""
    px, st = spot_now(c, q, now), q.get("strike")
    if not px or not st: return ""
    lows, highs = zones(c, now)
    dn = max([v for v in lows if v < px], default=None); su = min([v for v in highs if v > px], default=None)
    if dn is None and su is None: return ""
    g = zone_guard(c, px, st, up, now); d = "UP" if up else "DOWN"
    tail = (f" · ✅ {len(g)} zone{'s guard' if len(g) > 1 else ' guards'} {d} (first at {sfmt(max(g) if up else min(g))})" if g
            else f" · nothing guards {d} before the strike {sfmt(st)}")
    return f"📍 {sfmt(px)} · demand {sfmt(dn) if dn else '—'} · supply {sfmt(su) if su else '—'}{tail}"


def lock_z(c, q, now):
    """(moves past the strike, minutes left): + = UP side ahead. Live coin price if fresh, else the minute's."""
    if None in (q.get("strike"), q.get("ssv")) or not q.get("t1"): return None
    sp = _SH.get(c); px = sp[-1][1] if sp and now - sp[-1][0] <= 10 else q.get("spx")
    if not px or not q["strike"]: return None
    tl = (q["t1"] - now) / 60
    return math.log(px / q["strike"]) / (max(q["ssv"], 1e-5) * math.sqrt(max(tl - 0.5, 0.25))), tl


def live_locks(L_, now):
    """Every loop: the first moment a window meets the 🔐 rule, push it (once per window)."""
    if not CRYPTO or ((_LL.get("lock") or {}).get("off")): return
    out = []
    for c, q in list(_LQ.items()):
        tk = q.get("tk")
        if not tk or now >= q["t1"] - 60 or any(x["tk"] == tk for x in L_.locks): continue
        r = lock_z(c, q, now)
        if not r: continue
        z, tl = r
        if not LOCK_TL[0] <= tl <= LOCK_TL[1] or abs(z) < LOCK_Z: continue
        up = z > 0; bk = live_book(tk)
        if not bk: continue
        ask = bk[1] if up else 1 - bk[0]
        if not LOCK_LO <= ask <= LOCK_HI: continue
        g = zone_guard(c, spot_now(c, q, now), q["strike"], up, now); zb = int(bool(g)); Z_ = ZONE_REC
        L_.locks.append(dict(t=round(now), c=c, tk=tk, up=up, px=round(ask, 2), z=round(abs(z), 2), tl=round(tl, 1), t1=q["t1"], zb=zb))
        try:
            fl = f"{DATA}/lock_log_zone.csv.gz"; os.makedirs(DATA, exist_ok=True)
            pd.DataFrame([dict(t=round(now), tk=tk, zb=zb, n=len(g))]).to_csv(fl, mode="ab", index=False, header=not os.path.exists(fl), compression="gzip")
        except Exception as e: print("lock zone log:", e, flush=True)
        win, lose = 1 - ask - fee(ask), ask + fee(ask)
        zl = (f"📍 STRONG: {len(g)} {'demand' if up else 'supply'} zone{'s guard' if len(g) > 1 else ' guards'} it (first at {sfmt(max(g) if up else min(g))}) — "
              f"tested {Z_['zw']}/{Z_['zn']} won" if g else
              f"weaker: no zone guards it — tested {Z_['nw']}/{Z_['nn']} won (lost 1 in {Z_['nn'] / max(Z_['nn'] - Z_['nw'], 1):.0f}), size smaller")
        out.append((zb, f"{'🔐📍' if zb else '🔐'} {c} {'UP' if up else 'DOWN'} ≤{cents(ask)} · hold to the {et(q['t1'])} close · {c} is {abs(z):.1f} typical moves "
                   f"{'above' if up else 'below'} the strike with {tl:.0f} min left · win +{win * 100:.0f}¢ / loss −{lose * 100:.0f}¢ per contract · {zl}"))
    if out:
        R_ = LOCK_REC; out.sort(key=lambda o: -o[0]); strong = any(o[0] for o in out); out = [o[1] for o in out]
        notify(("🔐📍 STRONG LOCK " if strong else "🔐 LOCK ") + ", ".join(o.split(" · ")[0].split(" ", 1)[1] for o in out), "\n".join(out) +
               f"\nTested on 3 months of windows: won {R_['w']} of {R_['n']} ({R_['w'] / R_['n']:.1%}), {R_['roi']} per $ after fees, "
               f"{R_['days']} of days positive. NOT a guarantee: about 1 in 35 still flips, and one loss erases ~25-30 wins, so size so a "
               "loss is affordable. Buy at or under the price shown; skip it if the price is already above 97¢.", 5 if strong else 4)


# 🔐 LOCK FORMING + 🔄 PROJECTED FLIP (2026-12-05; user: separate pushes only for quick / projected-flip calls and markets
# that are locks or trending to be one). Both read the coin's own live price against the strike. (research_daily ticks,
# 2026-12-05: Kalshi moves in the same ~6 s as a sharp coin move, so this is NOT a lag trade — the tests below are what count.)
# research_lockform.py — 8-11 min left, the leader's coin ≥2.0 typical moves past the strike and further than 2 min ago,
#   leader 80-92¢: crypto 193 picks won 93.3% @ 90¢ +2.9%/$ (older +3.3% / newer +2.5%) · crypto9 142 won 93.0% +2.6%/$
#   (+3.4% / +1.9%); ~half went on to meet the later 🔐 rule — this is the same idea, 3 min earlier and ~5¢ cheaper.
# research_flipcall.py — 3-12 min left, the coin ≥0.5 moves past the strike AGAINST a 55-70¢ Kalshi leader: the cheap side
#   (~40¢) won crypto 42% (n 243, +1.1%/$, both halves +) · crypto9 46% (n 619, +10%/$, both halves +). Most of these LOSE;
#   it pays only on average. Both are graded live and muted if their live record turns bad.
LF_REC = {"crypto9": dict(w=132, n=142, roi="+2.6%")}.get(PROFILE, dict(w=180, n=193, roi="+2.9%"))
PF_REC = {"crypto9": dict(w=282, n=619, px=40, roi="+10%")}.get(PROFILE, dict(w=102, n=243, px=40, roi="+1%"))
XL_COLS = ("t", "kind", "c", "tk", "up", "px", "z", "tl", "t1", "won")   # xcall_log.csv.gz (never change)
_ZH, _XM = {}, {"t": 0, "off": set()}


def xcall_muted(kind):
    """A rule whose last 30 days of live picks (≥40) lost more than 10% per $ stops pushing (still logged and graded)."""
    if time.time() - _XM["t"] > 1800:
        _XM["t"] = time.time(); off = set()
        d = read_gz(f"{DATA}/xcall_log.csv.gz", list(XL_COLS))
        if len(d):
            for k in ("t", "px", "won"): d[k] = pd.to_numeric(d[k], errors="coerce")
            d = d[d.t > time.time() - 30 * 86400].dropna(subset=["px", "won"])
            for k_, g in d.groupby("kind"):
                co = g.px + feev(g.px)
                if len(g) >= 40 and (g.won - co).sum() / co.sum() < -0.10: off.add(k_)
        _XM["off"] = off
    return kind in _XM["off"]


def xcall_watch(L_, now):
    if not OIL: return
    for c, q in list(_LQ.items()):
        tk = q.get("tk"); sh = L_.shown.get(tk)
        if not tk or not sh or now >= q["t1"] - 60: continue
        r = lock_z(c, q, now)
        if not r: continue
        z, tl = r; h = _ZH.setdefault(tk, []); h.append((now, z)); del h[:-90]
        bk = live_book(tk)
        if not bk: continue
        um = (bk[0] + bk[1]) / 2; lead_up = um >= 0.5; lm = um if lead_up else 1 - um
        zl = z if lead_up else -z                                   # + = the leader's coin is past the strike on its side
        if 8 <= tl <= 11 and "lf" not in sh and zl >= 2.0:
            old = next((v for t_, v in reversed(h) if t_ <= now - 120), None)
            ask = bk[1] if lead_up else 1 - bk[0]
            if old is not None and zl > (old if lead_up else -old) and 0.80 <= ask <= 0.92:
                sh["lf"] = dict(t=round(now), up=lead_up, px=round(ask, 2), z=round(zl, 2), tl=round(tl, 1))
                if xcall_muted("lf"): continue
                d = "UP" if lead_up else "DOWN"; R_ = LF_REC; win, lose = 1 - ask - fee(ask), ask + fee(ask)
                notify(f"🔐 {c} LOCK FORMING: BUY {d} ≤{cents(ask)} · hold to the {et(q['t1'])} close · {tl:.0f} min left",
                       f"{c} is {zl:.1f} typical moves {'above' if lead_up else 'below'} the strike and pulling further away; Kalshi has {d} at {cents(lm)}.\n"
                       f"Buy {d} ≤{cents(ask)}: " + strike_txt(c, q, lead_up, now) + "\n"
                       f"Tested: won {R_['w']} of {R_['n']} ({R_['w'] / R_['n']:.0%}), {R_['roi']} per $ after fees, both halves of the data positive. "
                       f"Win +{win * 100:.0f}¢ / loss −{lose * 100:.0f}¢ per contract, so one loss costs ~{lose / max(win, .01):.0f} wins: size for that.\n"
                       + (f"Chart: {sp}" if (sp := spot_head(c, q.get("strike"))) else ""), 5, f"{WEB}/{K15[c].lower()}")
        if 3 <= tl <= 12 and "pf" not in sh and 0.55 <= lm <= 0.70 and zl <= -0.5:
            up = not lead_up; ask = bk[1] if up else 1 - bk[0]
            if not 0.20 <= ask <= 0.50: continue
            sh["pf"] = dict(t=round(now), up=up, px=round(ask, 2), z=round(-zl, 2), tl=round(tl, 1))
            if xcall_muted("pf"): continue
            d = "UP" if up else "DOWN"; R_ = PF_REC
            notify(f"🔄 {c} PROJECTED FLIP: {c} crossed the strike, Kalshi still {'UP' if lead_up else 'DOWN'} {cents(lm)} · BUY {d} ≤{cents(ask)} · {tl:.0f} min left",
                   f"{c} is now {-zl:.1f} typical moves {'above' if up else 'below'} the strike, but Kalshi still favors {'UP' if lead_up else 'DOWN'} at {cents(lm)} — the coin has already crossed while the price hasn't caught up.\n"
                   f"Buy {d} ≤{cents(ask)} and hold to the {et(q['t1'])} close: " + strike_txt(c, q, up, now) + "\n"
                   f"Honest odds: tested {R_['w']} of {R_['n']} won ({R_['w'] / R_['n']:.0%}) at ~{R_['px']}¢, {R_['roi']} per $ on average. MOST of these lose; "
                   f"a win pays ~{(1 - ask) / max(ask, .01):.1f}× the stake. Small, fixed size only.\n"
                   + (f"Chart: {sp}" if (sp := spot_head(c, q.get("strike"))) else ""), 4, f"{WEB}/{K15[c].lower()}")


def lock_txt(L_):
    g = [x for x in getattr(L_, "locks", []) if "won" in x]
    if not g: return ""
    t = [x for x in g if x["t1"] > _today()]; w7 = [x for x in g if x["t1"] > time.time() - 7 * 86400]
    pl = lambda xs: sum(x["won"] - x["px"] - fee(x["px"]) for x in xs)
    k, k7 = sum(x["won"] for x in t), sum(x["won"] for x in w7)
    return ((f"🔐 Locks today: {k}-{len(t) - k} ({pl(t) * 100:+.0f}¢/contract)" if t else "🔐 Locks today: none")
            + (f" · 7d {k7}-{len(w7) - k7} ({pl(w7) * 100:+.0f}¢)" if len(w7) > len(t) else ""))


def bnc_txt(L_):
    g = [x for x in getattr(L_, "bnc", []) if "won" in x]
    if not g: return ""
    t = [x for x in g if x["t1"] > _today()]; w7 = [x for x in g if x["t1"] > time.time() - 7 * 86400]
    pl = lambda xs: sum(x["won"] - x["px"] - 0.07 * x["px"] * (1 - x["px"]) for x in xs) / max(sum(x["px"] for x in xs), 1e-9)
    k, k7 = sum(x["won"] for x in t), sum(x["won"] for x in w7)
    return ((f"🎯 Bounces today: {k}-{len(t) - k} ({pl(t):+.0%} per $)" if t else "🎯 Bounces today: none")
            + (f" · 7d {k7}-{len(w7) - k7} ({pl(w7):+.0%} per $)" if len(w7) > len(t) else ""))


def scalpc_txt(L_, since=None):
    """Scalp calls' own record (separate from ⭐ buys): today and the last 7 days."""
    s_ = [x for x in L_.scalpc if x["t"] > (since or _today()) and not x.get("open")]
    w7 = [x for x in L_.scalpc if x["t"] > time.time() - 7 * 86400 and not x.get("open")]
    if not w7: return ""
    h, h7 = sum(x["hit"] for x in s_), sum(x["hit"] for x in w7)
    return (f"💸 Scalps today: {h}-{len(s_) - h} ({h / len(s_):.0%})" if s_ else "💸 Scalps today: none") + \
           (f" · 7d {h7}-{len(w7) - h7} ({h7 / len(w7):.0%})" if len(w7) > len(s_) else "")


def swing_line(c, q, tk):
    """Scalper's view of the cheap side: how far it usually runs in the next 5 min and how often it still dies."""
    if not _SWING: return ""
    bk = live_book(tk) or (q["bid"], q["ask"]); yb, ya = bk
    up, ask = (True, ya) if ya <= 1 - yb else (False, 1 - yb)          # the cheaper side
    if not (0.03 <= ask <= 0.35): return ""
    tl = q["tl"]; tb = 13 if tl >= 11.5 else 10 if tl >= 8.5 else 7 if tl >= 5.5 else 4
    r = _SWING.get(f"{tb}|{int(min(ask, .99) * 20) * 5}")
    if not r: return ""
    t5, t10, t15, med, q75, mins, win = r[:7]
    return f"   {c} {'UP' if up else 'DOWN'} {cents(ask)} → {cents(min(ask + .10, .99))} (~1 in {max(2, round(1 / max(t10, .01)))})"


SWING_HEAD = "📈 Scalp pops (next 5 min, past odds):"


def sell_plan(px, tl, t1):
    """Take-profit for a new call: target, how often past calls got there, and by when."""
    if px >= 0.95: return " → hold to close"
    tb = 14 if tl >= 12.5 else 11 if tl >= 9.5 else 8; pb = 0 if px <= 0.85 else 1 if px <= 0.90 else 2
    r95, m95, r97, m97 = SELL.get((tb, pb)) or SELL.get((tb, 1)) or SELL[(8, 1)]
    tg, r, m = (0.95, r95, m95) if px < 0.92 else (0.97, r97, m97)
    m = min(m, max(tl - 1, 1))
    return f" → 💰 sell {cents(tg)} (~{max(1, round(r * 4))} in 4 hit)"


_HOL = {"t": 0, "w": []}


def holiday_now(now=None):
    """The holidays.json window we're in (commodities only; crypto trades through holidays), else None. Re-read every 10 min."""
    if CRYPTO: return None
    if time.time() - _HOL["t"] > 600:
        _HOL["t"] = time.time()
        try: _HOL["w"] = json.load(open("holidays.json")).get("windows", [])
        except Exception as e: print("holidays.json:", e, flush=True)
    t = datetime.fromtimestamp(now or time.time(), ET).strftime("%Y-%m-%d %H:%M")
    return next((w for w in _HOL["w"] if w["start"] <= t <= w["end"]), None)


def holiday_banner():
    w = holiday_now()
    return f"🎄 Holiday hours ({w['why']}): futures closed or closing early — no new ⭐ calls or ⏰ picks until {w['end']} ET" if w else ""


def live_mid(tk, mid):
    """The order book's mid if it's fresh (≤6 s), else the minute snapshot: calls are decided on the price you'd actually see."""
    b = live_book(tk) if tk else None
    return (b[0] + b[1]) / 2 if b else mid


def note_call(sh, p, tl, mid=None, dm1=0.0, px=None, sr=None):
    """Lock the window's first call once it is ≥85% now AND a minute ago (same side, model agrees). After that the call
    never changes: a later lean the other way is a warning, logged as a switch, never graded."""
    if not SELECT or not sh: return None
    up = p >= 0.5; f = sh.get("first")
    ln = sh.setdefault("lns", [])                     # every lean shown this window (board + check-ins): a flip grades the lean as a loss
    if not ln or ln[-1] != int(up): ln.append(int(up))
    if f:
        if f.get("lag"): return "locked"   # a ⏱ lag call is final: never flagged, never switched
        m = p if mid is None else mid
        rev = bool(up) != f["up"] and max(p, 1 - p) >= REV_T and max(m, 1 - m) >= REV_T and (m >= 0.5) == bool(up)
        if rev:            # a real reversal: the OTHER side is now ≥80% on the model AND Kalshi's price
            new = not sh.get("sw") or sh["sw"]["up"] != bool(up)
            if new: sh["sw"] = dict(up=bool(up), ps=round(max(p, 1 - p), 3), tl=round(tl))
            return "flip" if new else "against"
        return "locked"    # ordinary swings (even past 50/50) are not announced as trouble
    m = p if mid is None else mid; pm = m - (dm1 or 0.0)
    if holiday_now(): return None                                          # 🎄 no new calls in holiday hours (existing calls still tracked)
    if CALL_MODE == "lag":                                                 # ⏱ the tested lag rule is the whole call rule
        if px is None: return None
        ps = p if up else 1 - p
        if (("UP" if up else "DOWN") in LAG_SIDES and ps - px >= LAG_MIN and LAG_PX[0] <= px <= LAG_PX[1]
                and LAG_WIN[0] <= tl <= LAG_WIN[1]):
            if CALL_WATCH:                                                 # watch-only: graded as a would-be call, never pushed
                sh.setdefault("gshadow", dict(up=bool(up), ps=round(ps, 3), ms=round(max(m, 1 - m), 3), px=round(px, 3), tl=round(tl), said=None, bar=LAG_MIN))
                sh["gated"], sh["gated_why"] = "watch", ", ⏱ LAG calls are watch-only (below their normal)"; return None
            sh["first"] = dict(up=bool(up), ps=round(ps, 3), tl=round(tl), setup=None, t=time.time(), bar=LAG_MIN, ms=round(max(m, 1 - m), 3),
                               px=round(px, 3), best=round(px, 3), lag=True)
            sh.pop("gated", None); sh.pop("gated_why", None); return "new"
        return None
    if px is not None and px > CALL_MAXP: return None
    if sh.get("gated") == "guard": sh.pop("gated", None); sh.pop("gated_why", None)
    if SELECT and tl < CALL_MINLEFT: return None                           # too late to buy and take profit
    if SELECT and tl > CALL_MAXLEFT + 0.05: return None                    # ⏳ too early: let the window settle first
    if sr is not None and max(p, 1 - p) >= CALL_T and max(m, 1 - m) >= CALL_T:
        ll = (_LL.get("calls") or {}).get(sh.get("c")) or {}
        ra = float(np.clip(sr[0] + ll.get("adj", 0.0), 0.5, 0.995)) if ll else sr[0]     # 🧠 corrected by this market's live calls
        sh["setup"] = [round(sr[0], 3), sr[1], sr[2], sr[3] if len(sr) > 3 else None, round(ra, 3)]
        if ll.get("off"):
            sh["gated"], sh["gated_why"] = sh["setup"], f", 🧠 {sh.get('c')} paused: its calls lost money this week ({ll['r7']})"; return None
        if ra < SETUP_GATE + ll.get("bump", 0.0):                         # setup under the (live-adjusted) bar: don't send
            sh["gated"], sh["gated_why"] = sh["setup"], ", under the bar" + (" (🧠 raised: live calls fell short)" if ll.get("bump", 0) > 0 else ""); return None
    if (max(p, 1 - p) >= CALL_T and max(m, 1 - m) >= CALL_T and (m >= 0.5) == bool(up)
            and (not CALL_STABLE or (max(pm, 1 - pm) >= CALL_T and (pm >= 0.5) == bool(up)))):
        if px is not None and (gw := guard_block(px, tl, sh.get("c"), bool(up))):                 # 🛡 would be a call, but its band has been calling badly
            sh["gated"], sh["gated_why"] = "guard", gw
            sh.setdefault("gshadow", dict(up=bool(up), ps=round(max(p, 1 - p), 3), ms=round(max(m, 1 - m), 3), px=round(px, 3), tl=round(tl),
                                          said=(sh.get("setup") or [None] * 5)[4], bar=CALL_T))   # graded at the close so the band can earn its way back
            return None
        sh["first"] = dict(up=bool(up), ps=round(max(p, 1 - p), 3), tl=round(tl), setup=sh.get("setup"), t=time.time(), bar=CALL_T, ms=round(max(m, 1 - m), 3),
                           px=round(px, 3) if px is not None else None, best=round(px, 3) if px is not None else None)
        sh.pop("gated", None); sh.pop("gated_why", None); return "new"
    return None


REV_T = E("KW_REV_T", 0.80)   # only call out a reversal when the other side is this sure (Kalshi's price is calibrated: it wins ~85%)


WHALE_AGREE = ALERT_WHALE / 2   # net whale money this window on the call's side that counts as "agrees"


_P5 = load_json(f"{DIR}/path5.json", {})   # research_path5.py: 5-min moves by price, minutes left, calm/wild
_P5Q, _P5G = {}, []   # forecasts waiting to be graded (ticker -> list) · recently graded forecasts
_P5S = {"s": 1.0, "sh": 1.0, "sl": 1.0, "n": 0, "inside": None, "reach": None, "dip": None, "t": 0, "loaded": False}
P5_COLS = ("t", "c", "tk", "key", "m", "q25", "q50", "q75", "hi", "lo", "m5", "h5", "l5")   # p5_log.csv.gz layout (never change)


def p5_core(c, tk, q):
    """The 🔮 table's numbers for this market right now, in UP-price terms (before the live width correction)."""
    if not _P5 or not tk or q.get("tl", 0) < 5.5: return None
    b = live_book(tk); m = (b[0] + b[1]) / 2 if b else (q["bid"] + q["ask"]) / 2
    if not 0.08 <= m <= 0.92: return None                      # nearly decided: nothing useful to forecast
    wild = churn3(tk) >= (_P5.get("wild") or {}).get(c, 9)
    key = f"{'10-15' if q['tl'] >= 10 else '5-10'}|{min(int(m * 10), 9)}|{'wild' if wild else 'calm'}"
    r = (_P5.get("t") or {}).get(key)
    if not r: return None
    return dict(key=key, m=m, q25=m + r["q"][0], q50=m + r["q"][1], q75=m + r["q"][2], hi=m + r["hi75"], lo=m + r["lo25"])


def path5_txt(c, tk, q, up):
    """🔮 where this side's price is likely to be in 5 minutes, how high it may spike and how low it may dip.
    Calibrated on unseen days; every forecast is graded 5 minutes later and the range width self-corrects (🧠)."""
    x = p5_core(c, tk, q)
    if not x: return ""
    s_, m = _P5S["s"], x["m"]; cl = lambda v: min(max(v, 0.01), 0.99)
    q25, q75 = cl(x["q50"] - s_ * (x["q50"] - x["q25"])), cl(x["q50"] + s_ * (x["q75"] - x["q50"]))
    hi, lo = cl(m + _P5S["sh"] * (x["hi"] - m)), cl(m + _P5S["sl"] * (x["lo"] - m))   # spike / dip levels corrected separately
    now, a, b_, reach, dip = (m, q25, q75, hi, lo) if up else (1 - m, 1 - q75, 1 - q25, 1 - lo, 1 - hi)
    return (f"🔮 next 5 min: {'UP' if up else 'DOWN'} {cents(now)} → usually {cents(a)}–{cents(b_)} · 1 in 4 reaches {cents(reach)}"
            f" · 1 in 4 dips to {cents(dip)}")


def p5_note(c, tk, q, now):
    """Every minute of every window (shown or not): store the 🔮 forecast so it can be graded 5 minutes later."""
    x = p5_core(c, tk, q)
    if not x: return
    mn = int(now // 60); lst = _P5Q.setdefault(tk, [])
    if not lst or lst[-1]["mn"] != mn: lst.append(dict(x, mn=mn, c=c, tk=tk, t=round(now)))


def p5_stats():
    """From the last 600 graded forecasts: how often the range held / the spike and dip levels were reached, and three
    width multipliers fitted straight to the aims (range holds 50% · spike reached 25% · dip reached 25%). The ranges
    are lopsided, so one 'median miss ÷ half-range' factor didn't fix them (live 2026-12-03: held 35-40%, dips 52%);
    fitted this way on the previous 600 and tested on the next forecasts: held 49-51%, spike 21-25%, dip 27-29%."""
    G = _P5G[-600:]; _P5S["n"] = len(G)
    if len(G) < 60: return
    a = {k: np.array([float(g[k]) for g in G]) for k in ("m", "q25", "q50", "q75", "hi", "lo", "m5", "h5", "l5")}
    S = np.arange(0.5, 3.01, 0.05)
    best = lambda r, aim: float(S[int(np.argmin(np.abs(np.array(r) - aim)))])
    ins = [np.mean((a["m5"] >= a["q50"] - s * (a["q50"] - a["q25"])) & (a["m5"] <= a["q50"] + s * (a["q75"] - a["q50"]))) for s in S]
    rch = [np.mean(a["h5"] >= a["m"] + s * (a["hi"] - a["m"])) for s in S]
    dip = [np.mean(a["l5"] <= a["m"] + s * (a["lo"] - a["m"])) for s in S]
    _P5S.update(s=best(ins, 0.5), sh=best(rch, 0.25), sl=best(dip, 0.25),
                inside=float(np.mean((a["m5"] >= a["q25"]) & (a["m5"] <= a["q75"]))),
                reach=float(np.mean(a["h5"] >= a["hi"])), dip=float(np.mean(a["l5"] <= a["lo"])))


def p5_grade(now):
    """Grade forecasts whose 5 minutes are up against the prices that actually traded (per-minute mids)."""
    if not _P5S["loaded"]:
        _P5S["loaded"] = True; d = read_gz(f"{DATA}/p5_log.csv.gz", list(P5_COLS))
        if len(d):
            for k in P5_COLS:
                if k not in ("c", "tk", "key"): d[k] = pd.to_numeric(d[k], errors="coerce")
            d = d.dropna(subset=["m5", "q25", "q50", "q75", "hi", "lo"]).tail(600)
            _P5G.extend(d.to_dict("records")); p5_stats()
    cur, rows = int(now // 60), []
    for tk, lst in list(_P5Q.items()):
        for x in [x for x in lst if cur >= x["mn"] + 6]:
            lst.remove(x); h = dict(_MM.get(tk) or []); v = [h.get(x["mn"] + k) for k in range(1, 6)]
            if v[-1] is None or sum(z is not None for z in v) < 4: continue      # market wasn't watched those minutes
            v = [z for z in v if z is not None]
            rows.append({k: (round(x[k], 4) if isinstance(x[k], float) else x[k]) for k in P5_COLS[:10]} | dict(m5=round(v[-1], 4), h5=round(max(v), 4), l5=round(min(v), 4)))
        if not lst and cur > max([0] + [x["mn"] for x in lst]) + 20: _P5Q.pop(tk, None)
    if rows:
        _P5G.extend(rows); del _P5G[:-1200]; p5_stats(); fl = f"{DATA}/p5_log.csv.gz"; os.makedirs(DATA, exist_ok=True)
        pd.DataFrame(rows, columns=list(P5_COLS)).to_csv(fl, mode="ab", index=False, header=not os.path.exists(fl), compression="gzip")


def p5_build():
    """Rebuild the 🔮 table from the bot's own stored windows (newest data included), every 6 h with the lean record.
    Same method as research_path5.py; only replaces the table when it has enough cases."""
    kd = pd.concat([kcols(load_k(m)) for m in COMMS], ignore_index=True)
    if not len(kd): return
    for k in ("up", "mid", "tl", "dmid1"): kd[k] = pd.to_numeric(kd[k], errors="coerce")
    kd = kd.dropna(subset=["up", "mid", "tl"]).sort_values(["ticker", "ts"])
    kd = kd[(kd.tl >= 0.5) & (kd.tl <= 14.6)].copy(); kd["mkt"] = kd.ticker.map(comm_of)
    g = kd.groupby("ticker"); a = kd.dmid1.abs().fillna(0)
    kd["churn3"] = a + a.groupby(kd.ticker).shift(1).fillna(0) + a.groupby(kd.ticker).shift(2).fillna(0)
    thr = {k: round(float(v), 4) for k, v in kd.groupby("mkt").churn3.quantile(0.75).items()}
    fut = pd.concat([g.mid.shift(-k) for k in range(1, 6)], axis=1)
    kd["m5"], kd["hi5"], kd["lo5"] = fut.iloc[:, -1], fut.max(axis=1), fut.min(axis=1)
    D = kd[(kd.tl >= 5.5)].dropna(subset=["m5", "hi5"])
    key = np.where(D.tl >= 10, "10-15", "5-10") + "|" + (D.mid * 10).clip(0, 9.999).astype(int).astype(str) + "|" + np.where(D.churn3 >= D.mkt.map(thr), "wild", "calm")
    t = {}
    for k, x in D.groupby(key):
        if len(x) < 150: continue
        t[k] = dict(n=int(len(x)), q=[round(float(v), 3) for v in np.quantile(x.m5 - x.mid, [.25, .5, .75])],
                    hi75=round(float(np.quantile(x.hi5 - x.mid, .75)), 3), lo25=round(float(np.quantile(x.lo5 - x.mid, .25)), 3), up=round(float(x.up.mean()), 3))
    if len(t) >= max(10, 0.7 * len((_P5 or {}).get("t") or {})):
        new = dict(t=t, wild=thr, made=datetime.fromtimestamp(time.time(), ET).strftime("%Y-%m-%d %H:%M"), n=int(len(D)))
        _P5.update(new); save_json(f"{DATA}/path5_live.json", new)
        print(f"🔮 table rebuilt: {len(t)} cells from {len(D):,} window-minutes", flush=True)


_P5.update(load_json(f"{DATA}/path5_live.json", {}) or {})   # the bot's own newest rebuild, when there is one


def whale_tag(L_, tk, up):
    """' · 🐋 $12,400 agrees' when whale money in THIS window (net, by side) is on the call's side."""
    if L_ is None or not tk: return ""
    d = ((getattr(L_, "meta", None) and L_.meta.get(tk)) or {}).get("dir", 0)
    net = sum(w[2] * w[1] for w in (getattr(L_, "recent", {}) or {}).get(tk, [])) * d * (1 if up else -1)
    return f" 🐋{money(net).replace(',000', 'k')}" if d and net >= WHALE_AGREE else ""


def sel_row(c, ev_, sh, p, mid, q, L_=None):
    """One short decision line per coin -> (text or None, kind: call / warn / none)."""
    up = p >= 0.5; d = "UP" if up else "DOWN"; f = sh.get("first")
    if ev_ == "new": return f"⭐ {c} · BUY {d}{whale_tag(L_, q.get('tk'), up)} {arrow(q, up)}", "call"
    if not f: return None, "none"
    fd = "UP" if f["up"] else "DOWN"; fs = p if f["up"] else 1 - p
    if ev_ in ("flip", "against"): return f"🚨 {c} · {fd} call stays {fd} · in trouble ({fd} {fs:.0%}) · hold or sell, no new call" + gated_txt({}, p, mid, q.get("tl"), c), "warn"
    return f"🔒 {c} · {fd}{whale_tag(L_, q.get('tk'), f['up'])} holding {arrow(q, f['up'])}" + (" (shaky)" if fs < 0.5 else "") + hold_txt(c, f, mid, q.get("tl")), "call"


LEGEND = ("Key: ⭐ buy" + (" (first check-in a side is ≥80% on the model and Kalshi, never above 90¢)" if EARLY else "")
          + (f" · ⏳ no ⭐ call before {CALL_MAXLEFT:g} min left: the window's trend is digested first (fewer flips)" if CALL_MAXLEFT < 15 else "") + " · 🔒 holding · 🚨 call in trouble (the call never switches sides; hold or sell) · 🚫 don't buy (↑UP/↓DOWN = where the market leans) · 👀 in play = no call yet, but it could still become one: watch it · 🙈 skip = no call can come from it this window (decided, too late, wide spread or too quiet to reach 80¢) · ↳ = details for the line above · 💵 max price · 💰 take-profit · "
          + "92% to hit / 70% ends DOWN = the bots' own tested chance this call or lean ends right (past calls with the same setup; else this market, price & time left over 2 weeks) — not Kalshi's price · 🧪 = the record behind it · "
          + ("🔮 price each side reaches about half the time before the close (* = 1 in 4) · " if CRYPTO else "")
          + ("🔐 LOCK = coin far past the strike late in the window: tested ~97% win, small profit per win, a loss costs ~25-30 wins · "
             "🔐📍 STRONG = a 📍 zone also guards it (tested ~98-99%) · 📍 demand = recent lows / supply = recent highs of the coin's price (6 h); "
             "✅ guard = one sits between the price and the strike, so the price must break it to flip · " if CRYPTO else "")
          + "↳ 💸 under a market = that market's scalp read · 🪙 = a side hit 1¢: how far it has bounced and the tested odds of 5/10/15¢ (watch only: loses on average) · "
          + "🐋$12k next to a call = whale money this window is on the same side · 🔮 next 5 min = where that side's price usually goes (half the time inside the range; 1 in 4 reaches / dips that far) · ↗/↘ Kalshi price moving your way/against (⚡ fast) · 🌪️ wild: swinging far more than normal (calls stay as accurate; don't panic-sell) · " + ("" if CRYPTO else "58¢→66¢ = the leaning side's price at the opening push → now · ")
          + ("🎯 bounce: rare cheap side (top 1%) that has come back to win ~1 in 4-5 — hold to the close, small stake · " if CRYPTO else "") + "⏰ time pattern: in this hour, once the pattern's side already leads AND is moving its way (checked at the ~11-min check-in), it won 81-91% in 3 months of tests — only then is it a ⏰ pick (own tally) · 💸 scalp: cheap side likely to pop +10¢ within ~5 min, % = how often such calls really popped in tests (pushed the instant it triggers) — buy, set a limit sell at the target, out by the time shown (graded separately) · "
          + ("send 'all' (9 markets) or 'core' (5 coins) to this topic to switch channel" if CRYPTO else "limit only = wide spread"))


def switch_txt(w):
    """Switches today: saved a wrong first call / broke a right one (neither changes the record)."""
    g = [x for x in w if len(x) > 11 and x[10] is not None and x[11] is not None]
    if not g: return ""
    saved = sum(1 for x in g if not x[10] and x[11]); broke = sum(1 for x in g if x[10] and not x[11])
    return f"🔄 Calls the model later leaned against: {len(g)} · the call was right anyway {sum(1 for x in g if x[10])} · the later lean would have been right {saved} (not counted)"


def lean_grade(L_, t1, r):
    """Strict lean grade: right only if every lean shown this window pointed to the result (a flip = L, even if it corrected)."""
    lns = r.get("lns") or [int(r.get("p5", r["p"]) >= 0.5)]; ok = all(x == int(r["up"]) for x in lns)
    if not any(x[0] == int(t1) and x[1] == r["c"] for x in L_.lw): L_.lw.append([int(t1), r["c"], int(ok)])
    return ok, "→".join("UP" if x else "DOWN" for x in lns)


def trend_txt(sh, p, mid):
    """Commodities: the leaning side's Kalshi price at the opening push → now, e.g. ' · 58¢→66¢' (flip shown as 'was ↓DOWN')."""
    if CRYPTO or not sh or sh.get("mid") is None or mid is None: return ""
    up = p >= 0.5; b = sh["mid"] if up else 1 - sh["mid"]; nw = mid if up else 1 - mid
    was = "" if (sh.get("p", p) >= 0.5) == up else f" (was {'↑UP' if not up else '↓DOWN'})"
    return f" · {cents(b)}→{cents(nw)}{was}"


def with_trend(txt, tr):
    return txt.replace("\n", tr + "\n", 1) if "\n" in txt else txt + tr


# ⏰ time patterns (research_timepat.py, 2026-11-27, 101 days, split old 70% / new 30% of days): the DOWN side at
# ~12 min left won more often than Kalshi priced it, in BOTH halves, and buying it at the ask + fee made money in both.
# Picked on the same data, so they are tracked live as their own ⏰ tally (not ⭐ calls) to prove themselves.
# 2026-12-04 (user: pattern picks felt like coin flips). research_pat3.py, 101 crypto / 87 commodity days, older 60% vs
# newer 40% of days: the time pattern alone wins only ~55-61% (its edge was buying near 50¢). Picking ONLY when Kalshi
# already leans the pattern's way (side ≥50¢) AND it moved that way over the last 3 min, at ~10 min left, won 81-91%
# in BOTH halves and still beat the price after fees. So a ⏰ pick now needs that confirmation (checked once, at the ~11-min check-in: the 10-min-left rows are the ones that passed for every pattern).
PATTERNS = ([dict(m=("BTC", "ETH", "SOL", "XRP", "DOGE"), h=9, w="81%", px=76, n=375, roi="+5%", wd=True)] if CRYPTO else       # weekdays only
            [dict(m=("PLATINUM",), h=2, w="85%", px=74, n=95, roi="+12-15%"), dict(m=("PLATINUM",), h=19, w="87-91%", px=75, n=74, roi="+12-20%"),
             dict(m=("PALLADIUM",), h=10, w="85-87%", px=76, n=81, roi="+9-16%")])
# History: WTI 8 PM removed 2026-11-27, PALLADIUM 9 AM 2026-11-30; commodity 5 PM UP removed 2026-12-04 (live 16-17 and no
# confirmed version passed both halves).
PAT_MAXPX = CALL_MAXP if CRYPTO else 0.90   # confirmed picks cost ~70-85¢; never above the call price cap
PAT_V2 = 1796428800   # 2026-12-05 00:00 UTC (7 PM ET Dec 4): picks before this used the old unconfirmed rule (kept out of the 🧠 check and tallies)


def hr_txt(h): return f"{(h % 12) or 12} {'AM' if h < 12 else 'PM'}"


def pattern_note(L_, c, q, tk):
    """'⏰ BTC at 9 AM ET: DOWN won 59-60% …' under the market on the opening push and check-ins of a matching window;
    the first sighting at 9-13.5 min left (DOWN ≤60¢) is logged as a ⏰ pick and graded at the close."""
    if not tk or not q.get("t1") or holiday_now(): return ""
    h = datetime.fromtimestamp(q["t1"] - 900, ET).hour
    wkday = datetime.fromtimestamp(q["t1"] - 900, ET).weekday() < 5
    pt = next((x for x in PATTERNS if c in x["m"] and x["h"] == h and (wkday or not x.get("wd"))), None)
    if not pt: return ""
    lp = (_LL.get("pat") or {}).get(f"{c}|{h}") or {}
    if lp.get("off"): return f"⏰ {c} at {hr_txt(h)} ET: 🧠 muted, live record {lp['rec']} (no ⏰ pick)"
    yb, ya = live_book(tk) or (q["bid"], q["ask"]); sd = pt.get("side", "DOWN"); su = sd == "UP"; dpx = ya if su else 1 - yb
    lead = ((ya + yb) / 2 if su else 1 - (ya + yb) / 2) >= 0.50; mv = q.get("dmid3", 0.0) * (1 if su else -1) > 0
    done = next((x for x in L_.pat if x["tk"] == tk), None)
    txt = f"⏰ {c} at {hr_txt(h)} ET{' (weekdays)' if pt.get('wd') else ''}: when {sd} already leads and is moving its way, it won {pt['w']} at ~{pt['px']}¢ in both test halves ({pt['n']:,} windows, {pt['roi']} after fees)"
    if done: return txt + f" → ⏰ picked {sd} at {cents(done['px'])}, hold to close"
    if q["tl"] > 11.6: return txt + f" · watching: pick only if {sd} leads and is moving its way at the ~11-min check"
    if q["tl"] < 9: return txt + " · no confirmed setup at the ~11-min check: no pick this window"
    if not (lead and mv): return txt + f" · not confirmed yet ({sd} {'leads' if lead else 'behind'}, {'moving its way' if mv else 'not moving its way'}): no pick"
    if dpx > PAT_MAXPX: return txt + f" · {sd} already {cents(dpx)}: too expensive, skip"
    L_.pat.append(dict(t1=q["t1"], c=c, tk=tk, side=int(su), px=round(dpx, 2), h=h))
    return txt + f" → ⏰ buy {sd} ≤{cents(dpx)} now, hold to close"


def pat_txt(L_):
    g = [x for x in L_.pat if "won" in x and x["t1"] >= PAT_V2]
    if not g: return ""
    t = [x for x in g if x["t1"] > _today()]; w7 = [x for x in g if x["t1"] > time.time() - 7 * 86400]
    k, k7 = sum(x["won"] for x in t), sum(x["won"] for x in w7)
    return (f"⏰ Patterns today: {k}-{len(t) - k}" if t else "⏰ Patterns today: none") + (f" · 7d {k7}-{len(w7) - k7}" if len(w7) > len(t) else "")


def scoreboard(L_):
    """The report tallies, on every call sheet: calls, leans, scalps, per-market W/L."""
    _, line = wl_line(L_)
    out = [x for x in [line, lock_txt(L_), lean_line(L_), scalpc_txt(L_), bnc_txt(L_), pat_txt(L_), penny_tally(L_), swing_tally(L_)] + market_wl(L_) + learn_txt() if x]
    return ["━━ 📊 Scorecard ━━"] + out if out else []


def lean_line(L_):
    w = [x for x in L_.lw if x[0] > _today()]
    if not w: return ""
    k = sum(x[2] for x in w); w7 = [x for x in L_.lw if x[0] > time.time() - 7 * 86400]; k7 = sum(x[2] for x in w7)
    return f"👀 Leans today: {k}-{len(w) - k} ({k / len(w):.0%})" + (f" · 7d {k7}-{len(w7) - k7}" if len(w7) > len(w) else "") + " · a flip = L"


def wl_line(L_):
    """Today's record (and Kalshi's on the same windows). Selective mode: calls only, all leans alongside."""
    w = [x for x in L_.wl if x[0] > _today()]
    if not w: return "", ""
    m, k = sum(x[2] for x in w), sum(x[3] for x in w)
    if SELECT:
        cs = [c for c in map(call_wl, w) if c is not None]; cw = sum(cs)
        v3 = [x[0] for x in w if len(x) > 12 and x[12] == 3]
        lab = "🔒 Calls today" if not v3 or min(v3) - 900 <= _today() + 60 else f"🔒 Calls since {et(min(v3) - 900)}"
        c7 = [z for z in (call_wl(x) for x in L_.wl if x[0] > time.time() - 7 * 86400) if z is not None]
        wk = f" · 7d {sum(c7)}-{len(c7) - sum(c7)} ({sum(c7) / len(c7):.0%})" if len(c7) > len(cs) else ""
        if not cs: return "", f"{lab}: none graded yet{wk}"
        return f"{cw}-{len(cs) - cw}", f"{lab}: {cw}-{len(cs) - cw} ({cw / len(cs):.0%}){wk}"
    return f"{m}-{len(w) - m}", f"Today: {m}-{len(w) - m} ({m / len(w):.0%}) · Kalshi {k / len(w):.0%}"


def last_line(L_):
    """The most recent graded window: e.g. 'Last 3:15: 4/5 ✅  BTC🟢 ETH🟢 SOL🔴 XRP🟢 DOGE🟢'."""
    if not L_.wl: return ""
    t1 = max(x[0] for x in L_.wl)
    if t1 < time.time() - 1800: return ""
    g = sorted([x for x in L_.wl if x[0] == t1], key=lambda x: SHOW.index(x[1]) if x[1] in SHOW else 99)
    n = sum(x[2] for x in g)
    if SELECT:
        cs = [(x[1], call_wl(x)) for x in g]; c1 = [z for z in cs if z[1] is not None]; nc = [c for c, z in cs if z is None]
        if not c1: return f"Last {et(t1)}: no calls" + (f" (all under {STRONG:.0%} sure)" if nc else "")
        r = sum(z for _, z in c1)
        return (f"Last {et(t1)}: calls {r}/{len(c1)} right {'✅' if r == len(c1) else ''}  " + " ".join(f"{c}{'🟢' if z else '🔴'}" for c, z in c1)
                + (f" · no call: {' '.join(nc)}" if nc else ""))
    return f"Last {et(t1)}: {n}/{len(g)} right {'✅' if n == len(g) else ''}  " + " ".join(f"{x[1]}{'🟢' if x[2] else '🔴'}" for x in g)


def mark(ps):
    if not TIERS: return "•"
    return "⭐" if ps >= STRONG else "🔹" if ps >= TOSS else "⚪"


# ---------------- 🌪️ wild markets (research_vol.py, 27k crypto / 34k commodity windows) ----------------
# wild = the Kalshi price churned more in the last 3 min than in 90% of minutes (sum of minute-to-minute moves).
# Findings: calls made in wild markets were right as often as calm ones (88%); after a sharp swing (≥15¢ in 3 min)
# Kalshi's price stayed fair, and holding paid the same or more than selling; holding also beat taking profit at ≥90¢.
WILD_THR = 0.45 if CRYPTO else 0.41
_MM = {}   # ticker -> recent per-minute side-neutral mids [(minute, mid)]
# (price band, time band) -> (still won, sell now gets) after a ≥15¢ swing against the call
VOL_ADV = ({("<30", 0): (.16, .13), ("<30", 1): (.23, .17), ("<30", 2): (.18, .19), ("30-50", 0): (.39, .38), ("30-50", 1): (.42, .40),
            ("30-50", 2): (.40, .40), ("50-70", 0): (.61, .58), ("50-70", 1): (.59, .58), ("50-70", 2): (.60, .58), ("70+", 0): (.72, .72),
            ("70+", 1): (.72, .72), ("70+", 2): (.76, .71)} if CRYPTO else
           {("<30", 0): (.13, .15), ("<30", 1): (.20, .17), ("<30", 2): (.29, .17), ("30-50", 0): (.37, .37), ("30-50", 1): (.42, .39),
            ("30-50", 2): (.44, .39), ("50-70", 0): (.59, .57), ("50-70", 1): (.62, .58), ("50-70", 2): (.62, .58), ("70+", 0): (.73, .72),
            ("70+", 1): (.76, .71), ("70+", 2): (.76, .70)})
VOL_FAV = ((.95, .95), (.941, .93), (.97, .93)) if CRYPTO else ((.959, .94), (.955, .93), (.955, .92))   # wild + sellable ≥90¢, by time band


def mm_tick(tk, mid, now):
    m = int(now // 60); h = _MM.setdefault(tk, [])
    if h and h[-1][0] == m: h[-1] = (m, mid)
    else: h.append((m, mid)); del h[:-6]


def churn3(tk):
    h = _MM.get(tk) or []
    return sum(abs(b[1] - a[1]) for a, b in zip(h[-4:], h[-3:])) if len(h) >= 2 else 0.0


def wild_now(tk): return bool(tk) and churn3(tk) >= WILD_THR


# research_latetick.py, commodity order-book ticks (second resolution, 2026-11-26, 534 windows): a 20-35¢ side in a
# 🌪️ wild market with 2-4 min left popped +10¢ before the close 55% of the time (n=207), yet buying those lost 34% per $
# (the misses expire at 0¢). Final minute: wild 37% vs calm 14% (crypto 36% vs 34%: no difference there).
LATE_POP = dict(p=0.59, pl=-0.30, n=517)   # refreshed 2026-11-27 (was 55% / -34% on 207)


def late_watch(c, q, tk):
    """Commodities only, 2-4.5 min left, market wild right now: the cheap side still often pops before the close,
    but on average it loses. Shown with its honest odds; not a 💸 call and not graded as one."""
    if CRYPTO or not 2 <= q["tl"] <= 4.5 or not wild_now(tk): return ""
    yb, ya = live_book(tk) or (q["bid"], q["ask"]); up = ya <= 1 - yb; ask = ya if up else 1 - yb
    if not 0.20 <= ask <= 0.35: return ""
    return (f"⚠️ {c} late pop possible: {'UP' if up else 'DOWN'} {cents(ask)} → {cents(ask + 0.10)} · ~{LATE_POP['p']:.0%} pop before the close "
            f"(🌪️ wild) · but buying these lost {abs(LATE_POP['pl']):.0%} per $ overall — sell the moment it pops, tiny size only")


def vol_watch(L_, now):
    """Open ⭐ calls in a wild market: one push per call per situation, with hold / sell / take-profit backed by history."""
    try: p5_grade(now)
    except Exception as e: print("p5_grade:", e, flush=True)
    for tk, sh in L_.shown.items():
        f = sh.get("first"); bk = live_book(tk)
        if not bk: continue
        mid = (bk[0] + bk[1]) / 2; mm_tick(tk, mid, now)
        if not f or now >= sh.get("t1", 0) - 20: continue
        h = _MM.get(tk) or []; up = f["up"]; side = lambda x: x if up else 1 - x
        sm, sb = side(mid), (bk[0] if up else 1 - bk[1]); tl = (sh["t1"] - now) / 60; c = sh.get("c", "?"); d = "UP" if up else "DOWN"
        tb = 0 if tl < 2 else 1 if tl < 5 else 2; vw = sh.setdefault("volw", [])
        old = side(h[-4][1]) if len(h) >= 4 else side(h[0][1]) if h else sm
        if old - sm >= 0.15 and "adv" not in vw:
            vw.append("adv"); b = "<30" if sm < .3 else "30-50" if sm < .5 else "50-70" if sm < .7 else "70+"
            won, sell = VOL_ADV[(b, tb)]; e = won - (sb - fee(sb))
            act = (f"HOLD: calls in this spot went on to win {won:.0%}, worth more than the {cents(sb)} you'd get selling. Don't panic-sell"
                   if e > 0.01 else f"SELL is slightly better: the {cents(sb)} bid beats how often calls in this spot won ({won:.0%})"
                   if e < -0.01 else "Your call: holding and selling have paid about the same here. Don't panic-sell")
            notify(f"🌪️ {c} swing against your {d} call · {cents(old)}→{cents(sm)} in 3 min",
                   f"Past swings like this ({round(tl)} min left, now {cents(sm)}): the call still won {won:.0%} · selling now gets ~{cents(sb)}\n👉 {act}.", 4)
        elif wild_now(tk) and sb >= 0.90 and "fav" not in vw:
            vw.append("fav"); won, tp = VOL_FAV[0 if tl < 3 else 1 if tl < 6 else 2]
            notify(f"🌪️ {c} wild market · your {d} call sells for {cents(sb)} now",
                   f"Price swinging far more than normal ({round(tl)} min left). In past wild markets calls at this point still won {won:.0%}.\n"
                   f"👉 Holding has paid ~{max(won - tp, 0) * 100:.0f}¢ more than taking profit. Take profit only to lock it in "
                   f"(you give up a little to remove the {1 - won:.0%} chance of losing it).", 3)


def coin_rec(L_, c):
    """'BTC today 4-1 · 7d 31-4' — this coin's graded ⭐ calls (the oilalerts 'live record for this call type')."""
    def wl(xs):
        z = [call_wl(x) for x in xs if x[1] == c]; z = [v for v in z if v is not None]; return f"{sum(z)}-{len(z) - sum(z)}" if z else ""
    t = wl([x for x in L_.wl if x[0] > _today()]); w = wl([x for x in L_.wl if x[0] > time.time() - 7 * 86400])
    return " · ".join(x for x in (f"today {t}" if t else "", f"7d {w}" if w else "") if x)


def strike_txt(c, q, up, now):
    """'wins if BTC ends above $97,410 at 3:45pm (9 min left). Now $97,522 (+$112 above).'"""
    st, px = q.get("strike"), spot_now(c, q, now)
    if not st: return f"wins if {c} ends {'UP' if up else 'DOWN'} at {et(q['t1'])} ({max(round((q['t1'] - now) / 60), 0)} min left)."
    s = f"wins if {c} ends {'above' if up else 'below'} ${sfmt(st)} at {et(q['t1'])} ({max(round((q['t1'] - now) / 60), 0)} min left)."
    if px:
        dd = px - st; good = (dd >= 0) == up
        g = (lambda v: f"{v:,.0f}" if st >= 1000 else sfmt(v))
        s += f" Now ${sfmt(px)} ({'+' if dd >= 0 else '−'}${g(abs(dd))} {'above' if dd >= 0 else 'below'}, {'on its side' if good else 'needs to cross'})."
    return s


def call_push(L_, c, tk, q, p, mid, sh, bp, send=True):
    """Oil style (2026-12-05): every new ⭐ call is its own push the moment it's made — what to buy, what it needs to
    happen, why, how sure, the live chart — so it lands before the price runs away. Once per call."""
    if not sh or sh.get("pushed"): return
    sh["pushed"] = time.time(); now = time.time(); up = p >= 0.5; d = "UP" if up else "DOWN"
    st = sh.get("setup") or []; r = st[4] if len(st) > 4 and st[4] is not None else st[0] if st else max(p, 1 - p)
    km = mid if up else 1 - mid; ps = max(p, 1 - p); tl = (q["t1"] - now) / 60
    conf = "HIGH CONFIDENCE" if r >= 0.90 else "GOOD" if r >= 0.85 else "OK"
    val = r - bp - fee(min(max(bp, .01), .99))
    body = [f"Buy {d} ≤{cents(bp)}: " + strike_txt(c, q, up, now),
            ("Hold to the end: favorites pay most when held (in tests holding beat selling early)." if bp >= 0.85 else
             "Plan:" + sell_plan(bp, tl, q["t1"]).replace(" →", "", 1) + ", or hold to the end.")
            + f" Win chance {r:.0%} vs market {km:.0%} ({'good value' if val > 0.01 else 'fair price' if val > -0.01 else 'thin: price already near the odds'}).",
            f"Why: Kalshi favors {d} at {km:.0%} and the model agrees at {ps:.0%}" + (f"; 🧪 tested {st[3]}/{st[1]} won" if len(st) > 3 and st[1] else "")
            + (f". Live record for {c} calls: {cr}" if (cr := coin_rec(L_, c)) else "") + "."]
    if (sp := spot_head(c, q.get("strike"))): body.append(f"Chart (12 min): {sp}")
    try:
        if (z := zone_txt(c, q, up, now)): body.append(z)
    except Exception as e: print("zone_txt:", e, flush=True)
    if (pb := path5_txt(c, tk, q, up)): body.append(pb)
    if spread_note(q): body.append("Spread is wide right now: use a limit order at or under the price above.")
    body.append("Updates follow on this call if it gets shaky, flips, or is safe to hold — then the result right after the close.")
    title = f"{COIN_ICON.get(c, '')} {c}: BUY {d}{whale_tag(L_, tk, up)} ≤{cents(bp)} · {r:.0%} to hit by {et(q['t1'])} · {conf}"
    if not send: return title, body
    notify(title, "\n".join(body), 5, f"{WEB}/{K15[c].lower()}")


def ev_fix(sh, ev):
    """A call made by the minute loop that hasn't been pushed yet is shown as NEW (⭐ BUY) on the sheet going out now."""
    if sh and sh.get("unpushed") and sh.get("first") and ev not in ("flip", "against"):
        sh.pop("unpushed", None); sh["pushed"] = time.time(); return "new"
    return ev


def flush_calls(L_):
    """Calls made between sheets: ONE push per pass for every coin that crossed the bar (2026-12-05: 158 separate call
    pushes in one 6-h run blew the ntfy budget and dropped later calls and results)."""
    now = time.time(); items = []
    for tk, sh in list(L_.shown.items()):
        if not sh.get("unpushed") or not sh.get("first"): continue
        sh.pop("unpushed", None); c = sh.get("c"); q = _LQ.get(c) or {}; f = sh["first"]
        if q.get("tk") != tk or now >= sh["t1"] - 60: continue
        bk = live_book(tk); mid = (bk[0] + bk[1]) / 2 if bk else (q["bid"] + q["ask"]) / 2
        p = f["ps"] if f["up"] else 1 - f["ps"]; bp = buy_px(L_, tk, f["up"], q)
        if bp > CALL_MAXP + 0.02: continue                                # ran away before the push could go out
        t_b = call_push(L_, c, tk, q, p, mid, sh, bp, send=False)
        if t_b: items.append((c, t_b))
    if not items: return
    if len(items) == 1:
        c, (t, b) = items[0]; notify(t, "\n".join(b), 5, f"{WEB}/{K15[c].lower()}"); return
    t = "⭐ BUY " + " · ".join(f"{c} " + tb[0].split(": BUY ", 1)[1].split(" · ")[0] for c, tb in items)    # "⭐ BUY BTC UP ≤86¢ · ETH DOWN ≤84¢"
    notify(t, "\n\n".join(f"{COIN_ICON.get(c, '')} {c}\n" + "\n".join(b[:3] + [x for x in b[3:] if x.startswith("Chart")]) for c, (_, b) in items), 5,
           f"{WEB}/{K15[items[0][0]].lower()}")


def call_watch(L_, now):
    """Oil style live management of each open ⭐ call (every loop, one push per situation per call):
    ⚠️ AT RISK when its side drops under 50¢ · 🚨 IN TROUBLE when the other side is ≥80¢ (the call itself never changes) · ✅ HOLD TO THE END when it's ≥95¢."""
    if not OIL: return
    for tk, sh in list(L_.shown.items()):
        f = sh.get("first"); bk = live_book(tk); c = sh.get("c", "?")
        if not f or not bk or now >= sh.get("t1", 0) - 30: continue
        if f.get("lag"): continue                          # ⏱ lag calls are final: no ⚠️/🚨/✅ follow-ups, the result comes at the close
        up = f["up"]; d = "UP" if up else "DOWN"; sm = (bk[0] + bk[1]) / 2; sm = sm if up else 1 - sm
        sb = bk[0] if up else 1 - bk[1]; tl = (sh["t1"] - now) / 60; cw = sh.setdefault("cw", [])
        q = dict(_LQ.get(c) or {}); q = q if q.get("tk") == tk else dict(t1=sh["t1"], tl=tl)
        ct = et(f.get("t") or sh["t1"] - 900); bought = f" (bought ≤{cents(f['px'])})" if f.get("px") else ""
        need = strike_txt(c, q, up, now); sp = spot_head(c, q.get("strike"))
        if 1 - sm >= REV_T and "flip" not in cw:
            cw.append("flip"); sh["lpx"], sh["lpt"] = round(sm, 3), now
            notify(f"🚨 {c}: {d} call in trouble, {d} at {cents(sm)} · {ct} call (the call stays {d})",
                   f"The {ct} call is BUY {d}{bought}: {need}\nIt is not changed and no new call is made. {d} is down to {cents(sm)} with {tl:.0f} min left; "
                   f"selling gets ~{cents(sb)}. Kalshi's price is calibrated: {d} at {cents(sm)} wins about that often.\n" + (f"Chart: {sp}" if sp else ""), 5, f"{WEB}/{K15[c].lower()}")
        elif sm < 0.50 and "risk" not in cw and "flip" not in cw:
            cw.append("risk")
            sh["lpx"], sh["lpt"] = round(sm, 3), now
            if "adv" in sh.get("volw", []) and sm >= 0.30 and not QUIET: continue      # 🌪️ swing-against push already gave this advice
            b = "<30" if sm < .3 else "30-50"; won, _ = VOL_ADV[(b, 0 if tl < 2 else 1 if tl < 5 else 2)]
            act = "HOLD (don't panic-sell)" if won > sb - fee(sb) + 0.01 else "SELL is slightly better" if won < sb - fee(sb) - 0.01 else "hold or sell: they've paid about the same"
            notify(f"⚠️ {c}: AT RISK, {d} down to {cents(sm)} · {ct} call",
                   f"The {ct} call was BUY {d}{bought}: {need}\nWith {tl:.0f} min left, calls in this spot still won {won:.0%}; selling now gets ~{cents(sb)}. 👉 {act}.\n"
                   + (f"Chart: {sp}" if sp else ""), 4, f"{WEB}/{K15[c].lower()}")
        elif sm >= 0.95 and tl >= 2 and "safe" not in cw and "flip" not in cw and not QUIET and live_ok():
            cw.append("safe"); sh["lpx"], sh["lpt"] = round(sm, 3), now
            notify(f"✅ {c}: HOLD TO THE END, winning ({cents(sm)}) · {ct} call",
                   f"The {ct} call was BUY {d}{bought}: {need}\n{tl:.0f} min left; it pays in full at the close. Selling now gets ~{cents(sb)}.\n"
                   + (f"Chart: {sp}" if sp else ""), 2)
        else:   # 📊 every ≥10¢ move on an open call (≥90 s apart): the live number, the 5-min forecast, hold or sell
            lp, lt = sh.get("lpx", f.get("px") or sm), sh.get("lpt", f.get("t") or 0)
            if QUIET or abs(sm - lp) < 0.10 or now - lt < 90 or tl < 1.5 or not live_ok(): continue
            sh["lpx"], sh["lpt"] = round(sm, 3), now
            pb = path5_txt(c, tk, dict(q, tl=tl), up) if q.get("tk") == tk else ""
            notify(f"📊 {c} {d} call {'up' if sm > lp else 'down'} to {cents(sm)} (was {cents(lp)}) · {tl:.0f} min left · {ct} call",
                   f"The {ct} call was BUY {d}{bought}: {need}\nSelling now gets ~{cents(sb)}; held to the close it pays $1 if right.\n"
                   + (pb + "\n" if pb else "") + (f"Chart: {sp}" if sp else ""), 3)
            continue


_RUN_T0 = time.time()


def live_ok(rsv=7):
    """Extra live pushes (📈 leans, 📊 moves, ⚡ spikes, ✅ safe) go out only while this run's push budget still covers
    every board, check-in, call and result left in the run (~6 h, ntfy.sh allows ~250/day per IP): calls never get starved."""
    left_w = max(0.0, (_RUN_T0 + 355 * 60 - time.time()) / 900)
    return E("KW_DAILY_PUSH", 240) - len(_PUSHED) > left_w * rsv + 5


HEAD_P, HEAD_M, HEAD_MV = E("KW_HEAD_P", 0.70), E("KW_HEAD_M", 0.62), E("KW_HEAD_MV", 0.03)
HEAD_COLS = ("t1", "c", "up", "px", "ms", "ps", "tl", "turn", "won")   # heads_log.csv.gz layout (never change)


def heads_up(L_, R, c, tk, q, p, mid, sh):
    """📈 Oil style early read (crypto, 2026-12-05: user wants more live forecasts of where it's heading, before the call):
    the model ≥70% and Kalshi ≥62¢ on the same side and Kalshi moving that way → one push with the cheaper early price,
    honest odds (Kalshi's price is calibrated) and the 5-min forecast. ↩️ when the lean turns. ≤3 per window."""
    now = time.time(); tl = q["tl"]; up = p >= 0.5; d = "UP" if up else "DOWN"
    if QUIET or tl < 5 or holiday_now(): return
    ps, ms = max(p, 1 - p), (mid if up else 1 - mid); mv = q.get("dmid3", 0.0) * (1 if up else -1)
    hs = sh.setdefault("heads", [])
    if (hs and hs[-1]["up"] == up) or len(hs) >= 3: return
    turn = bool(hs)
    if not (ps >= min(HEAD_P, CALL_T - 0.06) and ms >= min(HEAD_M, CALL_T - 0.12) and (turn or mv >= HEAD_MV)) or (mid >= 0.5) != up: return
    bp = buy_px(L_, tk, up, q)
    if bp > CALL_MAXP or not live_ok(): return
    hs.append(dict(up=up, px=round(bp, 3), ms=round(ms, 3), ps=round(ps, 3), tl=round(tl, 1), turn=int(turn), t=now))
    sr = setup_rate(R, c, p, mid, q, bp)
    body = [f"Early entry, not a ⭐ call yet (a call needs {CALL_T:.0%} on both the model and Kalshi): buy {d} ≤{cents(bp)}: " + strike_txt(c, q, up, now),
            f"Odds: Kalshi's price is calibrated, so {d} at {cents(ms)} wins about {ms:.0%} of the time; the model says {ps:.0%}"
            + (f"; 🧪 setups like this won {sr[0]:.0%} ({sr[3]}/{sr[1]})" if sr and sr[1] >= 30 else "") + ".",
            f"Cheaper than waiting for the call (calls come at ~85-90¢) but less sure. If it reaches {CALL_T:.0%} you get the ⭐ call push."]
    if turn: body.insert(0, f"↩️ The lean turned: it was {'DOWN' if up else 'UP'} at {cents(hs[-2]['ms'])} earlier this window.")
    if (sp := spot_head(c, q.get("strike"))): body.append(f"Chart (12 min): {sp}")
    try:
        if (z := zone_txt(c, q, up, now)): body.append(z)
    except Exception as e: print("zone_txt:", e, flush=True)
    if (pb := path5_txt(c, tk, q, up)): body.append(pb)
    notify(f"{'↩️' if turn else '📈'} {c}: {'lean TURNED ' if turn else 'trending '}{d} · Kalshi {cents(ms)}, model {ps:.0%} · early ≤{cents(bp)} · {et(q['t1'])}",
           "\n".join(body), 4, f"{WEB}/{K15[c].lower()}")


def spike_watch(L_, now):
    """⚡ Oil style 'SPIKE starting now': the coin itself (Coinbase, live) moves ≥2.5× its normal 5-min range.
    One push per coin per direction per window, with what it means for the Kalshi sides and any open call."""
    if not OIL or QUIET: return
    for tk, sh in list(L_.shown.items()):
        c = sh.get("c"); tl = (sh.get("t1", 0) - now) / 60; q = _LQ.get(c) or {}
        if not c or tl < 2 or q.get("tk") != tk: continue
        h = spot_head(c, q.get("strike"))
        if "⚡" not in h: continue
        upm = "spiking up" in h; k = "u" if upm else "d"; sk = sh.get("spk", "")
        if k in sk or not live_ok(): continue
        sh["spk"] = sk + k; bk = live_book(tk); f = sh.get("first"); d = "UP" if upm else "DOWN"
        um = (bk[0] + bk[1]) / 2 if bk else (q["bid"] + q["ask"]) / 2; sm = um if upm else 1 - um
        L = [f"{c} is moving fast {'up' if upm else 'down'} right now: {h}",
             f"Kalshi {d} side {cents(sm)} with {tl:.0f} min left: " + strike_txt(c, dict(q, t1=sh["t1"]), upm, now)]
        if f: L.append(f"Your {'UP' if f['up'] else 'DOWN'} call ({et(f.get('t') or now)}): this move {'helps' if f['up'] == upm else 'works AGAINST'} it.")
        if (pb := path5_txt(c, tk, q, upm)): L.append(pb)
        L.append("A spike is live information, not a call: it shows where the price is being pushed this minute.")
        notify(f"⚡ {c} SPIKE {d} starting now · {d} side {cents(sm)} · {tl:.0f} min left", "\n".join(L), 4, f"{WEB}/{K15[c].lower()}")


def arrow(q, up):
    """Kalshi's last-3-min move read toward the pick: ↗ +12 its way, ↘ −6 against, → flat, ⚡ fast (past, not a forecast); 🌪️ wild market."""
    k = q.get("dmid3", 0.0) * 100; w = " 🌪️" if wild_now(q.get("tk")) else ""
    if abs(k) < 2: return "→" + w
    return ("↗" if (k > 0) == up else "↘") + ("⚡" if abs(k) >= 8 else "") + w


def board_c(L_, R, preds, b, closed=(), res=None):
    swb, nob, newb = [], [], []
    pv = R.get("proven", {}); rows, bets, strong = [], [], []; early = False
    for c in [x for x in SHOW if x in preds]:
        p, mid, q, flow = preds[c]
        if not on("board", c): continue
        up = p >= 0.5; ps = p if up else 1 - p; ask = q["ask"] if up else 1 - q["bid"]; e = ps - ask - fee(min(max(ask, 0.01), 0.99))
        go = e >= EDGE and 0.03 < ask <= KMAX; d = "UP" if up else "DOWN"; kp = mid if up else 1 - mid
        if q.get("tk"): L_.shown[q["tk"]] = dict(c=c, t1=q["t1"], p=round(p, 4), mid=round(mid, 4), go=bool(go), ask=round(ask, 3), left=round(q["tl"]), v=3)
        ev0 = (note_call(L_.shown[q["tk"]], p, q["tl"], live_mid(q.get("tk"), mid), q.get("dmid1", 0.0), buy_px(L_, q["tk"], up, q),
                         setup_rate(R, c, p, mid, q, buy_px(L_, q["tk"], up, q))) if q.get("tk") else None)
        if q.get("tk"): ev0 = ev_fix(L_.shown[q["tk"]], ev0)
        dot = last_dot(L_, c); early |= q["tl"] > 12.5
        if go:
            bets.append(f"{c} {d}")
            rows.append(f"🟢 BET {c} {d} ≤ {cents(ask)} · {ps:.0%} vs K {kp:.0%}" + (" ✅tested" if pv.get(c) else " ⚠️untested"))
        else:
            if SELECT and CRYPTO and q.get("tk"):
                sh_ = L_.shown[q["tk"]]
                if ev0 == "new" or sh_.get("first"): strong.append(f"{c} {d}")
                if ev0 == "new": newb.append(f"{c} {d} ≤{cents(buy_px(L_, q['tk'], up, q))}")
                blk, scr = coin_block(L_, R, c, p, mid, q, ev0, sh_); rows += blk + scalp_sub(L_, c, q.get("tk"), scr); swb.append(scr); flow_of(L_, c, q.get("tk")); continue
            if SELECT:
                txt, kind = sel_row(c, ev0, L_.shown[q["tk"]], p, mid, q, L_) if q.get("tk") else (None, "none")
                if kind == "call": strong.append(f"{c} {d}")
                if ev0 == "new":
                    bp = buy_px(L_, q["tk"], up, q)
                    txt += f"\n   ↳ 💵 ≤{cents(bp)}" + sell_plan(bp, q["tl"], q["t1"]) + spread_note(q) + tested(L_.shown[q["tk"]].get("setup"))
                if txt: rows.append(txt)
                else: rows.append(f"🚫 {c} · don't buy · {'↑UP' if p >= 0.5 else '↓DOWN'} {arrow(q, p >= 0.5)}" + gated_txt(L_.shown.get(q.get("tk")) or {}, p, mid, q["tl"], c) + skip_why(L_, c, p, mid, q, L_.shown.get(q.get("tk")) or {}))
                if (pn := pattern_note(L_, c, q, q.get("tk"))): rows.append("   ↳ " + pn)
                try:
                    if (pj_ := proj_sub(c, q)): rows.append("   ↳ " + pj_)
                except Exception as e: print("proj_sub:", e, flush=True)
                if (pb := path5_txt(c, q.get("tk"), q, ((L_.shown.get(q.get("tk")) or {}).get("first") or {}).get("up", p >= 0.5))): rows.append("   ↳ " + pb)
                sl = scalp_row(L_, R, c, q, q.get("tk")); rows += scalp_sub(L_, c, q.get("tk"), sl)
                if sl: swb.append(sl)
                if txt and (fn := flow_note(flow_of(L_, c, q.get("tk")), up)): rows.append(fn)
                elif not txt: flow_of(L_, c, q.get("tk"))
                continue
            if ps >= STRONG: strong.append(f"{c} {d}")
            rows.append(f"{mark(ps)} {c} {d} {ps:.0%} · K {kp:.0%} {arrow(q, up)}" + (" · toss-up" if TIERS and ps < TOSS else "") + (f" · last {dot}" if dot != "⚪" else ""))
        if (fn := flow_note(flow_of(L_, c, q.get("tk")), up)): rows.append(fn)
        wv, lw = q.get("wave"), q.get("low")
        if wv and wv["ok"] and (R.get("wave") or {}).get("proven", {}).get(c):
            rows.append(f"   🌊 wave BUY {wv['side'].split()[0]} {cents(wv['ask'])} → sell {cents(wv['tgt'])}")
        if lw and lw["ok"]: rows.append(f"   🚀 cheap BUY {lw['side'].split()[0]} {cents(lw['ask'])} → sell {cents(lw['tgt'])}")
    if not rows and not nob and not swb: return
    R_ = results_c(L_, b - 900, res, send=False) if res else None
    rec, line = wl_line(L_)
    head = ([x for x in [last_line(L_)] if x] + scoreboard(L_) if SELECT else [x for x in (last_line(L_), line) if x]) if not R_ else \
        [f"🎯 Last window {et(b - 1800)}–{et(b - 900)}: " + (f"{R_[0]}/{R_[1]} {'calls ' if SELECT else ''}right" if R_[1] else "no calls")] + R_[2] + [""] + R_[3] + ["", f"━━ ⏱ {et(b)} window ━━"]
    pass
    if nob: rows.append("🚫 Don't buy: " + ", ".join(nob))
    rows = ([hb] if (hb := holiday_banner()) else []) + rows     # each market's 💸 scalp line sits under its call
    if closed: rows.append("Closed: " + ", ".join(closed))
    if SELECT: rows = arrange(rows)
    tail = [(f"⭐ CALL = ≥{STRONG:.0%} sure (backtest ~87% right, ~92% at the final call) · ⏸ = under {STRONG:.0%}, no call · " if SELECT else
             f"⭐ ≥{STRONG:.0%} sure (~87% right) · 🔹 {TOSS:.0%}-{STRONG:.0%} · ⚪ toss-up · " if TIERS else "% = chance it settles that way · ")
            + f"↗ Kalshi moving its way · 🟢 BET = beats K's price by {EDGE * 100:.0f}+ after fees"]
    pick = ("🟢 BET " + ", ".join(bets)) if bets else ("⭐ BUY " + ", ".join(strong)) if strong else ("don't buy yet" if SELECT else "no strong picks")
    lead = ((f"{'✅' if R_[0] == R_[1] else '🎯'} {R_[0]}/{R_[1]} {'calls ' if SELECT else ''}last · " if R_[1] else "no calls last · ") if R_ else "")
    if SELECT: tail = [LEGEND]
    if OIL and SELECT:
        notify((f"⭐ BUY {', '.join(newb)} · " if newb else lead) + f"All coins {et(b)}–{et(b + 900)} · skip list & in play" + (f" · today {rec}" if rec else ""),
               "\n".join(head + ([""] if head else []) + rows + [""] + tail), 5 if newb else 4 if strong else 3); return
    notify(f"{lead}📈 {et(b)} calls · {pick}" + (f" · today {rec}" if rec else "") + f" ({SESS_NAME[session(time.time())]})",
           "\n".join(head + ([""] if head else []) + rows + [""] + tail), 4 if strong else 2)


SCALP_MAX, SCALP_EDGE = E("KW_SCALP_MAX", 0.15), E("KW_SCALP_EDGE", 0.05)   # side at ≤15¢ that live spot says is worth 5¢+ more


SCALP_JUMP, SCALP_TLMIN, SCALP_SIM = E("KW_SCALP_JUMP", 0.12), E("KW_SCALP_TLMIN", 6), E("KW_SCALP_SIM", 0.40)
SCALP_SHADOW = E("KW_SCALP_SHADOW", 1) == 1   # shadow test: record every ≤15¢ setup live, push nothing, until proven
SCALP_HIST = 0.29   # history: ≤15¢ sides with 6-13 min left reached entry+12¢ at a minute close ~29% of the time (lower bound)


def scalp_check(L_, c, q, live=None):
    """Bounce trade: a side at ≤15¢ with 6+ min left whose spike to entry+12¢ the spot simulation rates ≥50% likely.
    One per window per coin. Against a locked ⭐ call it is still allowed (locks can slip) but flagged bounce-only."""
    if not CRYPTO or None in (q.get("spx"), q.get("ssv"), q.get("strike")) or not (SCALP_TLMIN <= q["tl"] <= 13): return None
    if any(x["tk"] == q["tk"] for x in L_.scalps): return None
    bid, ask_ = live or (q["bid"], q["ask"]); sh = L_.shown.get(q["tk"]) or {}; f = sh.get("first")
    best = None
    for up, ask in ((True, ask_), (False, 1 - bid)):
        if not (0.02 <= ask <= SCALP_MAX): continue
        tg = round(min(ask + SCALP_JUMP, 0.99), 2); sv = max(q["ssv"], 1e-5); h0 = math.sqrt(max(q["tl"] - 0.5, 0.25))
        mu = min(max((bid + ask_) / 2, 0.005), 0.995)                       # start the walk where Kalshi's price is
        s0 = q["strike"] * math.exp(NormalDist().inv_cdf(mu) * sv * h0)
        sp_fair = float(ncdf(math.log(q["spx"] / q["strike"]) / (sv * h0)))   # spot's own view of the side
        spside = sp_fair if up else 1 - sp_fair
        if not SCALP_SHADOW and spside < ask - 0.02: continue               # live spot is against the bounce: skip
        p, eta, pw = spike_sim(s0, q["strike"], sv, q["tl"], up, tg, n=3000, seed=int(q["t1"]) % 9973)
        if not SCALP_SHADOW and (p < SCALP_SIM or eta is None): continue
        hist = SCALP_HIST; cost = ask + fee(ask); be = cost / (tg - fee(tg))
        cand = dict(t=time.time(), c=c, tk=q["tk"], up=up, entry=round(ask, 2), tgt=tg, sim=round(p, 3), hist=hist, be=round(be, 3),
                    eta=round(eta, 1) if eta is not None else None, t1=q["t1"], tl=round(q["tl"], 1), best=round(ask, 2), open=True,
                    spot=round(spside, 3), hr=datetime.now(ET).hour, t_hit=None,
                    against=bool(f and f["up"] != up), call=("UP" if f["up"] else "DOWN") if f else None)
        if best is None or p > best["sim"]: best = cand
    return best


def daily_scorecard():
    """Once a day: the calls and the scalp test graded against what actually happened (24 h and 7 days)."""
    d = read_gz(f"{DATA}/calls_log.csv.gz")
    if not len(d): return None
    d = d.drop_duplicates(["t1", "c"]); now = time.time(); L = []
    f_ = lambda a: np.ceil(7 * np.clip(a, .01, .99) * (1 - np.clip(a, .01, .99)) - 1e-9) / 100
    def block(x, nm):
        if not len(x): return [f"{nm}: no calls"]
        px = pd.to_numeric(x.px, errors="coerce").fillna(x.ps); cost = px + f_(px); best = pd.to_numeric(x.best, errors="coerce").fillna(0)
        tp = best >= 0.95 - 1e-9; held = (x.won - cost).sum(); tpp = np.where(tp & (px < .95), .95 - f_(.95), x.won) - cost
        out = [f"{nm}: {int(x.won.sum())}-{int(len(x) - x.won.sum())} ({x.won.mean():.0%}) · avg paid {px.mean() * 100:.0f}¢ · 95¢ take-profit hit {tp[px < .95].mean():.0%}",
               f"   result per contract: held to close {held * 100:+.0f}¢ · selling at 95¢ when hit {tpp.sum() * 100:+.0f}¢"]
        sc = pd.to_numeric(x.setup, errors="coerce")
        if sc.notna().sum() >= 10: out.append(f"   setup score said {sc.mean():.0%} → actual {x.won[sc.notna()].mean():.0%} (honest if close)")
        return out
    L += block(d[d.t1 > now - 86400], "Calls 24h") + block(d[d.t1 > now - 7 * 86400], "Calls 7d")
    w7 = d[d.t1 > now - 7 * 86400]
    if len(w7): L.append("By coin 7d: " + " · ".join(f"{c} {int(g.won.sum())}-{int(len(g) - g.won.sum())}" for c, g in w7.groupby("c")))
    rv = w7[w7.rev == 1]
    if len(rv): L.append(f"🚨 Reversal alerts 7d: {len(rv)} · the original call still won {rv.won.mean():.0%}")
    if CRYPTO and (ss := scalp_shadow_txt()): L.append(ss)
    return L


def scalp_shadow_txt():
    """Shadow test so far: how often ≤15¢ sides reached +12¢ (sellable bid, checked every 4 s) and what it would have paid."""
    d = read_gz(f"{DATA}/scalp_log.csv.gz")
    if not len(d) or "tgt" not in d: return "💸 Scalp shadow test: no setups recorded yet"
    hit = d.best >= d.tgt - 1e-9; cost = d.entry + d.entry.map(lambda a: fee(min(max(a, .01), .99)))
    pnl = np.where(hit, d.tgt - d.tgt.map(lambda a: fee(min(max(a, .01), .99))), d.won) - cost
    s = f"💸 Scalp shadow test ({len(d)} setups, no pushes): reached +12¢ {hit.mean():.0%} · would have paid {pnl.sum() / cost.sum():+.0%}"
    if "sim" in d and len(d) >= 40:
        hi = d.sim >= 0.40; s += f" · when sim ≥40%: reached {hit[hi].mean():.0%} of {hi.sum()}"
    return s


def scalp_txt(L_):
    s_ = [x for x in L_.scalps if x["t"] > _today() and not x.get("open")]
    if not s_: return ""
    ht = sum(x["best"] >= x.get("tgt", x["entry"] + 0.12) - 1e-9 for x in s_)
    pnl = sum((x.get("tgt", x["entry"] + .12) - fee(x.get("tgt", x["entry"] + .12)) if x["best"] >= x.get("tgt", x["entry"] + .12) - 1e-9 else x.get("won", 0))
              - x["entry"] - fee(x["entry"]) for x in s_)
    return (f"💸 Scalps today: {len(s_)} · hit the sell target {ht} ({ht / len(s_):.0%}) · avg best bounce "
            f"{np.mean([x['best'] - x['entry'] for x in s_]) * 100:+.0f}¢ · result if you sold at target / else held: {pnl * 100:+.0f}¢ per contract total")


# ---------------- live feeds: Kalshi order book every ~2 s + Coinbase spot stream (both public, no account) ----------------
_BOOK, _LSPOT, _CUR, _TICKS = {}, {}, {}, []   # tk -> (ts, yes bid, yes ask, bid qty, ask qty) · coin -> (ts, px) · coin -> ticker
_BH, _SH = {}, {}   # tk -> recent book snapshots (2-3 s apart, ~5 min) · coin -> recent coin prices (1/s, ~6 min): the tick scalp model's inputs
BOOK_EVERY = E("KW_BOOK_S", 2.0)


def parse_book(j):
    """Kalshi order book -> (best YES bid, best YES ask, sizes). YES ask = 1 − best NO bid."""
    ob = (j or {}).get("orderbook_fp") or (j or {}).get("orderbook") or {}
    def lv(k):
        if ob.get(f"{k}_dollars"): return [(float(p), float(q)) for p, q in ob[f"{k}_dollars"]]
        return [(float(p) / 100, float(q)) for p, q in (ob.get(k) or [])]
    y, n = lv("yes"), lv("no")
    if not y and not n: return None
    yb = max(y) if y else (None, 0.0); nb = max(n) if n else (None, 0.0)
    return yb[0], (round(1 - nb[0], 4) if nb[0] is not None else None), yb[1], nb[1]


def book_one(c, tk):
    """One market's order book (top 3 levels) → live book, scalp-model buffer and the tick log."""
    try:
        with _LOCK:
            w = 1 / RPS - (time.time() - _LAST[0])
            if w > 0: time.sleep(w)
            _LAST[0] = time.time()
        r = requests.get(f"{API}/markets/{tk}/orderbook", params={"depth": 3}, timeout=5)
        b = parse_book(r.json()) if r.status_code == 200 else None
        if b and b[0] is not None and b[1] is not None:
            now = time.time(); _BOOK[tk] = (now, *b)
            _BH.setdefault(tk, deque(maxlen=150)).append((now, b[0], b[1], b[2], b[3]))
            sp = _LSPOT.get(c); _TICKS.append((round(now, 1), c, tk, b[0], b[1], int(b[2]), int(b[3]),   # commodities too:
                                               sp[1] if sp and now - sp[0] < 10 else None))  # second-level late-pop research
    except Exception as e: print("book:", tk, e, flush=True)


def book_loop():
    """Every market's order book fetched together (in parallel, still under the request-rate limit) every BOOK_EVERY s,
    so all cards, scalps and swing alerts compare the same moment across markets."""
    with ThreadPoolExecutor(max_workers=10) as ex:
        while True:
            t0 = time.time()
            list(ex.map(lambda ct: book_one(*ct), list(_CUR.items())))
            time.sleep(max(0.2, BOOK_EVERY - (time.time() - t0)))


def spot_stream():
    """Coinbase public ticker stream: the coin's price to the second (Kalshi settles on an index Coinbase is part of)."""
    import websocket
    rev = {v: k for k, v in SPOT.items() if v}
    while True:
        try:
            ws = websocket.create_connection("wss://ws-feed.exchange.coinbase.com", timeout=30)
            ws.send(json.dumps({"type": "subscribe", "product_ids": list(rev), "channels": ["ticker"]}))
            while True:
                m = json.loads(ws.recv())
                if m.get("type") == "ticker" and m.get("product_id") in rev:
                    cc, nw = rev[m["product_id"]], time.time(); _LSPOT[cc] = (nw, float(m["price"]))
                    h_ = _SH.setdefault(cc, deque(maxlen=400))
                    if not h_ or nw - h_[-1][0] >= 1: h_.append((nw, float(m["price"])))
        except Exception as e: print("spot stream:", e, flush=True); time.sleep(5)


def flush_ticks():
    if not _TICKS: return
    rows, _TICKS[:] = list(_TICKS), []
    p = f"{DATA}/ticks.csv.gz"; os.makedirs(DATA, exist_ok=True)
    pd.DataFrame(rows, columns=["ts", "c", "tk", "yb", "ya", "qb", "qa", "spot"]).to_csv(p, mode="ab", index=False, header=not os.path.exists(p), compression="gzip")


def live_book(tk, maxage=6):
    b = _BOOK.get(tk)
    return (b[1], b[2]) if b and time.time() - b[0] < maxage else None


def buy_px(L_, tk, up, q):
    """Price to pay right now for a side: the live order book (≤6 s old), else the trade feed, else the last minute's."""
    bk = live_book(tk); kk = L_.T.get(tk)
    bid, ask = bk if bk else (kk.bid, kk.ask) if kk and kk.fresh(time.time()) else (q["bid"], q["ask"])
    return min(max(ask if up else 1 - bid, 0.01), 0.99)


def side_name(up): return "UP" if up else "DOWN"


def spread_note(q):
    """Commodity books are thinner (palladium/platinum median spread 3¢ vs crypto 1¢): flag a wide one."""
    sp = q["ask"] - q["bid"]
    return " · limit only" if sp >= 0.03 else ""


CHECKS = ((11, 10.4, 11.6), (8, 7.4, 8.6), (5, 4.4, 5.6))   # compact mode: check-ins every 3 min (final call at ~3)
# ⏱ research_timing.py (2026-12-05; crypto 101 days, crypto9 70 days, both halves agree): inside a window Kalshi swings in
# three bursts — the opening shuffle (14→12 min left: most flips, many coins at once), a middle burst (10→8: big ≥15¢
# moves jump from ~14% to ~17% of minutes) and the late burst (5→1: the most big moves, ~19%, and a ≥80¢ favorite is
# likeliest to fall under 50¢). Calm stretches: 12→10 and 7→5. No hour of the day or quarter stood out in both halves.
# Oil style sheets sit in the calm just BEFORE each burst: opening ~13 (after the shuffle), ~11 (before the middle
# burst), ~7 (after it), final ~5 (the last minute a new call can come, right before the late burst). 4 sheets, not 5.
if OIL:
    CHECKS = ((11, 10.4, 11.6), (7, 6.4, 7.6))
FINAL_TL = (4.5, 5.4) if OIL else (3, 4.2)
OPEN_TL = 13.5 if OIL else 14.6


def update9_c(L_, R, upd, b):
    """Check-in: what changed since the last push for this window (calls made, dropped, flipped)."""
    rows, same, calls, newc, swl, leans = [], [], [], [], [], []; nch = nflip = 0; left = None; link = None
    for c in [x for x in SHOW if x in upd]:
        p, mid, q, flow = upd[c]; sh = L_.shown.get(q.get("tk"))
        if not sh or not on("board_update", c): continue
        left = q["tl"] if left is None else left
        up = p >= 0.5; d = "UP" if up else "DOWN"; ps = p if up else 1 - p; ask = q["ask"] if up else 1 - q["bid"]
        e = ps - ask - fee(min(max(ask, 0.01), 0.99)); go = e >= EDGE and 0.03 < ask <= KMAX
        p0, go0 = sh.get("p9", sh["p"]), sh.get("go9", sh["go"])           # vs the last push for this window
        b_up = p0 >= 0.5; ps0 = p0 if b_up else 1 - p0; flip = b_up != up
        L_.shown[q["tk"]].update(p9=round(p, 4), mid9=round(mid, 4), go9=bool(go), ask9=round(ask, 3))
        if SELECT:
            sh = L_.shown[q["tk"]]; bpx = buy_px(L_, q["tk"], up, q)
            lm = live_mid(q.get("tk"), mid); ev_ = ev_fix(sh, note_call(sh, p, q["tl"], lm, q.get("dmid1", 0.0), bpx, setup_rate(R, c, p, lm, q, bpx))); f = sh.get("first")
            if CRYPTO:
                if f: calls.append(f"{c} {'UP' if f['up'] else 'DOWN'}{'🐋' if whale_tag(L_, q.get('tk'), f['up']) else ''}")
                elif ev_ != "new": leans.append(f"{c} {'↑' if up else '↓'}{ps:.0%}")
                if ev_ == "new": newc.append(f"{c} {d}{'🐋' if whale_tag(L_, q.get('tk'), up) else ''} ≤{cents(bpx)}"); link = link or f"{WEB}/{K15[c].lower()}"; nch += 1
                if ev_ in ("flip", "against"): nflip += 1
                blk, scr = coin_block(L_, R, c, p, mid, q, ev_, sh); rows += blk + scalp_sub(L_, c, q.get("tk"), scr); swl.append(scr); continue
            txt, kind = sel_row(c, ev_, sh, p, mid, q, L_)
            if f: calls.append(f"{c} {'UP' if f['up'] else 'DOWN'}{'🐋' if whale_tag(L_, q['tk'], f['up']) else ''}")
            elif ev_ != "new": leans.append(f"{c} {'↑' if up else '↓'}{ps:.0%}")
            if ev_ == "new":
                bp = buy_px(L_, q["tk"], up, q); txt += f"\n   ↳ 💵 ≤{cents(bp)}" + sell_plan(bp, q["tl"], q["t1"]) + spread_note(q) + tested(sh.get("setup"))
                newc.append(f"{c} {d}{'🐋' if whale_tag(L_, q['tk'], up) else ''} ≤{cents(bp)}"); link = link or f"{WEB}/{K15[c].lower()}"
            if txt: rows.append(with_trend(txt, trend_txt(sh, p, mid))); nch += int(ev_ == "new"); nflip += int(kind == "warn")
            else: rows.append(f"🚫 {c} · don't buy · {'↑UP' if p >= 0.5 else '↓DOWN'} {arrow(q, p >= 0.5)}" + trend_txt(sh, p, mid) + gated_txt(sh, p, mid, q["tl"], c) + skip_why(L_, c, p, mid, q, sh))
            if (pn := pattern_note(L_, c, q, q.get("tk"))): rows.append("   ↳ " + pn)
            if (pb := path5_txt(c, q.get("tk"), q, (sh.get("first") or {}).get("up", p >= 0.5))): rows.append("   ↳ " + pb)
            sl = scalp_row(L_, R, c, q, q.get("tk")); rows += scalp_sub(L_, c, q.get("tk"), sl)
            if sl: swl.append(sl)
            if go and not go0: rows.append(f"🟢 {c} now BET ≤ {cents(ask)}")
            continue
        if flip:
            rows.append(f"⚡ {c} FLIPPED → {d} {ps:.0%} (was {'UP' if b_up else 'DOWN'} {ps0:.0%})"); nflip += 1; nch += 1
        elif go != go0 or abs(ps - ps0) >= 0.05 or mark(ps) != mark(ps0):
            rows.append(f"{mark(ps)} {c} {d} {ps0:.0%} → {ps:.0%} {arrow(q, up)}" + (" · now 🟢 BET ≤ " + cents(ask) if go and not go0 else " · BET off" if go0 and not go else ""))
            nch += 1
        else: same.append(f"{c} {d} {ps:.0%}")
    if not rows and not same: return
    if same: rows.append(("🚫 Don't buy: " if SELECT else "Same: ") + (", " if SELECT else " · ").join(same))
    rows = ([hb] if (hb := holiday_banner()) else []) + rows     # each market's 💸 scalp line sits under its call
    m = f"{round(left)} min left" if left is not None else ""
    if SELECT:
        # every check-in pushes (2026-12-03: skipping quiet ones left whole windows silent after the opening board);
        # with no call the title says where each market is leaning, so the lock screen still tells you something
        head = ("🔒 " + ", ".join(calls)) if calls else "no call yet"
        if leans: head += " · leaning " + ", ".join(leans[:6])
        rows = arrange(rows) + ([""] + [tl_] if (tl_ := today_line(L_)) else []); head += lag_head(rows)
        if newc: notify(f"⭐ BUY {', '.join(newc)} · {m} · {et(b)}" + (f" · {head}" if calls and len(calls) > len(newc) else ""), "\n".join(rows), 5, link)   # lock-screen first: urgent
        elif nflip: notify(f"🚨 {et(b)} · {m} · {nflip} call in trouble · {head}", "\n".join(rows), 4)
        else: notify(f"🔄 {et(b)} · {m} · {head}", "\n".join(rows), 3 if calls else 2)
    else:
        notify(f"🔄 {et(b)} window · " + (f"{nflip} flipped" if nflip else f"{nch} changed" if nch else "no changes") + f" ({m})", "\n".join(rows), 2)


def heads_txt(L_, rows):
    """'📈 Early leans today 7-3 (Kalshi priced them ~70%)' — graded from heads_log + this window's rows."""
    hl = getattr(L_, "hd", None)
    if hl is None:
        d = read_gz(f"{DATA}/heads_log.csv.gz"); hl = L_.hd = [] if not len(d) else [(float(a), int(b), float(m)) for a, b, m in zip(d.t1, d.won, d.ms)]
        rows = ()   # settle already wrote this window's leans to the log
    for r in rows:
        for h_ in r.get("heads") or []: hl.append((float(r["t1"]), int(h_["up"] == bool(r["up"])), h_["ms"]))
    t = [x for x in hl if x[0] > _today()]
    if not t: return ""
    w = sum(x[1] for x in t); return f"📈 Early leans today {w}-{len(t) - w} (Kalshi priced them ~{np.mean([x[2] for x in t]):.0%})"


def results_c(L_, t1, rows, send=True):
    L = []; n = k = 0
    for r in sorted(rows, key=lambda r: SHOW.index(r["c"]) if r["c"] in SHOW else 99):
        if not on("pred_results", r["c"]): continue
        up = r["p"] >= 0.5; d = "UP" if up else "DOWN"; ok = up == bool(r["up"]); ps = max(r["p"], 1 - r["p"]); end = "UP" if r["up"] else "DOWN"
        if SELECT:
            f = r.get("first"); sw = r.get("sw")
            if FIRST_ONLY and r.get("v") != 3:
                L.append(f"➖ {r['c']} went {end} (window started before the locked-call rule: not counted)"); continue
            if not f:
                if r.get("v", 0) < 2 and (cr := call_r(r)) is not None:   # pushed before first-call tracking: old rule
                    ok = bool(cr[0]); n += ok; k += 1; L.append(f"{'✅' if ok else '❌'} {r['c']} ⭐ ({cr[1]} call)" + ("" if ok else f" → went {end}")); continue
                lok, path = lean_grade(L_, t1, r)
                L.append(f"➖ {r['c']} no buy · leaned {path}, ended {end} {'✓' if lok else '✗'}" + (" (flipped = L)" if "→" in path else "")); continue
            lok, path = lean_grade(L_, t1, r)
            cr = call_r(r); ok = bool(cr[0]); n += ok; k += 1
            if cr[1] == "final":
                fp = r["p5"]; s_ = f"{'✅' if ok else '❌'} {r['c']} {'UP' if fp >= 0.5 else 'DOWN'}"
            else:
                fd = "UP" if f["up"] else "DOWN"
                s_ = f"{'✅' if ok else '❌'} {r['c']} {fd}"
                if OIL and f.get("px"):
                    co = f["px"] + fee(f["px"]); s_ += f" · {et(f['t']) + ' call · ' if f.get('t') else ''}bought ≤{cents(f['px'])} → {'RIGHT, WON' if ok else 'WRONG, LOST'} ({(ok - co) / co:+.0%} on stake)"
            if not lok and "→" in path: s_ += f" · leaned {path} this window (lean L)"
            if r.get("go"): s_ += f" · BET ≤ {cents(r['ask'])} {'WON' if (r['p'] >= 0.5) == bool(r['up']) else 'LOST'}"
            L.append(s_); continue
        n += ok; k += 1
        s = f"{'✅' if ok else '❌'} {r['c']} {d} {ps:.0%} {mark(ps)}" + ("" if ok else f" → went {end}")
        if r.get("go"): s += f" · BET ≤ {cents(r['ask'])} {'WON' if ok else 'LOST'}"
        if "p9" in r and (r["p9"] >= 0.5) != up: s += f" · {'check-in' if COMPACT else '9m'} switched {'✓' if (r['p9'] >= 0.5) == bool(r['up']) else '✗'}"
        if "p5" in r and (r["p5"] >= 0.5) != up: s += f" · final {'UP' if r['p5'] >= 0.5 else 'DOWN'} {'✓' if (r['p5'] >= 0.5) == bool(r['up']) else '✗'}"
        L.append(s)
    if not L: return None
    rec, line = wl_line(L_); since = _today(); w = [x for x in L_.wl if x[0] > since]
    if SELECT:
        cw = [(x[1], call_wl(x)) for x in w]; cw = [(c, z) for c, z in cw if z is not None]
        per = " · ".join(f"{c} {sum(z for cc, z in cw if cc == c)}-{sum(1 - z for cc, z in cw if cc == c)}" for c in SHOW if any(cc == c for cc, _ in cw))
    else:
        per = " · ".join(f"{c} {sum(x[2] for x in w if x[1] == c)}-{sum(1 - x[2] for x in w if x[1] == c)}" for c in SHOW if any(x[1] == c for x in w))
    if SELECT:
        sw_ = [] if SCALP_SHADOW else [x for x in L_.scalps if not x.get("open") and int(round(x["t1"])) == int(t1)]
        L += [f"💸 Scalp {x['c']} {'UP' if x['up'] else 'DOWN'} @ {cents(x['entry'])} → best {cents(x['best'])} ({(x['best'] - x['entry']) * 100:+.0f}¢)"
              + (f" ✅ hit the {cents(x.get('tgt', x['entry'] + .12))} target" if x["best"] >= x.get("tgt", x["entry"] + .12) - 1e-9 else f" ❌ missed the {cents(x.get('tgt', x['entry'] + .12))} target")
              + (" · settled its way" if x.get("won") else "") for x in sw_]
        L += [f"💸 {x['c']} {'UP' if x['up'] else 'DOWN'} {cents(x['entry'])} → {cents(x['tgt'])} {'✅ popped' if x['hit'] else '❌ no pop'}"
              for x in L_.scalpc if not x.get("open") and int(round(x["t1"])) == int(t1)]
        L += [f"🎯 {x['c']} {'UP' if x['up'] else 'DOWN'} {cents(x['px'])} bounce {'✅ WON $1' if x['won'] else '❌'}" for x in getattr(L_, "bnc", []) if "won" in x and int(round(x["t1"])) == int(t1)]
        L += [f"🔐 {x['c']} {'UP' if x['up'] else 'DOWN'} {cents(x['px'])} lock {'✅' if x['won'] else '❌ flipped'}" for x in getattr(L_, "locks", []) if "won" in x and int(round(x["t1"])) == int(t1)]
        L += [f"🪙 {x['c']} {'UP' if x['up'] else 'DOWN'} 1¢ watch: bounced to {cents(x['best'])} {'✅' if x['best'] >= 0.05 - 1e-9 else '· no bounce'}" for x in getattr(L_, "penny", []) if "won" in x and int(round(x["t1"])) == int(t1)]
        L += [f"⏰ {x['c']} {'UP' if x['side'] else 'DOWN'} {cents(x['px'])} ({hr_txt(x['h'])} pattern) {'✅' if x['won'] else '❌'}" for x in L_.pat if "won" in x and int(round(x["t1"])) == int(t1)]
        L += [f"{'🔐 ' + r['c'] + ' lock forming' if k_ == 'lf' else '🔄 ' + r['c'] + ' projected flip'} {'UP' if x_['up'] else 'DOWN'} ≤{cents(x_['px'])} "
              f"{'✅' if x_['up'] == bool(r['up']) else '❌'}" for r in rows for k_ in ("lf", "pf") if (x_ := r.get(k_))]
        L += [f"{'↩️' if h_.get('turn') else '📈'} {r['c']} early lean {'UP' if h_['up'] else 'DOWN'} ≤{cents(h_['px'])} {'✅' if h_['up'] == bool(r['up']) else '❌'}"
              for r in rows for h_ in r.get("heads") or []]
        if (ht := heads_txt(L_, rows)): L.append(ht)
        tail = [line, lock_txt(L_), lean_line(L_), scalpc_txt(L_), pat_txt(L_)] + market_wl(L_) + ([calls_by_pct(L_)] if ADAPT else []) + ["", LEGEND]
        if not send: return n, k, L, [x for x in tail if x and x != LEGEND]   # bundled push adds the key once, at the bottom
        if OIL:
            notify(f"W/L {et(t1 - 900)}–{et(t1)}: ✅ {n} right, ❌ {k - n} wrong" + (f" · today {rec}" if rec else ""),
                   "\n".join(L + [""] + [x for x in tail if x and x != LEGEND]), 3); return None
        notify((f"{'✅' if n == k else '🎯'} {n}/{k} calls right" if k else "no calls") + f" · {et(t1 - 900)}–{et(t1)}" + (f" · today {rec}" if rec else ""),
               "\n".join(L + [""] + [x for x in tail if x]), 2)
        return None
    tail = [line, switch_txt(w) if SELECT else tiers_txt(w), (f"🏁 Final calls ({'3-4' if COMPACT else '5'} min left): {u5}" if (u5 := u5_txt(L_)) else ""), per,
            f"🟢 Bets today: {bets_txt(L_)}" + (f" · {'last check-in' if COMPACT else '9-min updates'} {u}" if (u := u9_txt(L_)) else "")]
    if SELECT: tail = tail + ["", LEGEND]
    if not send: return n, k, L, [x for x in tail if x and x != LEGEND]
    notify((f"{'✅' if n == k else '🎯'} {n}/{k} {'calls ' if SELECT else ''}right" if k else "no calls") + f" · {et(t1 - 900)}–{et(t1)}" + (f" · today {rec}" if rec else ""),
           "\n".join(L + [""] + [x for x in tail if x]), 2)


# ---------------- live market flow (shown on pushes + logged for the self-check; not in the model until it proves itself) ----------------
_FLOW = {}


def spot_flow(c):
    """Coinbase, refreshed ≤ once a minute: spot volume last 3 min vs the hour's normal, and the share bought by takers."""
    if not CRYPTO or not SPOT.get(c): return {}
    hit = _FLOW.get(c)
    if hit and time.time() - hit[0] < 50: return hit[1]
    out = {}
    try:
        base = f"https://api.exchange.coinbase.com/products/{SPOT[c]}"
        cd = requests.get(base + "/candles", params=dict(granularity=60), timeout=10).json()[:63]   # newest first: [t, low, high, open, close, vol]
        v = [float(x[5]) for x in cd[1:]]                                                       # skip the minute still forming
        if len(v) >= 30:
            n3 = sum(v[:3]); norm = np.median([sum(v[i:i + 3]) for i in range(3, len(v) - 2, 3)])
            if norm > 0: out["volx"] = round(float(n3 / norm), 2)
        tr = requests.get(base + "/trades", params=dict(limit=1000), timeout=10).json()
        t0 = time.time() - 180; b = s_ = 0.0
        for x in tr:
            if ts_of(x["time"]) < t0: continue
            q = float(x["size"]) * float(x["price"])
            if x["side"] == "sell": b += q      # Coinbase 'side' is the maker's: maker sell = taker BUY
            else: s_ += q
        if b + s_ > 0: out.update(buy=round(b / (b + s_), 3), usd3=round(b + s_))
    except Exception as e: print("spot flow:", c, e, flush=True)
    _FLOW[c] = (time.time(), out); return out


def kflow(L_, tk):
    """Kalshi trades in this window, last 3 min: $ traded and the share taking YES (UP)."""
    k = L_.T.get(tk)
    if not k: return {}
    t0 = time.time() - 180; y = n = 0.0
    for ts, sd, usd in k.tr:
        if ts >= t0: y, n = (y + usd, n) if sd > 0 else (y, n + usd)
    return dict(kusd=round(y + n), kyes=round(y / (y + n), 3)) if y + n > 0 else {}


def flow_note(f, up):
    """Short line only when the flow is notable, read toward the pick's side."""
    bits = []
    if f.get("volx") and f["volx"] >= 2: bits.append(f"spot vol {f['volx']:.1f}x")
    if f.get("buy") is not None and abs(f["buy"] - 0.5) >= 0.15:
        sh = f["buy"] if up else 1 - f["buy"]; bits.append(f"spot {'buyers' if f['buy'] > 0.5 else 'sellers'} {max(f['buy'], 1 - f['buy']):.0%} ({'with' if sh > 0.5 else 'against'} pick)")
    if f.get("kusd", 0) >= 2000 and abs(f.get("kyes", 0.5) - 0.5) >= 0.2:
        ky = f["kyes"]; bits.append(f"Kalshi ${f['kusd'] / 1e3:.0f}k/3m {max(ky, 1 - ky):.0%} on {'UP' if ky > 0.5 else 'DOWN'}")
    return ("   🔊 " + " · ".join(bits)) if bits else ""


def flow_of(L_, c, tk):
    f = {**spot_flow(c), **kflow(L_, tk)}
    if tk in L_.shown and f: L_.shown[tk].setdefault("flow", {}).update({k: v for k, v in f.items()})
    return f


def final_c(L_, R, fin, b):
    """~5 min before the close: the last call (the most accurate checkpoint the scanner posts)."""
    if not on("board_update"): return
    rows, strong, newf, swf, leans = [], [], [], [], []
    for c in [x for x in SHOW if x in fin]:
        p, mid, q, flow = fin[c]; tk = q.get("tk"); sh = L_.shown.get(tk)
        if not sh or not on("board_update", c): continue
        up = p >= 0.5; d = "UP" if up else "DOWN"; ps = p if up else 1 - p; kp = mid if up else 1 - mid
        L_.shown[tk].update(p5=round(p, 4), mid5=round(mid, 4)); bpx = buy_px(L_, tk, up, q); lm = live_mid(tk, mid); ev_ = ev_fix(L_.shown[tk], note_call(L_.shown[tk], p, q["tl"], lm, q.get("dmid1", 0.0), bpx, setup_rate(R, c, p, lm, q, bpx))); f = L_.shown[tk].get("first")
        if ps >= STRONG and TIERS and not SELECT: strong.append(f"{c} {d} {ps:.0%}")
        ch = " · ⚡ changed from board" if (sh["p"] >= 0.5) != up else ""
        if SELECT and CRYPTO:
            f = L_.shown[tk].get("first")
            if f: strong.append(f"{c} {'UP' if f['up'] else 'DOWN'}{'🐋' if whale_tag(L_, tk, f['up']) else ''}" + (" 🚨" if ev_ in ("flip", "against") else ""))
            elif ev_ != "new": leans.append(f"{c} {'↑' if up else '↓'}{ps:.0%}")
            if ev_ == "new": newf.append(f"{c} {d}{'🐋' if whale_tag(L_, tk, up) else ''} ≤{cents(bpx)}")
            blk, scr = coin_block(L_, R, c, p, mid, q, ev_, L_.shown[tk]); rows += blk + scalp_sub(L_, c, tk, scr); swf.append(scr); continue
        if SELECT:
            txt, kind = sel_row(c, ev_, L_.shown[tk], p, mid, q, L_); f = L_.shown[tk].get("first")
            if ev_ == "new":
                bp = buy_px(L_, tk, up, q); txt += f"\n   ↳ 💵 ≤{cents(bp)}" + sell_plan(bp, q["tl"], q["t1"]) + spread_note(q) + tested(L_.shown[tk].get("setup")); newf.append(f"{c} {d}{'🐋' if whale_tag(L_, tk, up) else ''} ≤{cents(bp)}")
            if f: strong.append(f"{c} {'UP' if f['up'] else 'DOWN'}{'🐋' if whale_tag(L_, tk, f['up']) else ''}" + (" 🚨" if kind == "warn" else ""))
            elif ev_ != "new": leans.append(f"{c} {'↑' if up else '↓'}{ps:.0%}")
            tr = trend_txt(L_.shown[tk], p, mid)
            rows.append(with_trend(txt, tr) if txt else f"🚫 {c} · don't buy · {'↑UP' if p >= 0.5 else '↓DOWN'} {arrow(q, p >= 0.5)}" + tr + gated_txt(L_.shown[tk], p, mid, q["tl"], c) + skip_why(L_, c, p, mid, q, L_.shown[tk]))
            sl = scalp_row(L_, R, c, q, tk, final=True); rows += scalp_sub(L_, c, tk, sl)
            if sl: swf.append(sl)
            if (fn := flow_note(flow_of(L_, c, tk), up)): rows.append(fn)
            continue
        rows.append(f"{mark(ps)} {c} {d} {ps:.0%} · K {kp:.0%} {arrow(q, up)}" + (" · toss-up" if TIERS and ps < TOSS else "") + ch)
        if (fn := flow_note(flow_of(L_, c, tk), up)): rows.append(fn)
    if not rows: return
    rows = ([hb] if (hb := holiday_banner()) else []) + rows     # each market's 💸 scalp line sits under its call
    rec, line = wl_line(L_); u5 = u5_txt(L_)
    flips = any("🚨" in x for x in strong)
    tail = [x for x in [today_line(L_)] if x] if SELECT else [x for x in ((f"Final calls today: {u5}" if u5 else ""), line) if x]
    if SELECT: rows = arrange(rows)
    pick = (("🔒 " if SELECT else "⭐ ") + ", ".join(strong)) if strong else ("no call" if SELECT else "no strong picks")
    if SELECT and leans: pick += " · leaning " + ", ".join(leans[:6])
    if SELECT: pick += lag_head(rows)
    notify((f"⭐ BUY {', '.join(newf)} · " if newf else "") + f"🏁 Final {et(b)} · {pick} · {'5' if OIL else '3-4' if COMPACT else '5'} min left" + (" · last call chance before the late swings" if OIL else ""),
           "\n".join(rows + ([""] + tail if tail else [])), 5 if newf else 4 if flips else 3, f"{WEB}/{K15[list(fin)[0]].lower()}" if fin else None)


def u5_txt(L_):
    w = [x for x in L_.wl if x[0] > _today() and len(x) > 8 and x[8] is not None]
    if not w: return ""
    r = sum(x[8] for x in w); out = f"{r}-{len(w) - r} ({r / len(w):.0%})"
    st = [x for x in w if len(x) > 9 and x[9] is not None and x[9] >= STRONG]
    if TIERS and st: out += f" · ⭐ {sum(x[8] for x in st)}-{len(st) - sum(x[8] for x in st)}"
    return out


def flow_check():
    """Self-check of the live flow readings: when spot takers lean one way, how often does that side win, vs Kalshi's price?"""
    d = read_gz(f"{DATA}/flow_log.csv.gz")
    if len(d) < 200 or "buy" not in d: return ""
    d = d.dropna(subset=["buy"]); g = d[(d.buy - 0.5).abs() >= 0.15]
    if len(g) < 50: return f"Flow self-check: {len(d)} windows logged, waiting for more one-sided ones"
    side_up = g.buy > 0.5; won = (side_up == (g.up == 1)).mean(); kimp = np.where(side_up, g.mid, 1 - g.mid).mean()
    return (f"Flow self-check ({len(g)} one-sided windows): the takers' side won {won:.0%} vs Kalshi's price {kimp:.0%} → "
            + ("adds info ✅" if won - kimp >= 0.03 else "no edge yet (shown, not used in calls)"))


def update9(L_, R, upd, b):
    """Second look ~9 min before the close: what changed since the board (lean, odds, BET status) and fast/trending moves."""
    if not on("board_update"): return
    if COMPACT: return update9_c(L_, R, upd, b)
    pv = R.get("proven", {}); L = []; nch = nflip = 0
    for c in [x for x in SHOW if x in upd]:
        p, mid, q, flow = upd[c]; sh = L_.shown.get(q.get("tk"))
        if not sh or not on("board_update", c): continue
        up = p >= 0.5; d = "UP" if up else "DOWN"; ps = p if up else 1 - p; ask = q["ask"] if up else 1 - q["bid"]
        e = ps - ask - fee(min(max(ask, 0.01), 0.99)); go = e >= EDGE and 0.03 < ask <= KMAX
        b_up = sh["p"] >= 0.5; side = lambda x: x if up else 1 - x            # show everything on the current lean's side
        flip = b_up != up; dp, dk = (side(p) - side(sh["p"])) * 100, (side(mid) - side(sh["mid"])) * 100
        moved = flip or abs(dp) >= 3 or abs(dk) >= 3 or go != sh["go"]
        head = (f"🟢 {c} · BET {d} ≤ {cents(ask)}" if go else f"🔴 {c} · NO BET {tier_tag(ps, d)}") + (" ⚡FLIPPED" if flip else "") \
            + (" · now BET" if go and not sh["go"] else " · BET dropped" if sh["go"] and not go else "") + ("" if moved else " · no real change")
        L.append(head)
        L.append(f"   {d} {side(sh['p']):.0%}→{ps:.0%} vs K {side(sh['mid']):.0%}→{side(mid):.0%} · edge {int(round(e * 100)):+d}"
                 + (" · ✅ tested" if go and pv.get(c) else " · ⚠️ untested" if go else "") + " · " + trend_txt(q, up))
        nch += int(flip or abs(dp) >= 3 or abs(dk) >= 3 or go != sh["go"]); nflip += int(flip)
        L_.shown[q["tk"]].update(p9=round(p, 4), mid9=round(mid, 4), go9=bool(go), ask9=round(ask, 3))
    if not L: return
    L.append("\nArrows: board (~11 min left) → now (~9 min left). K = Kalshi.")
    notify(f"🔄 9-min update · closes {et(b)} ET · {nch} changed" + (f", {nflip} flipped" if nflip else ""), "\n".join(L), 2)


def board(L_, R, preds, b, closed=(), res=None):
    if not on("board"): return
    if COMPACT: return board_c(L_, R, preds, b, closed, res)
    pv = R.get("proven", {}); L = []
    for c in [x for x in SHOW if x in preds]:
        p, mid, q, flow = preds[c]
        if not on("board", c): continue
        up = p >= 0.5; ps = p if up else 1 - p; ask = q["ask"] if up else 1 - q["bid"]; e = ps - ask - fee(min(max(ask, 0.01), 0.99))
        go = e >= EDGE and 0.03 < ask <= KMAX; d = "UP" if up else "DOWN"
        if q.get("tk"): L_.shown[q["tk"]] = dict(c=c, t1=q["t1"], p=round(p, 4), mid=round(mid, 4), go=bool(go), ask=round(ask, 3), left=round(q["tl"]))
        L.append(f"🟢 {c} · BET {d} ≤ {cents(ask)}" if go else f"🔴 {c} · NO BET {tier_tag(ps, d)}")
        L.append(f"   {d} {ps:.0%} vs K {(mid if up else 1 - mid):.0%} · edge {int(round(e * 100)):+d}"
                 + (" · ✅ tested" if go and pv.get(c) else " · ⚠️ untested" if go else "") + f" · last {last_dot(L_, c)}")
        L.append(f"   {trend_txt(q, up)} · {flow_h(L_, c)}")
        wv = q.get("wave")
        if wv: L.append(f"   🌊 wave {wv['side'].split()[0]} {cents(wv['ask'])} → {cents(wv['tgt'])}: {wv['p']:.0%} (normal {wv['base']:.0%})"
                        + (" · BUY" if wv["ok"] and (R.get("wave") or {}).get("proven", {}).get(c) else " · watch" if wv["ok"] else " · skip"))
        lw = q.get("low")
        if lw: L.append(f"   🚀 cheap {lw['side'].split()[0]} {cents(lw['ask'])}: {lw['p']:.0%} → {cents(lw['tgt'])}+ (normal {lw['base']:.0%})"
                        + (f" · BUY, sell {cents(lw['tgt'])}" if lw["ok"] else " · skip"))
    rec = [x for x in L_.calls if x.get("won") is not None and x["t"] > time.time() - 86400]
    if rec: L.append(f"\nEdge calls 24h: {sum(x['won'] for x in rec)}/{len(rec)} won, {sum(x['pnl'] for x in rec) / max(sum(x['cost'] for x in rec), 1e-9):+.0%} ROI")
    off = [c for c in SHOW if not switches()["markets"].get(c, True)]
    if closed: L.append("Closed now: " + ", ".join(closed))
    if off: L.append("Switched off: " + ", ".join(off))
    L += [""] + scorecard(L_)
    L.append(f"🟢 BET = model beats K's ask by {EDGE * 100:.0f}+ pts after fees (≤{KMAX * 100:.0f}¢) · % = chance it settles that way · "
             "last = last window's lean right/wrong (a lean isn't a call)"
             + (f" · ⭐ STRONG = ≥{STRONG:.0%} sure (backtest: right ~87%) · toss-up = <{TOSS:.0%} (~55-65%, close to a coin flip)" if TIERS else ""))
    if L: notify(f"📈 {LBL} 15-min · closes {et(b)} ET", "\n".join(L), 2)


_TR = {"R": None, "busy": False}


def bg_train(days=None):
    """Retrain in a background thread so the live loop never goes quiet; the new model is swapped in when ready."""
    if _TR["busy"]: return
    _TR["busy"] = True
    def run():
        try:
            for c in COMMS: kfetch(c, days or WEEKS_D, 1)
            r = train(push=False)
            if r and r.get("model"): _TR["R"] = r
        except Exception as e: print("background train failed:", e, flush=True)
        finally: _TR["busy"] = False
    threading.Thread(target=run, daemon=True).start()


def live():
    t0, maxmin = time.time(), float(os.getenv("LIVE_MAX_MIN") or 1e9)
    meta = Meta(); st = load_json(f"{DATA}/state.json", {}); R = load_json(f"{DIR}/model.json", {})
    must = not R.get("model") or R.get("kf", list(KF)) != list(KF) or set(R.get("proven", {})) - set(COMMS)   # unusable: block
    if must:
        harvest()
        for c in COMMS: kfetch(c, WEEKS_D if R.get("model") else MONTHS_D, 1 if R.get("model") else SAMPLE)
        R = train(push=False) or R
    elif time.time() - R.get("trained", 0) > 6 * 3600 or (WAVES_ON and not R.get("wave")) or not R.get("setups"):
        bg_train()          # stale but usable: keep pushing while it retrains in the background
    L_ = Live(meta, st)
    warm = trades_since(t0 - 3900, 200)
    for r in warm: L_.tick(r[0], False); L_.ingest(r[0], *r[2:], alert=False)
    L_.quiet = max(st.get("last_ts", 0), warm[-1][0] if warm else 0)
    seen = set(r[1] for r in warm); last_ts = warm[-1][0] if warm else t0 - 60
    print(f"live: {len(warm)} commodity trades warmed · proven: {[c for c, v in R.get('proven', {}).items() if v] or 'none'}", flush=True)
    if not st.get("started"): notify(f"Kalshi {lbl} scanner online", "Reports only (no trading).\n" + (summary(R) if R.get("model") else "Model not built yet."), 3)
    low_sent, updated, wave_sent, finaled, board_t = set(), set(), set(), set(), {}
    win, done_min, boarded, saved, trained, settled_t, digest_t = {}, {}, set(), time.time(), time.time(), 0, st.get("digest_t", 0)
    is_open = dict(st.get("is_open", {})); shut_t = {}; switches(force=True); ticks_t = time.time()
    threading.Thread(target=book_loop, daemon=True).start()            # live order book for the open windows
    if CRYPTO: threading.Thread(target=spot_stream, daemon=True).start()   # live coin prices
    threading.Thread(target=chart_refresh, daemon=True).start()           # 📈 1h/4h closed-candle trend reads
    threading.Thread(target=box_refresh, daemon=True).start()             # 📦 gaps / order blocks / sweeps
    while time.time() - t0 < maxmin * 60:
        if _NTFY["bail"]: print("ntfy keeps rejecting this runner (429): ending the run so the chain restarts on a fresh runner", flush=True); break
        loop0 = time.time()
        try:
            for r in trades_since(last_ts - 5):
                if r[1] in seen: continue
                seen.add(r[1]); last_ts = max(last_ts, r[0]); L_.ingest(r[0], *r[2:])
            if len(seen) > 200000: seen = set(list(seen)[-50000:])
            L_.tick(time.time()); now = time.time(); minute = int(now // 60); preds, upd, fin = {}, {}, {}
            for x in L_.scalpc:   # 💸 scalp calls: best sellable price until the deadline, then graded (popped +10¢ or not)
                if not x.get("open"): continue
                bk = live_book(x["tk"])
                if bk and now < x["until"]: x["best"] = round(max(x["best"], bk[0] if x["up"] else 1 - bk[1]), 3)
                if now >= x["until"] or x["best"] >= x["tgt"] - 1e-9:
                    x.update(open=False, hit=int(x["best"] >= x["tgt"] - 1e-9)); fl = f"{DATA}/scalp_calls.csv.gz"; os.makedirs(DATA, exist_ok=True)
                    pd.DataFrame([{k_: x.get(k_) for k_ in SCALP_LOG_COLS}]).to_csv(fl, mode="ab", index=False, header=not os.path.exists(fl), compression="gzip")  # fixed columns (an extra field broke the CSV on 2026-12-01)
            vol_watch(L_, now)
            live_scalps(L_, now); live_bounces(L_, now); live_locks(L_, now); penny_watch(L_, now); swing_track(L_, now); call_watch(L_, now); spike_watch(L_, now); xcall_watch(L_, now)
            for tk_, sh_ in L_.shown.items():   # best price each locked call's side was sellable at after the call (take-profit check)
                f_ = sh_.get("first")
                if f_ and f_.get("best") is not None and now < sh_.get("t1", 0):
                    bk = live_book(tk_)
                    if bk: f_["best"] = round(max(f_["best"], bk[0] if f_["up"] else 1 - bk[1]), 3)
            for x in L_.scalps:   # best price each open scalp's side has been sellable at (its bid): order book, else trades
                if not x.get("open") or now >= x["t1"]: continue
                bk = live_book(x["tk"]); kk = L_.T.get(x["tk"])
                yb, ya = bk if bk else (kk.bid, kk.ask) if kk and kk.fresh(now) else (None, None)
                if yb is not None:
                    x["best"] = round(max(x["best"], yb if x["up"] else 1 - ya), 2)
                    if x.get("t_hit") is None and x["best"] >= x.get("tgt", 9) - 1e-9: x["t_hit"] = round(now - x["t"], 1)
            for c in COMMS:  # 15-min windows: one prediction per completed minute
                if c not in win or ts_of(win[c]["close_time"]) <= now:
                    w = open_window(c); win[c] = w if w else {"close_time": datetime.fromtimestamp(now + 60, timezone.utc).isoformat()}
                    if w: _CUR[c] = w["ticker"]
                    else: _CUR.pop(c, None)
                    op = "ticker" in win[c]
                    if op: shut_t.pop(c, None)
                    else: shut_t.setdefault(c, now)
                    if not op and now - shut_t[c] < 1200: continue     # gaps between windows aren't closures: need 20 min with no window
                    if c in is_open and is_open[c] != op and on("open_close", c):  # market shut off / reopened
                        notify(f"{'🔔' if op else '🔕'} {c} 15-min market {'reopened' if op else 'closed'}",
                               f"{c} {'is trading again: predictions and calls resume.' if op else 'has no open 15-min window (daily break / weekend / halt). Predictions and calls paused until it reopens.'}", 2)
                    is_open[c] = op
                w = win[c]
                if "ticker" not in w or done_min.get(c) == minute or now % 60 < 4: continue
                done_min[c] = minute; out = live_pred(R, c, w)
                if not out: continue
                p, mid, q = out; tl, tk, flow = q["tl"], w["ticker"], L_.flow_txt(c)
                S = L_.snaps.setdefault(tk, {"c": c, "t1": q["t1"], "cp": {}})
                for b in CK:
                    if tl <= b and str(b) not in S["cp"] and tl > b - 2.5: S["cp"][str(b)] = [round(p, 4), round(mid, 4)]
                p5_note(c, tk, q, now); p = live_cal(c, p, mid)
                if ADAPT: S.setdefault("mn", []).append([round(tl, 2), round(p, 4), round(mid, 4), q["bid"], q["ask"]])   # ⭐ bar self-tuning
                if CRYPTO: _LQ[c] = dict(q, tk=tk)   # 🧠 graded raw; shown corrected
                if CRYPTO:
                    try: swing_note(L_, c, tk, q, now)
                    except Exception as e: print("swing_note:", e, flush=True)
                lw = low_live(R, c)
                if lw: q["low"] = lw
                if (lw and lw["ok"] and (R.get("low") or {}).get("proven", {}).get(c) and on("low_spikes", c)
                        and (tk, lw["up"]) not in low_sent):
                    low_sent.add((tk, lw["up"])); lb = (R["low"]["weeks"]["test_by"].get(c) or {})
                    notify(f"🚀 {c} cheap {lw['side']} {cents(lw['ask'])} · spike likely",
                           f"{lw['p']:.0%} chance it trades {cents(lw['tgt'])}+ before the {et(q['t1'])} close (normally {lw['base']:.0%}), {lw['tl']:.0f} min left\n"
                           f"Buy ≤ {cents(lw['ask'])}, sell into the spike at {cents(lw['tgt'])}. No spike → likely expires at 0¢.\n"
                           f"Expected +{lw['ev'] * 100:.0f}¢/contract after fees · backtest: {fmt_low(lb)}", 4, f"{WEB}/{K15[c].lower()}")
                q["tk"] = tk
                sh_ = L_.shown.get(tk)    # call the minute a side first reaches ≥80% (≤90¢), not at the next 3-min check-in
                if MINUTE_CALLS and SELECT and sh_ and not sh_.get("first") and tl >= 3 and on("board_update", c):
                    up_ = p >= 0.5; bp = buy_px(L_, tk, up_, q)
                    if note_call(sh_, p, tl, mid, q.get("dmid1", 0.0), bp, setup_rate(R, c, p, mid, q, bp)) == "new":
                        sh_["called_t"] = now
                        if OIL: sh_["unpushed"] = True     # pushed below: on the sheet if one goes out this pass, else bundled
                        else:
                            txt, _ = sel_row(c, "new", sh_, p, mid, q)
                            notify(f"⭐ BUY {c} {'UP' if up_ else 'DOWN'} ≤{cents(bp)} · {round(tl)}m left · {et(q['t1'])}",
                                   txt + f"\n   ↳ 💵 ≤{cents(bp)}" + sell_plan(bp, tl, q["t1"]) + spread_note(q) + "\n\n" + LEGEND,
                                   5, f"{WEB}/{K15[c].lower()}")
                        save_json(f"{DATA}/state.json", {**L_.state(), "started": True, "digest_t": digest_t, "is_open": is_open})
                if OIL and SELECT and CALL_MODE != "lag" and sh_ and not sh_.get("first") and on("board_update", c):
                    try: heads_up(L_, R, c, tk, q, p, live_mid(tk, mid), sh_)
                    except Exception as e: print("heads_up:", e, flush=True)
                kk = L_.T.get(tk)
                if on("scalps", c) and (sc := scalp_check(L_, c, q, live_book(tk) or ((kk.bid, kk.ask) if kk and kk.fresh(now) else None))):
                    L_.scalps.append(sc)
                if on("scalps", c) and sc and not SCALP_SHADOW:
                    sd_ = "UP" if sc["up"] else "DOWN"; st_ = scalp_txt(L_)
                    by = et(min(now + 60 * sc["eta"], sc["t1"] - 120)); quit_ = et(sc["t1"] - 120)
                    notify(f"💸 SCALP {c} {sd_} ≤{cents(sc['entry'])} → sell {cents(sc['tgt'])} · {sc['tl']}m left",
                           f"1) Buy {sd_} limit ≤ {cents(sc['entry'])} now.\n2) Right after the fill, place a sell limit at {cents(sc['tgt'])} (+{(sc['tgt'] - sc['entry']) * 100:.0f}¢).\n"
                           f"3) If it hasn't filled by {quit_} (2 min before the close), cancel and sell for what it's worth, or accept it may expire at 0¢.\n"
                           f"Spike timing: if it comes, the simulation has it by ~{by}.\n"
                           f"Odds: simulation {sc['sim']:.0%} · history ~{sc['hist']:.0%} reached +12¢ at minute closes (quick spikes are missed there) · "
                           f"you need ≥{sc['be']:.0%} to profit after fees.\n"
                           + (f"⚠️ Against the locked ⭐ {sc['call']} call: bounce trade only. Sell into the spike, don't hold it to the close.\n" if sc["against"] else
                              f"Bounce trade, not a direction call.\n")
                           + "Unproven: every scalp is tracked live (best sellable price every 4 s) and graded in the results."
                           + (f"\n{st_}" if st_ else ""), 5, f"{WEB}/{K15[c].lower()}")
                wv = low_live(R, c, "wave") if R.get("wave") else None
                if wv: q["wave"] = wv
                link = f"{WEB}/{K15[c].lower()}"
                if (wv and wv["ok"] and R["wave"].get("proven", {}).get(c) and on("waves", c) and (tk, wv["up"]) not in wave_sent
                        and not any(x["tk"] == tk and x.get("open") for x in L_.waves)):
                    wave_sent.add((tk, wv["up"])); wb = (R["wave"]["weeks"]["test_by"].get(c) or {})
                    L_.waves.append(dict(t=now, c=c, tk=tk, up=wv["up"], entry=wv["ask"], tgt=wv["tgt"], t1=q["t1"], open=True))
                    notify(f"🌊 {c} BUY {wv['side']} ≤ {cents(wv['ask'])} · wave to {cents(wv['tgt'])}",
                           f"Near its low: {wv['p']:.0%} chance it trades {cents(wv['tgt'])}+ before the {et(q['t1'])} close (normally {wv['base']:.0%}), "
                           f"{wv['tl']:.0f} min left.\nBuy ≤ {cents(wv['ask'])}. You'll get a 💰 CASH OUT push when it reaches {cents(wv['tgt'])}.\n"
                           f"Expected {wv['ev'] * 100:+.0f}¢/contract after fees · backtest: {fmt_low(wb)}", 4, link)
                for x in L_.waves:   # cash-out watch for open wave alerts on this window
                    if not x.get("open") or x["tk"] != tk: continue
                    sb = q["bid"] if x["up"] else 1 - q["ask"]; sd_ = "YES" if x["up"] else "NO"
                    if sb >= x["tgt"] - 1e-9:
                        x.update(open=False, hit=1, exit=round(sb, 2))
                        if on("waves", c): notify(f"💰 {c} CASH OUT {sd_} at {cents(sb)}",
                                                  f"Wave reached: bought ≤ {cents(x['entry'])}, bid now {cents(sb)} ({(sb - x['entry']) * 100:+.0f}¢/contract before fees), "
                                                  f"{tl:.0f} min left. Sell now.", 4, link)
                    elif tl <= 3.5 and not x.get("warned"):   # last minute the live model sees (3 min left)
                        x["warned"] = True; ps_ = p if x["up"] else 1 - p
                        if on("waves", c): notify(f"⏱ {c} wave stalled · {sd_} at {cents(sb)}",
                                                  f"Didn't reach {cents(x['tgt'])} (bought ≤ {cents(x['entry'])}). Sell at {cents(sb)} now, or hold: "
                                                  f"model {ps_:.0%} vs Kalshi {(mid if x['up'] else 1 - mid):.0%} that it settles {sd_}.", 3, link)
                if (8 <= tl <= OPEN_TL) if COMPACT else (8 <= tl <= 11): preds[c] = (p, mid, q, flow)
                for ck, lo, hi in (CHECKS if COMPACT else ((9, 7.5, 9.5),)):
                    if lo <= tl <= hi and tk in L_.shown: upd.setdefault(ck, {})[c] = (p, mid, q, flow)
                if ((FINAL_TL[0] <= tl <= FINAL_TL[1]) if COMPACT else (4.5 <= tl <= 5.5)) and tk in L_.shown: fin[c] = (p, mid, q, flow)
                up = p >= 0.5; ps = p if up else 1 - p; ask = q["ask"] if up else 1 - q["bid"]; e = ps - ask - fee(min(max(ask, 0.01), 0.99))
                lr = [x for x in L_.calls if x["c"] == c and x.get("won") is not None][-30:]
                bad = len(lr) >= 20 and sum(x["pnl"] for x in lr) < -0.05 * sum(x["cost"] for x in lr)  # live results disproving it
                if (R.get("proven", {}).get(c) and not bad and on("edge_calls", c) and 3 <= tl <= 12 and e >= EDGE and 0.03 < ask <= KMAX
                        and not any(x["tk"] == tk for x in L_.calls)):
                    cost = ask + fee(ask); L_.calls.append(dict(t=now, c=c, tk=tk, up=bool(up), ask=ask, cost=cost, p=ps, won=None, pnl=0.0))
                    notify(f"🎯 {c} 15-min: BUY {'UP' if up else 'DOWN'} ≤ {cents(ask)}",
                           f"Model {ps:.0%} vs Kalshi {(mid if up else 1 - mid):.0%} · edge {int(round(e * 100)):+d} pts after fees · {tl:.0f} min left\n"
                           f"Closes {et(q['t1'])} ET · whales {flow}\nBacktest: {fmt_eval(R['weeks']['test_by'].get(c))}", 4, f"{WEB}/{K15[c].lower()}")
            b = int(now // 900 * 900) + 900
            preds = {c: v for c, v in preds.items() if int(round(v[2]["t1"])) == b}   # only the window closing at b (never a just-closed one)
            upd = {ck: {c: v for c, v in u.items() if int(round(v[2]["t1"])) == b} for ck, u in upd.items()}
            fin = {c: v for c, v in fin.items() if int(round(v[2]["t1"])) == b}
            snap = lambda: save_json(f"{DATA}/state.json", {**L_.state(), "started": True, "digest_t": digest_t, "is_open": is_open})
            if COMPACT and preds and b not in boarded:   # opening push waits (≤ ~2 min) for the last window's results to bundle them
                prev = b - 900; wait = any(int(S["t1"]) == prev for S in L_.snaps.values())
                if wait and now < prev + 75: preds = {}
            if preds and b not in boarded and any(int(round(v["t1"])) == b for v in L_.shown.values()):
                boarded.add(b); board_t[b] = 0; preds = {}       # restarted mid-window: this window's opening push already went out
            if preds and b not in boarded:
                boarded.add(b); board_t[b] = now; res = L_.res_pend.pop(str(b - 900), None) if COMPACT else None
                board(L_, R, preds, b, [c for c in SHOW if is_open.get(c) is False], res); snap()
            for ck, u in sorted(upd.items(), reverse=True):
                if u and b in boarded and (b, ck) not in updated:
                    updated.add((b, ck))
                    if now - board_t.get(b, 0) > 120: update9(L_, R, u, b); snap()   # no check-in right on top of the opening push
            if fin and b in boarded and b not in finaled: finaled.add(b); final_c(L_, R, fin, b); snap()
            if OIL: flush_calls(L_)
            if now - settled_t > (15 if now % 900 < 180 else 60): settle(L_); settled_t = now; snap()   # fast right after a close   # a restart keeps what the board showed
            if _TR["R"] is not None: R = _TR["R"]; _TR["R"] = None; trained = now; print("live: retrained model swapped in", flush=True)
            if now - trained > 6 * 3600 and not _TR["busy"]: L_.flush(); bg_train(days=3); trained = now
            if now - digest_t > 6 * 3600: digest(L_, R); digest_t = now
            dk = datetime.now(ET).strftime("%Y-%m-%d")
            if E("KW_SCORECARD", 0) == 1 and datetime.now(ET).hour >= 8 and L_.__dict__.setdefault("score_day", st.get("score_day")) != dk:
                L_.score_day = dk; sc_ = daily_scorecard()
                if sc_: notify(f"📊 Daily scorecard · {LBL}", "\n".join(sc_), 3)
            if now - ticks_t > 60: flush_ticks(); ticks_t = now
            if CRYPTO:
                ch_, chg = channel()
                if chg and ch_ == CHAN_ME:
                    notify(f"🔀 Channel: {'ALL 9 crypto markets' if CHAN_ME == 'all' else 'CORE 5 crypto (BTC ETH SOL XRP DOGE)'}",
                           f"Now showing {', '.join(SHOW)}. Send 'core' or 'all' to this topic to switch.", 4)
            if now - saved > 1800:
                L_.flush(); meta.save(); save_json(f"{DATA}/state.json", {**L_.state(), "started": True, "digest_t": digest_t, "is_open": is_open}); persist(); saved = now
        except Exception as ex:
            import traceback; traceback.print_exc(); print("loop error (continuing):", ex, flush=True); time.sleep(5)
        time.sleep(max(1.0, POLL - (time.time() - loop0)))
    L_.flush(); meta.save(); save_json(f"{DATA}/state.json", {**L_.state(), "started": True, "digest_t": digest_t, "is_open": is_open}); persist("kwhale: end of run")


def settle(L_):
    """Grade edge calls + checkpoint predictions once each 15-min window settles."""
    now = time.time(); log = []
    for tk, S in list(L_.snaps.items()):
        if now < S["t1"] + 60: continue
        if now > S["t1"] + 3600: L_.snaps.pop(tk); continue
        res = (get(f"/markets/{tk}").get("market") or {}).get("result")
        if res not in ("yes", "no"): continue
        up = res == "yes"
        for x in getattr(L_, "swing", []):
            if x["tk"] == tk and "won" not in x:
                x["won"] = int(x["up"] == up); fl = f"{DATA}/swing_log.csv.gz"; os.makedirs(DATA, exist_ok=True)
                pd.DataFrame([{k_: x.get(k_) for k_ in SWING_COLS}]).to_csv(fl, mode="ab", index=False, header=not os.path.exists(fl), compression="gzip")
        for x in getattr(L_, "penny", []):
            if x["tk"] == tk and "won" not in x:
                x["won"] = int(x["up"] == up); fl = f"{DATA}/penny_log.csv.gz"; os.makedirs(DATA, exist_ok=True)
                pd.DataFrame([{k_: x.get(k_) for k_ in PENNY_COLS}]).to_csv(fl, mode="ab", index=False, header=not os.path.exists(fl), compression="gzip")
        for x in getattr(L_, "locks", []):
            if x["tk"] == tk and "won" not in x:
                x["won"] = int(x["up"] == up); fl = f"{DATA}/lock_log.csv.gz"; os.makedirs(DATA, exist_ok=True)
                pd.DataFrame([{k_: x.get(k_) for k_ in LOCK_COLS}]).to_csv(fl, mode="ab", index=False, header=not os.path.exists(fl), compression="gzip")
        for x in getattr(L_, "bnc", []):
            if x["tk"] == tk and "won" not in x:
                x["won"] = int(x["up"] == up); fl = f"{DATA}/bounce_log.csv.gz"; os.makedirs(DATA, exist_ok=True)
                pd.DataFrame([x]).to_csv(fl, mode="ab", index=False, header=not os.path.exists(fl), compression="gzip")
        for x in L_.pat:
            if x["tk"] == tk and "won" not in x:
                x["won"] = int((x["side"] == 1) == up); fl = f"{DATA}/pat_log.csv.gz"; os.makedirs(DATA, exist_ok=True)
                pd.DataFrame([x]).to_csv(fl, mode="ab", index=False, header=not os.path.exists(fl), compression="gzip")
        for b, (p, mid) in S["cp"].items(): log.append(dict(t=S["t1"], c=S["c"], left=int(b), p=p, mid=mid, up=int(up)))
        if S.get("mn"):
            fl = f"{DATA}/minute_log.csv.gz"; os.makedirs(DATA, exist_ok=True)
            pd.DataFrame([[S["t1"], S["c"]] + r_ + [int(up)] for r_ in S["mn"]], columns=MIN_COLS).to_csv(
                fl, mode="ab", index=False, header=not os.path.exists(fl), compression="gzip")
        for x in L_.scalps:
            if x.get("open") and x["tk"] == tk:
                x.update(open=False, won=int(x["up"] == up)); fl = f"{DATA}/scalp_log.csv.gz"; os.makedirs(DATA, exist_ok=True)
                pd.DataFrame([{k_: v for k_, v in x.items() if k_ != "open"}]).to_csv(fl, mode="ab", index=False, header=not os.path.exists(fl), compression="gzip")
        if (pr_ := _PRED.pop(tk, None)):                                   # 📝 every shown lean/prediction, graded
            fl = f"{DATA}/pred_log.csv.gz"; os.makedirs(DATA, exist_ok=True)
            pd.DataFrame([dict(r_, won=int(r_["up"] == up)) for r_ in pr_], columns=PRED_COLS).to_csv(
                fl, mode="ab", index=False, header=not os.path.exists(fl), compression="gzip")
        sh = L_.shown.pop(tk, None)
        if sh:   # grade exactly what the board showed: its lean, and whether it said BET
            ok = int((sh["p"] >= 0.5) == up)
            bet = sh["go"] or sh.get("go9", False)                      # a BET shown on the board or the 9-min update
            bside = (sh["p"] if sh["go"] else sh.get("p9", sh["p"])) >= 0.5
            L_.wl.append([S["t1"], S["c"], ok, int((sh["mid"] >= 0.5) == up), int(bet), int(bside == up) if bet else None,
                          int((sh["p9"] >= 0.5) == up) if "p9" in sh else None, round(max(sh["p"], 1 - sh["p"]), 3),
                          int((sh["p5"] >= 0.5) == up) if "p5" in sh else None, round(max(sh["p5"], 1 - sh["p5"]), 3) if "p5" in sh else None,
                          ] + ([int(sh["first"]["up"] == up) if sh.get("first") else None, int(sh["sw"]["up"] == up) if sh.get("sw") else None, sh.get("v")]
                               if sh.get("v", 0) >= 2 else []))   # v2: graded on the first call; older boards keep the old rule
            if sh.get("first"):   # full call log for the daily scorecard + research
                f_ = sh["first"]; st_ = f_.get("setup") or [None, None, None]; fl = f"{DATA}/calls_log.csv.gz"; os.makedirs(DATA, exist_ok=True)
                pd.DataFrame([dict(t1=S["t1"], c=S["c"], up=int(f_["up"]), won=int(f_["up"] == up), ps=f_["ps"], px=f_.get("px"), best=f_.get("best"),
                                   tl=f_["tl"], setup=st_[0], setup_n=st_[1], setup_k=st_[2], rev=int(bool(sh.get("sw"))))]).to_csv(
                    fl, mode="ab", index=False, header=not os.path.exists(fl), compression="gzip")
            if sh.get("first") and ADAPT:   # every call: the % it was made at (model, Kalshi, shown) and whether it was right
                f_ = sh["first"]; st_ = f_.get("setup") or []; fl = f"{DATA}/calls2_log.csv.gz"; os.makedirs(DATA, exist_ok=True)
                said = st_[4] if len(st_) > 4 and st_[4] is not None else st_[0] if st_ else f_["ps"]
                pd.DataFrame([[S["t1"], S["c"], int(f_["up"]), int(f_["up"] == up), f_["ps"], f_.get("ms"), f_.get("px"), said, f_["tl"], f_.get("bar", 0.80)]],
                             columns=CALL2_COLS).to_csv(fl, mode="ab", index=False, header=not os.path.exists(fl), compression="gzip")
            if (g_ := sh.get("gshadow")) and not sh.get("first") and ADAPT:   # 🛡 a call the guard held back, graded as if sent
                fl = f"{DATA}/guard_log.csv.gz"; os.makedirs(DATA, exist_ok=True)
                pd.DataFrame([[S["t1"], S["c"], int(g_["up"]), int(g_["up"] == up), g_["ps"], g_["ms"], g_["px"], g_["said"], g_["tl"], g_["bar"]]],
                             columns=CALL2_COLS).to_csv(fl, mode="ab", index=False, header=not os.path.exists(fl), compression="gzip")
            xs = [dict(x_, kind=k_) for k_ in ("lf", "pf") if (x_ := sh.get(k_))]
            if xs:
                fl = f"{DATA}/xcall_log.csv.gz"; os.makedirs(DATA, exist_ok=True)
                pd.DataFrame([dict(t=x_["t"], kind=x_["kind"], c=S["c"], tk=tk, up=int(x_["up"]), px=x_["px"], z=x_["z"], tl=x_["tl"], t1=S["t1"],
                                   won=int(x_["up"] == up)) for x_ in xs], columns=XL_COLS).to_csv(fl, mode="ab", index=False, header=not os.path.exists(fl), compression="gzip")
            if sh.get("heads"):
                fl = f"{DATA}/heads_log.csv.gz"; os.makedirs(DATA, exist_ok=True)
                pd.DataFrame([dict(t1=S["t1"], c=S["c"], **{k_: h_.get(k_) for k_ in HEAD_COLS[2:-1]}, won=int(h_["up"] == up)) for h_ in sh["heads"]],
                             columns=HEAD_COLS).to_csv(fl, mode="ab", index=False, header=not os.path.exists(fl), compression="gzip")
            if sh.get("flow"):
                fl = f"{DATA}/flow_log.csv.gz"; os.makedirs(DATA, exist_ok=True)
                pd.DataFrame([dict(t1=S["t1"], c=S["c"], tk=tk, p=sh["p"], mid=sh["mid"], up=int(up), **sh["flow"])]).to_csv(
                    fl, mode="ab", index=False, header=not os.path.exists(fl), compression="gzip")
            L_.res_pend.setdefault(str(int(S["t1"])), []).append(dict(sh, up=int(up)))
        for x in L_.calls:
            if x["tk"] == tk and x["won"] is None:
                x["won"] = int(x["up"] == up); x["pnl"] = round(x["won"] - x["cost"], 4)
                if not x["won"]: L_.missed.append(tk)
                if on("results", x["c"]): notify(f"{'✅' if x['won'] else '❌'} {x['c']} 15-min call {'won' if x['won'] else 'lost'}",
                       f"Called {'UP' if x['up'] else 'DOWN'} at {cents(x['ask'])}: settled {'UP' if up else 'DOWN'} · {x['pnl'] / x['cost']:+.0%} per $", 3)
        for x in L_.waves:
            if x["tk"] == tk and x.get("open"):
                x.update(open=False, hit=0, exit=float(x["up"] == up))
        L_.snaps.pop(tk)
    for t1 in sorted(L_.res_pend):   # one results push per window, once every market in it is graded (or 10 min after close)
        if any(int(S["t1"]) == int(t1) for S in L_.snaps.values()) and now < int(t1) + 600: continue
        if COMPACT and now < int(t1) + 300: continue     # normally bundled into the next window's opening push (oil style: own W/L push)
        results(L_, int(t1), L_.res_pend.pop(t1))
    if log:
        os.makedirs(DATA, exist_ok=True); p = f"{DATA}/live_preds.csv.gz"
        pd.DataFrame(log).to_csv(p, mode="ab", index=False, header=not os.path.exists(p), compression="gzip")
    live_learn()
    try: callt_adapt()
    except Exception as e: print("callt_adapt:", e, flush=True)


def wl_txt(L_, c=None, since=None):
    """Board leans right / wrong (today in ET by default), with Kalshi's hit rate on the same windows."""
    since = since or datetime.now(ET).replace(hour=0, minute=0, second=0, microsecond=0).timestamp()
    w = [x for x in L_.wl if x[0] > since and (c is None or x[1] == c)]
    if not w: return ""
    r = sum(x[2] for x in w); k = sum(x[3] for x in w)
    return f"{r}W-{len(w) - r}L ({r / len(w):.0%}) vs Kalshi {k / len(w):.0%}"


def u9_txt(L_):
    since = datetime.now(ET).replace(hour=0, minute=0, second=0, microsecond=0).timestamp()
    w = [x for x in L_.wl if x[0] > since and len(x) > 6 and x[6] is not None]
    if not w: return ""
    r = sum(x[6] for x in w); return f"{r}W-{len(w) - r}L ({r / len(w):.0%})"


def bets_txt(L_, since=None):
    """Only the windows where the board said 🟢 BET."""
    since = since or datetime.now(ET).replace(hour=0, minute=0, second=0, microsecond=0).timestamp()
    b = [x for x in L_.wl if x[0] > since and len(x) > 4 and x[4]]
    if not b: return "none"
    r = sum(x[5] for x in b); return f"{r}W-{len(b) - r}L"


def last_dot(L_, c):
    """🟢 / 🔴: was the board's lean right in this market's last settled window (within 30 min)?"""
    w = [x for x in L_.wl if x[1] == c and x[0] > time.time() - 1800]
    if SELECT: z = call_wl(w[-1]) if w else None; return "⚪" if z is None else "🟢" if z else "🔴"
    return ("🟢" if w[-1][2] else "🔴") if w else "⚪"


def results(L_, t1, rows):
    if not on("pred_results"): return
    if COMPACT: return results_c(L_, t1, rows)
    L = []
    for r in sorted(rows, key=lambda r: SHOW.index(r["c"]) if r["c"] in SHOW else 99):
        if not on("pred_results", r["c"]): continue
        up = r["p"] >= 0.5; d = "UP" if up else "DOWN"; ok = up == bool(r["up"]); end = "UP" if r["up"] else "DOWN"
        odds = f"{max(r['p'], 1 - r['p']):.0%} (K {(r['mid'] if up else 1 - r['mid']):.0%})"; kok = (r["mid"] >= 0.5) == bool(r["up"])
        line = (f"{'🟢' if ok else '🔴'} {r['c']} BET {d} ≤ {cents(r['ask'])} → {end} · {'WON' if ok else 'LOST'}" if r.get("go")
                else f"{'🟢' if ok else '🔴'} {r['c']} {'⭐ ' if TIERS and max(r['p'], 1 - r['p']) >= STRONG else ''}lean {d} {odds} → {end}" + ("" if ok == kok else " · beat K" if ok else " · K was right"))
        if "p9" in r:
            u9 = r["p9"] >= 0.5; ok9 = u9 == bool(r["up"])
            if u9 != up or r.get("go9", False) != r.get("go", False):
                line += f" · 9m {'BET' if r.get('go9') else 'lean'} {'UP' if u9 else 'DOWN'} {'✓' if ok9 else '✗'}"
        L.append(line)
    if not L: return
    n, k = sum(1 for x in L if x.startswith("🟢")), len(L); nb = [r for r in rows if r.get("go") or r.get("go9")]
    st = [r for r in rows if TIERS and not r.get("go") and max(r["p"], 1 - r["p"]) >= STRONG and on("pred_results", r["c"])]
    sok = sum(int((r["p"] >= 0.5) == bool(r["up"])) for r in st)
    L += [""] + scorecard(L_) + ["A lean is the side the model thought more likely; only BET rows are calls. Graded on what the board showed."]
    notify(f"🎯 Results {et(t1 - 900)}–{et(t1)}: leans {n}/{k} right" + (f" · ⭐ strong {sok}/{len(st)}" if st else "") + (f" · bets {len(nb)}" if nb else ""),
           "\n".join(L), 2)


def digest(L_, R):
    if not on("digest"): L_.stats = dict(trades=0, whales=0, vol=0.0); return
    s = L_.stats; L = [f"{s['trades']:,} {lbl} trades · {s['whales']:,} whales · {money(s['vol'])} whale volume since last digest"]
    d = read_gz(f"{DATA}/live_preds.csv.gz")
    if len(d):
        d = d[d.t > time.time() - 86400]
        if len(d): L.append(f"Live 15-min predictions (24h, {len(d)} checkpoints): model right {((d.p >= 0.5) == (d.up == 1)).mean():.0%} vs Kalshi {((d.mid >= 0.5) == (d.up == 1)).mean():.0%}")
    rec = [x for x in L_.calls if x.get("won") is not None]
    if rec: L.append(f"Edge calls (14d): {sum(x['won'] for x in rec)}/{len(rec)} won, ROI {sum(x['pnl'] for x in rec) / sum(x['cost'] for x in rec):+.0%}")
    L += [f"{c}: whales {L_.flow_txt(c)}" for c in SHOW if L_.flow.get(c)]
    if (fc := flow_check()): L.append(fc)
    if CRYPTO and SCALP_SHADOW and (ss := scalp_shadow_txt()): L.append(ss)
    if R.get("model"): L += ["", summary(R)]
    notify(f"📊 Kalshi {LBL.lower()} digest", "\n".join(L), 2); L_.stats = dict(trades=0, whales=0, vol=0.0)


# ---------------- push + persist ----------------
_PUSHED = []


# ---------------- channel switch: both crypto bots share one ntfy topic; send "all" or "core" to it to pick who pushes ----------------
CHAN_ME = ("all" if PROFILE == "crypto9" else "core") if CRYPTO else None
_CHAN = {"v": None, "t": 0.0}
CHAN_CMDS = {"all": "all", "9": "all", "all markets": "all", "crypto all": "all", "core": "core", "5": "core", "main": "core", "normal": "core"}


def channel():
    """Latest 'all' / 'core' message on the topic (checked every 30 s); default core. Returns (active, changed)."""
    if not CRYPTO: return None, False
    if time.time() - _CHAN["t"] < 30 and _CHAN["v"]: return _CHAN["v"], False
    _CHAN["t"] = time.time(); t = os.getenv(TOPIC_ENV); v = _CHAN["v"] or "core"
    if t:
        try:
            r = requests.get(f"{os.getenv('KW_NTFY_SERVER', 'https://ntfy.sh').rstrip('/')}/{t}/json", params={"poll": 1, "since": "12h"}, timeout=10)
            for line in r.text.splitlines():
                m = json.loads(line) if line.strip() else {}
                cmd = CHAN_CMDS.get((m.get("message") or "").strip().lower()) if m.get("event") == "message" and not m.get("title") else None
                if cmd: v = cmd
        except Exception as e: print("channel check:", e, flush=True)
    changed = _CHAN["v"] is not None and v != _CHAN["v"]; _CHAN["v"] = v
    return v, changed


_NTFY = {"fails": 0, "t0": 0.0, "bail": False}   # ntfy.sh rate-limits by IP; GitHub runners share IPs with other users


def ntfy_fit(body, lim=3950):
    """ntfy.sh refuses messages over 4,096 BYTES (emojis are 4 bytes each, so a 3,900-character cut wasn't enough and long
    boards were dropped). Over the limit: the key goes first, then the 🧠 self-check lines, then lines from the bottom."""
    if len(body.encode()) <= lim: return body
    ls = [l for l in body.split("\n") if not l.startswith("Key:")]
    if len("\n".join(ls).encode()) > lim: ls = [l for l in ls if not l.startswith("🧠")]
    out, n = [], 0
    for l in ls:
        b = len(l.encode()) + 1
        if n + b > lim - 8: out.append("…"); break
        out.append(l); n += b
    return "\n".join(out)


def ntfy_post(j):
    """Send; on 429 retry once after a short pause. 3+ rejections over ≥60 s = this runner's IP is blocked: flag the run to
    end cleanly so the workflow chains a fresh run on a new runner (new IP) instead of silently dropping calls."""
    url = os.getenv("KW_NTFY_SERVER", "https://ntfy.sh").rstrip("/") + "/"
    j = dict(j, message=ntfy_fit(j.get("message") or ""))
    for attempt in (0, 1):
        try:
            r = requests.post(url, json=j, timeout=15)
            if (r.status_code == 429 or r.status_code >= 500) and attempt == 0: time.sleep(4); continue   # rate limit / ntfy hiccup: retry once
            r.raise_for_status(); _NTFY.update(fails=0); return True
        except Exception as e:
            print("ntfy failed:", e, flush=True)
            if attempt == 0 and not isinstance(e, requests.HTTPError): time.sleep(4); continue          # network blip: retry once
            if "429" in str(e):
                now = time.time(); _NTFY["t0"] = _NTFY["t0"] if _NTFY["fails"] else now; _NTFY["fails"] += 1
                if _NTFY["fails"] >= 3 and now - _NTFY["t0"] >= 60: _NTFY["bail"] = True
            return False
    return False


def notify(title, body, prio=3, click=None):
    print(f"\n=== {title}\n{body}", flush=True)
    if CRYPTO and channel()[0] != CHAN_ME: print("  (other channel is active: not pushed)", flush=True); return
    if QUIET and not (title.startswith(QUIET_OK) or any(title.startswith(i + " ") for i in COIN_ICON.values())):
        print("  (quiet: shown on the call sheets, not pushed)", flush=True); return
    if PROFILE == "crypto9": title = "🌐 ALL · " + title
    # daily budget (ntfy.sh free tier ~250/day): only ⚡ spikes and 🐋 whales draw from the noise budget, so boards,
    # 9-min updates, results, calls and waves always go out (a hard ceiling only guards against a runaway loop)
    t = os.getenv(TOPIC_ENV); now = time.time(); _PUSHED[:] = [x for x in _PUSHED if x[0] > now - 86400]
    noise = title.startswith(("⚡", "🐋"))
    if not t: return
    if noise and sum(x[1] for x in _PUSHED) >= E("KW_NOISE_PUSH", 70): print("  (noise budget used: not pushed)", flush=True); return
    if len(_PUSHED) >= E("KW_DAILY_PUSH", 240): print("  (daily ceiling: not pushed)", flush=True); return
    if prio < 4 and len(_PUSHED) >= E("KW_DAILY_PUSH", 240) - 40: print("  (near the ceiling: kept for calls/flips/locks, not pushed)", flush=True); return
    j = {"topic": t, "title": title, "message": body, "priority": prio, **({"click": click} if click else {})}
    if ntfy_post(j): _PUSHED.append((now, noise))


def persist(msg="kwhale: model"):
    if not os.getenv("GIT_PERSIST"): return
    br = os.getenv("GITHUB_REF_NAME", "main")
    subprocess.run(f'git add -A {DIR}; git diff --cached --quiet || git commit -qm "{msg}"; '
                   f'for i in 1 2 3 4; do git pull -q --rebase origin {br} && git push -q origin HEAD:{br} && break; sleep $((i*3)); done', shell=True)


# ---------------- commands ----------------
def build():
    """Combine everything: scanner's own commodity history + bot cache + fresh weeks/months pulls with order flow."""
    harvest(); end = time.time() + 60 * float(os.getenv("BUILD_FETCH_MIN", "120"))
    for i, c in enumerate(COMMS):                          # fair share of the remaining time per commodity
        kfetch(c, MONTHS_D, SAMPLE, deadline=time.time() + (end - time.time()) / (len(COMMS) - i))
    R = train(push=False)
    if R.get("model"): notify(f"🧠 {LBL} model built", summary(R) + f"\nFull table: {DIR}/report.md", 3)
    persist("kwhale: commodity model build")


def doctor():
    """Delivery check for both bots' topics. Prints a fingerprint (not the name: logs are public) to compare with the app."""
    import hashlib
    srv = os.getenv("KW_NTFY_SERVER", "https://ntfy.sh").rstrip("/")
    for name in (TOPIC_ENV, "NTFY_TOPIC"):
        t = os.getenv(name) or ""
        print(f"{name} set: {bool(t)} · length {len(t)} · uppercase: {any(c.isupper() for c in t)} · spaces: {t != t.strip()} · "
              f"fingerprint {hashlib.sha256(t.encode()).hexdigest()[:10]}")
        if not t: continue
        tag = f"doctor-{int(time.time())}"
        r = requests.post(srv + "/", json={"topic": t, "title": f"Delivery check ({name})", "message": f"If you see this, the app works. {tag}", "priority": 4}, timeout=15)
        print("  publish:", r.status_code); time.sleep(3)
        msgs = [json.loads(x) for x in requests.get(f"{srv}/{t}/json", params={"poll": 1, "since": "12h"}, timeout=15).text.splitlines() if x.strip()]
        print(f"  messages on topic (12h): {len(msgs)} · this check found: {any(tag in (m.get('message') or '') for m in msgs)}")


def feedcheck():
    """Read-only: run the live feeds for ~40 s and print what they see (order book, spot stream). Sends nothing."""
    for c in COMMS:
        w = open_window(c)
        if w: _CUR[c] = w["ticker"]
    print("open windows:", _CUR, flush=True)
    threading.Thread(target=book_loop, daemon=True).start()
    if CRYPTO: threading.Thread(target=spot_stream, daemon=True).start()
    for i in range(4):
        time.sleep(10)
        print(f"t+{(i + 1) * 10}s book:", {tk: tuple(round(x, 3) if isinstance(x, float) else x for x in v[1:]) for tk, v in _BOOK.items()},
              "· spot:", {c: round(v[1], 4) for c, v in _LSPOT.items()}, "· ticks", len(_TICKS), flush=True)


def recent():
    """Last pushes on the scanner topic (read-only: sends nothing)."""
    t = os.getenv(TOPIC_ENV) or ""; srv = os.getenv("KW_NTFY_SERVER", "https://ntfy.sh").rstrip("/")
    if not t: print(f"{TOPIC_ENV} not set"); return
    ms = [json.loads(x) for x in requests.get(f"{srv}/{t}/json", params={"poll": 1, "since": "12h"}, timeout=20).text.splitlines() if x.strip()]
    print(f"{len(ms)} pushes in 12h")
    for m in [m for m in ms[:-40] if "Results" in (m.get("title") or "")] + ms[-40:]:   # every results push, then the latest 40
        print(datetime.fromtimestamp(m.get("time", 0), ET).strftime("%a %-I:%M%p"), "|", m.get("event"), "|", (m.get("title") or "")[:90])
        print("    " + (m.get("message") or "").replace("\n", "\n    ")[:1500])


def selftest_crypto():
    """Offline: synthetic crypto windows where Kalshi's price lags spot by 2 min -> the spot features must find it."""
    global DIR, DATA, OLD_CACHE
    import tempfile; DIR = tempfile.mkdtemp(); DATA = f"{DIR}/data"; OLD_CACHE = DIR + "/old"; os.makedirs(DATA); os.makedirs(OLD_CACHE)
    rng = np.random.default_rng(5); now = int(time.time()) // 900 * 900 - 900
    for c in COMMS[:2]:
        n_w = 2600; t_start = now - n_w * 900 - 3600; px = 100.0; S = {}
        for t in range(t_start, now + 60, 60): px *= math.exp(rng.normal(0, 0.0012)); S[t] = px
        _SPOT[c] = S; SPOT[c] = "X"; rows = []
        for i in range(n_w):
            t1 = now - i * 900; K = S[t1 - 900]; final = np.mean([S[t1 - 60], S[t1]])
            for j in range(15):
                ts = t1 - 900 + 60 * (j + 1); lag = S[ts - 120]; h = max((t1 - ts) / 60 - 0.5, 0.25)
                m = float(np.clip(ncdf(math.log(lag / K) / (0.0012 * math.sqrt(h + 2)))[()], 0.03, 0.97))
                rows.append(dict(ticker=f"{K15[c]}-T{i}", close=datetime.fromtimestamp(t1, timezone.utc).isoformat(), strike=K, up=int(final >= K),
                                 ts=ts, bid=round(m - 0.01, 2), ask=round(m + 0.01, 2), last=m, vol=5.0, yf=0, nf=0, bf=0))
        pd.DataFrame(rows, columns=KCOLS).to_csv(kpath(c), index=False, compression="gzip")
    R = train(push=False); print(summary(R))
    assert R["weeks"]["test"]["ll_model"] < R["weeks"]["test"]["ll_kalshi"], "crypto model failed to use spot lead"
    assert any(k in ("sgap", "sr1", "sr3") for k, _ in R["feats"][:3]), "spot features should lead"
    D = kframe(load_k(COMMS[0])); one = D[D.ticker == D.ticker.iloc[0]]
    raw = load_k(COMMS[0]); raw = raw[raw.ticker == D.ticker.iloc[0]]
    assert np.allclose(p_of(R["model"], one), p_of(R["model"], kframe(raw))), "feature parity"
    assert R.get("wave", {}).get("weeks", {}).get("test", {}).get("rows", 0) > 0, "wave model trained"
    _ROWS[COMMS[0]] = load_k(COMMS[0]).query("ticker == @D.ticker.iloc[0]").head(6).to_dict("records")
    wv = low_live(R, COMMS[0], "wave"); print("wave live:", wv)
    print("crypto selftest passed")


def selftest():
    """Offline: synthetic windows where Kalshi under-reacts to order flow -> the model must find it; live path parity."""
    if CRYPTO: return selftest_crypto()
    global DIR, DATA, OLD_CACHE
    import tempfile; DIR = tempfile.mkdtemp(); DATA = f"{DIR}/data"; OLD_CACHE = DIR + "/old"; os.makedirs(DATA); os.makedirs(OLD_CACHE)
    rng = np.random.default_rng(3); now = time.time()
    for c in COMMS[:3]:
        rows = []
        for i in range(3000):
            t1 = int(now - i * 900 * 3 - 600) // 60 * 60; x = 0.0; tk = f"{K15[c]}-T{i}"; mids, fl = [], []
            for j in range(15):
                x += rng.normal(0, 0.35); f = rng.normal(0, 300); mids.append(x); fl.append(f)
            final = x + rng.normal(0, 0.35) + 0.0015 * sum(fl[:10])  # informed early order flow Kalshi's price hasn't absorbed
            for j, xm in enumerate(mids):
                m = float(sig(0.8 * xm)); rows.append(dict(ticker=tk, close=datetime.fromtimestamp(t1, timezone.utc).isoformat(), strike=1, up=int(final > 0),
                                                         ts=t1 - 900 + 60 * (j + 1), bid=round(m - 0.01, 2), ask=round(m + 0.01, 2), last=m, vol=float(rng.integers(0, 50)),
                                                         yf=max(fl[j], 0), nf=max(-fl[j], 0), bf=fl[j] if abs(fl[j]) > 100 else 0))
        d = pd.DataFrame(rows, columns=KCOLS); half = d.ticker.isin(d.ticker.unique()[::2])
        d[half].to_csv(kpath(c), index=False, compression="gzip")
        d[~half][KCOLS[:9]].to_csv(f"{OLD_CACHE}/k_{c}.csv.gz", index=False, compression="gzip")  # bot cache: no flow columns
    pd.DataFrame([dict(t=now - 5000, tk="KXWTID-26NOV04-T70", sd=1, usd=900, px=0.4, r15=0.02, r60=0.03),
                  dict(t=now - 5000, tk="KXNBAGAME-X", sd=1, usd=900, px=0.4, r15=0.02, r60=0.03)]).to_csv(f"{DATA}/whales_20261104.csv.gz", index=False, compression="gzip")
    harvest(); assert whale_stats().get("WTI", [0])[0] == 1, "harvest should keep only commodity whales"
    R = train(push=False); print(open(f"{DIR}/report.md").read()[:1800])
    assert R["weeks"]["test"]["ll_model"] < R["weeks"]["test"]["ll_kalshi"], "model failed to learn planted signal"
    D = kframe(load_k("WTI")); one = D[D.ticker == D.ticker.iloc[0]]
    raw = load_k("WTI"); raw = raw[raw.ticker == D.ticker.iloc[0]]
    assert np.allclose(p_of(R["model"], one), p_of(R["model"], kframe(raw))), "feature parity"
    # cheap-spike labels: YES at 10¢ whose bid later hits 25¢ is a hit (target 20¢); NO side at 1-bid is not cheap
    t1 = int(now) // 60 * 60; cl = datetime.fromtimestamp(t1, timezone.utc).isoformat()
    toy = pd.DataFrame([dict(ticker="KXGOLD15M-TOY", close=cl, strike=1, up=0, ts=t1 - 900 + 60 * (j + 1), bid=b, ask=b + 0.02, last=b, vol=5, yf=1, nf=1, bf=0)
                        for j, b in enumerate([0.08] * 5 + [0.25] + [0.05] * 9)], columns=KCOLS)
    lf = lframe(toy); first = lf[(lf.side == 1)].sort_values("ts").iloc[0]
    assert first.hit == 1 and abs(first.tgt - 0.20) < 1e-9 and first.pnl > 0, "cheap-spike label"
    assert (lf[lf.side == 1].sort_values("ts").iloc[-1].hit == 0), "no later spike = no hit"
    assert R.get("low", {}).get("weeks", {}).get("test", {}).get("rows", 0) > 0, "cheap-spike model trained"
    _ROWS["GOLD"] = toy.iloc[:4].to_dict("records"); lw = low_live(R, "GOLD"); assert lw and 0 < lw["p"] < 1, "cheap-spike live path"
    q = dict(bid=0.6, ask=0.62, tl=10, t1=now + 600, low=lw); board(Live(Meta(), {}), R, {"GOLD": (0.7, 0.61, q, "+$0")}, now + 600)
    print(summary(R)); print("selftest passed")


try: call_guard(time.time())          # bands are known from the first loop, not only after the first close (runs after every def: it needs chart_keys)
except Exception as e: print("call_guard:", e, flush=True)


if __name__ == "__main__":
    a = sys.argv[1:] or ["live"]
    cmds = dict(feedcheck=feedcheck, live=live, build=build, train=lambda: (train(), persist("kwhale: retrain")), selftest=selftest, doctor=doctor, recent=recent,
                report=lambda: print(open(f"{DIR}/report.md").read() if os.path.exists(f"{DIR}/report.md") else "no report yet"),
                testnotify=lambda: notify(f"Kalshi {lbl} scanner test", f"{TOPIC_ENV} works. Separate from your other alerts.", 4))
    cmds.get(a[0], lambda: print(__doc__))()
