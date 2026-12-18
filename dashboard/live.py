"""Kalshi 15-min live dashboard (2026-12-14). Runs on your own computer (Windows, Mac or Linux), read-only, public data
only — no Kalshi account, no keys, no trading. Start it, then open http://localhost:8090 (or the iPad address it prints).

    Windows:  double-click dashboard\\start_dashboard.bat        (or:  py dashboard\\live.py --ipad)
    Other:    python3 dashboard/live.py --ipad

--ipad also serves the page to other devices on your home Wi-Fi. Your ntfy topic (to show the bot's real calls) is typed
into the page once and saved in dashboard/ntfy_topic.txt on this computer only (git-ignored).

Feeds: Coinbase price stream (live, all coins) · Coinbase order book + trades (2 s for the coin on screen) · Coinbase
1-min candles · Kraken trades · Kalshi open window, order book and trades · your ntfy topic (live stream).
Reads use the bot's own math: spot vs target in volatility units (σ), the 🔐 lock rule (|z| ≥ 2.5, 3-8 min left,
80-97¢), the 🎯 close projection (trend.proj_feats + proj.json), 4h/1h trend, 📦 boxes and swing levels.
"""
import bisect, json, math, os, re, socket, sys, threading, time, traceback
from collections import deque
from datetime import datetime
from http.server import ThreadingHTTPServer, BaseHTTPRequestHandler
from urllib.parse import urlparse, parse_qs
import numpy as np, requests

HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(HERE); sys.path.insert(0, ROOT)
import trend as T
VERSION = "2026-12-18.1 · call grade + live FLIP RISK line · below-normal markets go DATA ONLY · KEY SIGNALS box: whales $5K+ and bullish/bearish signals for the next few min · 🐋 whale tiers from backtests (position-altering / confirms / against) · alerts only for the market on screen · 3-stage calls on every market (opening 13m · check-in 10m · 🔒 final 5m) · 2-min live feed · 🐋 whale alerts"
import engine as EN
import dellmodel as DM
import learn as LN                                               # the Dell learning from its own results (learn.json)
LEARN = LN.Learn()
import stages as SG                                              # 3-stage calls on every market, 2-min feed, whale alerts
STG = SG.Stages()
STG.on_screen = lambda c: time.time() - FOCUS.get(c, 0) < 15    # whale pushes only for the market a page is showing
SLOCK = {}                                                       # one state() at a time per market (page + background sweep)                                           # the Dell's own model % (the bots' exact model code, run here)

# ---------------- the terminal engine (engine.py): its own calls, logged and graded here ----------------
EP = {"crypto": EN.load("crypto"), "commodity": EN.load("commodity")}
try: ENG_INFO = json.load(open(os.path.join(os.path.dirname(os.path.abspath(EN.__file__)), "engine.json")))
except Exception: ENG_INFO = {}
ENG_ST, ENG_OUT = {}, {}
ENG_FILE = os.path.join(os.path.dirname(os.path.abspath(__file__)), "engine_calls.json")
try: ENG_CALLS = json.load(open(ENG_FILE))
except Exception: ENG_CALLS = []
ENG_LOCK = threading.Lock()


def eng_save():
    try:
        with ENG_LOCK: json.dump(ENG_CALLS[-3000:], open(ENG_FILE, "w"))
    except Exception: pass

KALSHI = "https://api.elections.kalshi.com/trade-api/v2"
CB = "https://api.exchange.coinbase.com"
KR = {"BTC": "XBTUSD", "DOGE": "XDGUSD"}
BIG = {"BTC": 10000, "ETH": 10000, "SOL": 5000, "BNB": 5000, "XRP": 5000, "DOGE": 2500, "HYPE": 2500, "ZEC": 2500, "NEAR": 1000}
COINS = {c: dict(cb=f"{c}-USD", kr=KR.get(c, f"{c}USD"), k=f"KX{c}15M", big=float(os.getenv("BIG_USD") or BIG[c]))
         for c in ("BTC", "ETH", "SOL", "XRP", "DOGE", "BNB", "HYPE", "ZEC", "NEAR")}
FIVE = ("BTC", "ETH", "SOL", "XRP", "DOGE")                              # the 5-coin bot; the other 4 come from crypto9
# Commodities: Kalshi settles each 15-min window on Pyth's 1-min close (strike = Pyth's close at the window start). Pyth's own
# price API needs a key, so live price here = Kalshi-implied (strike + Kalshi's UP price + volatility), checked against Yahoo
# futures (≈10 min delayed, shifted to Pyth's level with the basis seen at recent settlements) and, for gold, PAXG (24/7 token).
COMMS = ("GOLD", "SILVER", "WTI", "BRENT", "COPPER", "NATGAS", "PALLADIUM", "PLATINUM")    # Kalshi's on-screen order
UNIT = {"GOLD": "oz", "SILVER": "oz", "PLATINUM": "oz", "PALLADIUM": "oz", "WTI": "bbl", "BRENT": "bbl", "NATGAS": "MMBtu", "COPPER": "lb"}
CWHALE, CWHALE_ALERT = 500.0, 5000.0                                     # the commodity bot's whale sizes (merged Kalshi orders)
# Live commodity trading: Hyperliquid's trade.xyz perps (24/7, public, no key) track the same futures. Their mid sat within a few
# cents of Kalshi's strikes in the 2026-12-15 probe (gold 3705.15 vs 3706.21, silver 42.85 vs 42.83, WTI 75.66 vs 75.68), so the
# live price, 1-min candles, buy/sell pressure and book for commodities come from there, shifted by the basis seen at settlements.
HL = {"GOLD": "xyz:GOLD", "SILVER": "xyz:SILVER", "WTI": "xyz:CL", "BRENT": "xyz:BRENTOIL", "COPPER": "xyz:COPPER",
      "NATGAS": "xyz:NATGAS", "PALLADIUM": "xyz:PALLADIUM", "PLATINUM": "xyz:PLATINUM"}
HL_BIG = {"GOLD": 20000.0, "SILVER": 20000.0, "WTI": 20000.0, "BRENT": 20000.0, "COPPER": 5000.0, "NATGAS": 10000.0, "PALLADIUM": 2000.0, "PLATINUM": 3000.0}
HL_API = "https://api.hyperliquid.xyz/info"
MARKETS = list(COINS) + list(COMMS)
GROUP = {**{c: "crypto" for c in COINS}, **{c: "commodity" for c in COMMS}}
SERIES = {c: f"KX{c}15M" for c in MARKETS}
YH = requests.Session(); YH.headers["User-Agent"] = "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/131.0 Safari/537.36"
LOCK_Z, LOCK_LO, LOCK_HI, LOCK_TL = 2.5, 0.80, 0.97, (3.0, 8.0)        # same as kalshi_whale.py
LAG_MIN = float(os.getenv("LAG_MIN", 0.05))                             # ⏱ lag: a side priced this far under its fair value
LAG_AGE = 240                                                           # use the bot's model % for up to 4 min after its push
LAG_SIDES = os.getenv("LAG_SIDES", "DOWN")                               # only DOWN lags paid in both halves (UP lost in older days)
LAG_NOTE = "tested 6 days (DOWN, 4-8 min left, 40-70¢): ≥5¢ 67% right, +15%/$ · STRONG ≥10¢ 68% right, +23%/$ (both halves)"


def _proj(d):
    try: return json.load(open(os.path.join(ROOT, d, "proj.json")))
    except Exception: return {}
PROJ = {"kcrypto": _proj("kcrypto"), "kcrypto9": _proj("kcrypto9"), "kwhale": _proj("kwhale")}
S = {c: dict(px=None, px_t=0, ticks=deque(maxlen=1200), book=None, walls={}, pulls=deque(maxlen=60), trades=deque(maxlen=30000), seen={},
             kr=deque(maxlen=3000), kr_last=None, mk=None, kbook=None, kh=deque(maxlen=600), lag0=None, ktr=deque(maxlen=600), candles=None, chart=None, boxes=None, err="",
             fut=None, fut_px=None, fut_t=0, basis=None, settled=[], bt=None, bt_t=0, paxg=deque(maxlen=2000), closed=False,
             depth=deque(maxlen=40), lc=None, sc=deque(maxlen=300), vol={}, lk=threading.Lock(), hl_px=None, hl_t=0, hlc=None, hlc_t=0, hb=None)
     for c in MARKETS}
BOT = dict(feed=deque(maxlen=120), last={}, model={}, ok=False, err="", topics={}, gen=0, seen=set(), last_id=None)
CALLS = {c: [] for c in MARKETS}                                          # the bot's calls (from ntfy) + results
EVENTS = {}                                                               # (coin, ticker) -> this round's log
FOCUS = {}                                                                # coin -> last time a page showed it (fast refresh)
H = requests.Session(); H.headers["User-Agent"] = "kalshi-live-dashboard/1.1"
TOPIC_FILE = {"crypto": os.path.join(HERE, "ntfy_topic.txt"), "commodity": os.path.join(HERE, "ntfy_topic_commodity.txt")}


def ts_of(s):
    try: return datetime.fromisoformat(str(s).replace("Z", "+00:00")).timestamp()
    except Exception: return 0.0


KLOCK = threading.Lock(); KNEXT = [0.0]
KGAP = float(os.getenv("KALSHI_GAP", 0.15))          # ≤ ~6-7 Kalshi requests a second across all coins (it answers 429 above its limit)


def get(url, **p):
    kal = url.startswith(KALSHI)
    for i in range(3):
        if kal:
            with KLOCK:
                w = KNEXT[0] - time.time(); KNEXT[0] = max(KNEXT[0], time.time()) + KGAP
            if w > 0: time.sleep(w)
        r = H.get(url, params=p, timeout=8)
        if r.status_code == 429 and i < 2:
            with KLOCK: KNEXT[0] = max(KNEXT[0], time.time() + 2 * (i + 1))
            continue
        r.raise_for_status(); return r.json()


def focused(c): return time.time() - FOCUS.get(c, 0) < 15


def loop(fn, fast, slow, c):
    """Run fn(c) every `fast` s while the coin is on someone's screen, else every `slow` s (None = pause)."""
    def run():
        last = 0.0
        while True:
            every = fast if focused(c) else slow
            if every is not None and time.time() - last >= every:
                last = time.time()
                try:
                    fn(c)
                    if S[c]["err"].startswith(fn.__name__): S[c]["err"] = ""
                except Exception as e: S[c]["err"] = f"{fn.__name__}: {str(e)[:100]}"
            time.sleep(0.25)
    threading.Thread(target=run, daemon=True).start()


# ---------------- Coinbase ----------------
def add_trade(c, t, p, q, sd, tid=None):
    """One trade into the tape (deduped), the per-minute buy/sell $ and the forming 1-min candle."""
    with S[c]["lk"]: _add_trade(c, t, p, q, sd, tid)


def _add_trade(c, t, p, q, sd, tid):
    s = S[c]
    if tid is not None:
        if tid in s["seen"]: return
        s["seen"][tid] = 1
        if len(s["seen"]) > 60000:
            for k in list(s["seen"])[:30000]: del s["seen"][k]
    tr = s["trades"]
    if tr and t < tr[-1][0]:                                              # backfill older than the tape's end: insert in order
        L = list(tr); bisect.insort(L, (t, p, q, sd)); tr.clear(); tr.extend(L[-tr.maxlen:])
    else: tr.append((t, p, q, sd))
    m = int(t // 60 * 60); v = s["vol"].setdefault(m, [0.0, 0.0]); v[0 if sd > 0 else 1] += p * q
    if len(s["vol"]) > 700:
        for k in sorted(s["vol"])[:200]: del s["vol"][k]
    if GROUP[c] == "crypto" and (s["lc"] is None or m >= s["lc"]["time"]): live_candle(s, t, p)


def cb_stream():
    """Coinbase's public feed for all 9 coins: 'matches' = every trade (size + side) for pressure and candles, 'ticker' = price."""
    import websocket
    rev = {v["cb"]: k for k, v in COINS.items()}
    while True:
        try:
            ws = websocket.create_connection("wss://ws-feed.exchange.coinbase.com", timeout=30)
            ws.send(json.dumps({"type": "subscribe", "product_ids": list(rev), "channels": ["ticker", "matches", "heartbeat"]}))
            for c in COINS: S[c]["bf"] = True                                  # backfill the gap since the last connection
            while True:
                m = json.loads(ws.recv())
                if m.get("type") in ("match", "last_match") and m.get("product_id") in rev:
                    c = rev[m["product_id"]]; t = ts_of(m["time"]); px = float(m["price"]); tid = m.get("trade_id"); s_ = S[c]
                    if tid and s_.get("last_tid") and tid > s_["last_tid"] + 1 and m["type"] == "match":   # Coinbase numbers trades 1, 2, 3…:
                        s_["gap_lo"] = min(s_.get("gap_lo") or s_["last_tid"], s_["last_tid"]); s_["bf"] = True   # a jump = trades we missed
                    if tid: s_["last_tid"] = max(s_.get("last_tid") or 0, tid)
                    add_trade(c, t, px, float(m["size"]), 1 if m["side"] == "sell" else -1, m.get("trade_id"))   # maker sell = taker BUY
                    S[c]["px"], S[c]["px_t"] = px, time.time()
                elif m.get("type") == "ticker" and m.get("product_id") in rev:
                    c = rev[m["product_id"]]; now = time.time(); px = float(m["price"]); s = S[c]
                    s["px"], s["px_t"] = px, now; live_candle(s, now, px)
                    if s["ticks"] and now - s["ticks"][-1][0] < 1: s["ticks"][-1] = (s["ticks"][-1][0], px)
                    else: s["ticks"].append((now, px))
        except Exception: time.sleep(3)


def live_candle(s, now, px):
    """1-min candles built from every trade on the live stream: the forming candle updates on each trade, so the chart
    is live (Coinbase's candle API only shows a minute after it closes, and the page used to reload it every 15 s)."""
    m = int(now // 60 * 60); lc = s["lc"]
    if lc is None or lc["time"] != m:
        if lc is not None:
            s["sc"].append(lc)
        s["lc"] = dict(time=m, open=px, high=px, low=px, close=px)
    else: lc["high"] = max(lc["high"], px); lc["low"] = min(lc["low"], px); lc["close"] = px


def merged_candles(c, n=150):
    """Coinbase's 1-min history + the minutes the live stream saw whole + the forming candle (as dicts)."""
    s = S[c]; d = s["candles"]; out = {}
    if d is not None:
        for t, o, h, l, cl in zip(d.ts.tail(n), d.o.tail(n), d.h.tail(n), d.l.tail(n), d.c.tail(n)): out[int(t)] = dict(time=int(t), open=o, high=h, low=l, close=cl)
    live = list(s["sc"]) + ([s["lc"]] if s["lc"] else []); last = live[-1]["time"] if live else None
    for k in live:
        t = k["time"]
        if t not in out: out[t] = dict(k); continue                       # Coinbase hasn't published this minute yet: the stream's
        o = out[t]                                                        # official minute: keep its open, extend with live trades;
        out[t] = dict(time=t, open=o["open"], high=max(o["high"], k["high"]), low=min(o["low"], k["low"]),
                      close=k["close"] if t == last or s.get("candles_t", 0) < t + 60 else o["close"])   # live close unless Coinbase's copy is final
    res = [out[t] for t in sorted(out)][-n:]
    for k in res:
        k["high"] = max(k["high"], k["open"], k["close"]); k["low"] = min(k["low"], k["open"], k["close"])
        v = s["vol"].get(k["time"])
        k["bv"], k["sv"] = (v[0], v[1]) if v else (0.0, 0.0)
    return res


def hl_merged(c, n=150):
    """Commodities: Hyperliquid 1-min history + candles built live from its mid price, shifted to Pyth's level (hb)."""
    s = S[c]; out = {}; b = s["hb"] or 0.0
    for k in (s["hlc"] or [])[-n:]: out[k["time"]] = dict(k)
    live = list(s["sc"]) + ([s["lc"]] if s["lc"] else [])
    for k in live:
        t = k["time"]; o = out.get(t)
        out[t] = dict(k) if o is None else dict(time=t, open=o["open"], high=max(o["high"], k["high"]), low=min(o["low"], k["low"]), close=k["close"])
    res = [out[t] for t in sorted(out)][-n:]
    for k in res:
        for f in ("open", "high", "low", "close"): k[f] = k[f] + b
        v = s["vol"].get(k["time"]); k["bv"], k["sv"] = (v[0], v[1]) if v else (0.0, 0.0)
    return res


def candles_of(c, n=150):
    if GROUP[c] == "crypto": return merged_candles(c, n)
    return hl_merged(c, n) if (S[c]["hlc"] or S[c]["lc"]) else []


def hl_post(body):
    r = H.post(HL_API, json=body, timeout=10); r.raise_for_status(); return r.json()


def hl_candles(c):
    """Hyperliquid 1-min history (8 h) + the HL → Pyth basis from recent settlements (Pyth close − HL close, same minute)."""
    s = S[c]; now = time.time()
    j = hl_post({"type": "candleSnapshot", "req": {"coin": HL[c], "interval": "1m", "startTime": int((now - 8 * 3600) * 1000), "endTime": int(now * 1000)}})
    cs = [dict(time=int(x["t"] // 1000), open=float(x["o"]), high=float(x["h"]), low=float(x["l"]), close=float(x["c"])) for x in j]
    if cs: s["hlc"] = cs; s["hlc_t"] = now
    st = [r for r in s["settled"] if r["close"]]
    if cs and st:
        ts_ = [k["time"] for k in cs]; b = []
        for r in st[-8:]:
            i = bisect.bisect_right(ts_, int(r["t1"]) - 60) - 1             # HL's last candle at or before Pyth's settlement minute
            if i >= 0 and int(r["t1"]) - 60 - ts_[i] <= 300: b.append(r["close"] - cs[i]["close"])
        if b: s["hb"] = float(np.median(b))


HLW = {"t": 0.0}                                                        # last message of any kind from Hyperliquid (incl. pong)


def hl_ok(s, now):
    """A quiet book (gold at night, platinum) sends no update for a while: its last mid stays valid while the feed is connected."""
    return bool(s["hl_px"]) and now - s["hl_t"] < 300 and now - HLW["t"] < 30


def hl_stream():
    """Hyperliquid websocket: every commodity perp trade (taker side) + its order book (mid price, depth) as it changes."""
    import websocket
    rev = {v: k for k, v in HL.items()}
    while True:
        try:
            ws = websocket.create_connection("wss://api.hyperliquid.xyz/ws", timeout=30); ws.settimeout(10)
            for coin in HL.values():
                ws.send(json.dumps({"method": "subscribe", "subscription": {"type": "trades", "coin": coin}}))
                ws.send(json.dumps({"method": "subscribe", "subscription": {"type": "l2Book", "coin": coin}}))
            last = time.time()
            while True:
                if time.time() - last > 20: ws.send(json.dumps({"method": "ping"})); last = time.time()
                try: m = json.loads(ws.recv()); HLW["t"] = time.time()
                except websocket.WebSocketTimeoutException: continue
                ch = m.get("channel"); d = m.get("data")
                if ch == "trades":
                    for x in d or []:
                        c = rev.get(x.get("coin"))
                        if c: add_trade(c, x["time"] / 1000, float(x["px"]), float(x["sz"]), 1 if x["side"] == "B" else -1, x.get("tid"))
                elif ch == "l2Book" and d:
                    c = rev.get(d.get("coin")); lv = d.get("levels") or [[], []]
                    if not c or not lv[0] or not lv[1]: continue
                    bids = [(float(x["px"]), float(x["sz"])) for x in lv[0]]; asks = [(float(x["px"]), float(x["sz"])) for x in lv[1]]
                    now = time.time(); s = S[c]; mid = (bids[0][0] + asks[0][0]) / 2
                    s["hl_px"], s["hl_t"] = mid, now; live_candle(s, now, mid)
                    if not s["book"] or now - s["book"]["t"] >= 1: book_proc(c, bids, asks, now)
        except Exception: time.sleep(3)


def live_read(c):
    """The forming 1/5/15-min candles right now: direction, body and wicks, plus the newest fair value gaps (info)."""
    cs = candles_of(c, 240)
    if len(cs) < 20: return None
    def agg(m):
        out = []
        for k in cs:
            b = k["time"] // (m * 60) * (m * 60)
            if out and out[-1]["time"] == b: x = out[-1]; x["high"] = max(x["high"], k["high"]); x["low"] = min(x["low"], k["low"]); x["close"] = k["close"]
            else: out.append(dict(time=b, open=k["open"], high=k["high"], low=k["low"], close=k["close"]))
        return out
    res = {}
    for m in (1, 5, 15):
        a = agg(m)
        for x in a: x["high"] = max(x["high"], x["open"], x["close"]); x["low"] = min(x["low"], x["open"], x["close"])
        f = a[-1]; rng = max(f["high"] - f["low"], 1e-12)
        uw = (f["high"] - max(f["open"], f["close"])) / rng; lw = (min(f["open"], f["close"]) - f["low"]) / rng; pos = (f["close"] - f["low"]) / rng
        gap = None                                                         # newest gap among the closed candles (last 6)
        for i in range(len(a) - 2, max(len(a) - 8, 1), -1):
            if a[i]["low"] > a[i - 2]["high"]: gap = dict(dir=1, lo=a[i - 2]["high"], hi=a[i]["low"], ago=len(a) - 2 - i); break
            if a[i]["high"] < a[i - 2]["low"]: gap = dict(dir=-1, lo=a[i]["high"], hi=a[i - 2]["low"], ago=len(a) - 2 - i); break
        closed = a[-4:-1]
        run = 1 if closed and all(x["close"] > x["open"] for x in closed) and len(closed) == 3 else -1 if len(closed) == 3 and all(x["close"] < x["open"] for x in closed) else 0
        left = (f["time"] + m * 60 - time.time())
        res[f"{m}m"] = dict(infvg=infvg(cs, m) if m > 1 else 0, dir=1 if f["close"] > f["open"] else -1 if f["close"] < f["open"] else 0, body=(f["close"] / f["open"] - 1) * 100,
                            uw=uw, lw=lw, wick=-1 if uw >= .55 and pos <= .5 else 1 if lw >= .55 and pos >= .5 else 0, left=max(0, left), gap=gap, run=run)
    return res


def infvg(cs, mins=5):
    """research_fvg's 'price inside an unfilled gap' on the last CLOSED `mins`-min candle: -1 bearish, +1 bullish, 0 none.
    Gaps formed in the last 12 candles; a bearish gap is filled once a high reaches its top (mirror for bullish)."""
    now = time.time(); b = {}
    for k in cs:
        t = k["time"] // (mins * 60) * (mins * 60)
        if t + mins * 60 > now: continue                                # skip the forming candle
        x = b.get(t)
        if x is None: b[t] = dict(o=k["open"], h=k["high"], l=k["low"], c=k["close"], n=1)
        else: x["h"] = max(x["h"], k["high"]); x["l"] = min(x["l"], k["low"]); x["c"] = k["close"]; x["n"] += 1
    a = [b[t] for t in sorted(b) if b[t]["n"] >= mins - 1]
    if len(a) < 3: return 0
    gaps = []; v = 0
    for i in range(len(a)):
        h, l, c = a[i]["h"], a[i]["l"], a[i]["c"]
        if i >= 2 and h < a[i - 2]["l"]: gaps.append([i, h, a[i - 2]["l"], -1])
        if i >= 2 and l > a[i - 2]["h"]: gaps.append([i, a[i - 2]["h"], l, 1])
        gaps = [g for g in gaps if i - g[0] <= 12 and not ((g[3] < 0 and h >= g[2]) or (g[3] > 0 and l <= g[1]))]
        ins = [g[3] for g in gaps if g[1] <= c <= g[2] or (g[3] < 0 and g[1] * 0.999 < c < g[1]) or (g[3] > 0 and g[2] < c < g[2] * 1.001)]
        v = ins[-1] if ins else 0
    return v


def cb_ticker(c):                                    # backup if the price stream drops
    if time.time() - S[c]["px_t"] < 5: return
    j = get(f"{CB}/products/{COINS[c]['cb']}/ticker"); now = time.time()
    S[c]["px"], S[c]["px_t"] = float(j["price"]), now; S[c]["ticks"].append((now, float(j["price"])))


def step_of(px):
    raw = px * 2e-4; e = 10 ** math.floor(math.log10(raw)); return min((1, 2, 5, 10), key=lambda m: abs(m * e - raw)) * e


def cb_book(c):
    j = get(f"{CB}/products/{COINS[c]['cb']}/book", level=2)
    book_proc(c, [(float(p), float(q)) for p, q, *_ in j.get("bids", [])], [(float(p), float(q)) for p, q, *_ in j.get("asks", [])], time.time())


def book_proc(c, bids, asks, now):
    s = S[c]
    if not bids or not asks: return
    mid = (bids[0][0] + asks[0][0]) / 2; st = step_of(mid); rd = lambda x: round(x, 12)
    def binned(lv, down):
        out = {}
        for p, q in lv:
            k = rd((math.floor(p / st) if down else math.ceil(p / st)) * st); out[k] = out.get(k, 0) + q
        return out
    B, A = binned(bids, True), binned(asks, False)
    near = sorted(B.items(), reverse=True)[:10] + sorted(A.items())[:10]; med = float(np.median([q for _, q in near])) if near else 0.0
    # 🚩 pulled wall: a big level (≥ 4× the typical nearby size, resting ≥ 6 s) that vanishes once price gets within 3 steps,
    # without that much trading at its price — the "FAKE?" walls on the screens you sent.
    old = s["walls"]; new = {"buy": {}, "sell": {}}
    for side, cur in (("buy", B), ("sell", A)):
        for k, q in cur.items():
            if abs(k - mid) <= 10 * st and q >= 4 * med:
                q0, t0 = old.get(side, {}).get(k, (q, now)); new[side][k] = (max(q, q0), t0)
        for k, (q0, t0) in old.get(side, {}).items():
            if k in new[side]: continue
            q1 = cur.get(k, 0.0)
            if q1 < 0.4 * q0:
                if now - t0 >= 6 and abs(k - mid) <= 3 * st:
                    traded = sum(t[2] for t in list(s["trades"])[-600:] if t[0] >= t0 and abs(t[1] - k) <= st)
                    if traded < 0.3 * (q0 - q1): s["pulls"].append(dict(t=now, side=side, px=k, q=q0 - q1))
            elif abs(k - mid) <= 10 * st: new[side][k] = (q0, t0)
    s["walls"] = new
    dsum = lambda lv, lo, hi: sum(q for p, q in lv if lo <= p <= hi)
    bq, aq = dsum(bids, mid * 0.999, mid), dsum(asks, mid, mid * 1.001)
    recent = [p for p in s["pulls"] if now - p["t"] < 120]
    # depth bands for the BOOK model, measured like the backtest (Binance 30 s snapshots): $ resting within ±0.2/1/2 %
    if not s["depth"] or now - s["depth"][-1]["t"] >= 28:
        nb = lambda lv, lo, hi: sum(p * q for p, q in lv if lo <= p <= hi)
        bd = {f: nb(bids, mid * (1 - f / 100), mid) for f in (0.2, 1.0, 2.0)}; ad = {f: nb(asks, mid, mid * (1 + f / 100)) for f in (0.2, 1.0, 2.0)}
        ib = lambda f: (bd[f] - ad[f]) / (bd[f] + ad[f]) if bd[f] + ad[f] else 0.0
        s["depth"].append(dict(t=now, i02=ib(0.2), i1=ib(1.0), i2=ib(2.0), a1=ad[1.0], b1=bd[1.0]))
    s["book"] = dict(t=now, mid=mid, step=st, bids=sorted(B.items(), reverse=True)[:8], asks=sorted(A.items())[:8], med=med,
                     imb=(bq - aq) / (bq + aq) if bq + aq else 0.0, bq=bq, aq=aq,
                     fake_buy=sum(1 for p in recent if p["side"] == "buy"), fake_sell=sum(1 for p in recent if p["side"] == "sell"),
                     fake_lv=[(p["side"], p["px"]) for p in recent][-6:])


def cb_trades(c):
    """Backfill only (the live stream carries every trade): on start/reconnect, and every so often to plug any hole."""
    s = S[c]
    if not s.get("bf") and time.time() - s.get("bf_t", 0) < 60: return
    lo = s.get("gap_lo"); url = f"{CB}/products/{COINS[c]['cb']}/trades"; j = get(url, limit=1000); pages = 1
    first = not s.get("filled"); s["filled"] = True
    while j and pages < 12 and ((lo and min(x["trade_id"] for x in j) > lo + 1) or (first and min(ts_of(x["time"]) for x in j) > time.time() - 900)):     # page back until the missed trades are covered
        for x in reversed(j): add_trade(c, ts_of(x["time"]), float(x["price"]), float(x["size"]), 1 if x["side"] == "sell" else -1, x.get("trade_id"))
        j = get(url, limit=1000, after=min(x["trade_id"] for x in j)); pages += 1
    for x in reversed(j or []):                                            # side = maker's: maker sell = taker BUY
        add_trade(c, ts_of(x["time"]), float(x["price"]), float(x["size"]), 1 if x["side"] == "sell" else -1, x.get("trade_id"))
    s["bf"] = False; s["bf_t"] = time.time(); s["gap_lo"] = None


def cb_candles(c):
    s = S[c]; now = time.time()
    d = T.coinbase_candles(COINS[c]["cb"], now - 8 * 3600, now, 60)          # same 8 h of 1-min candles the bot uses
    if len(d): s["candles"] = d; s["candles_t"] = now
    if s["chart"] is None or now - s["chart"]["t"] > 300:                    # 📈 4h / 1h trend from closed hourlies
        h = T.coinbase_candles(COINS[c]["cb"], now - 600 * 3600, now, 3600); r = {"t": now}
        for tf, cd in (("4h", T.to_4h(h, True)), ("1h", T.to_1h(h))):
            cd = T.indicators(cd); i = int(np.searchsorted(cd.te.values, now, side="right") - 1) if len(cd) else -1
            if i >= 50: x = cd.iloc[i]; r[tf] = dict(trend=x.trend, txt=T.text(x, tf), pat=x.pat, rsi=float(x.rsi))
        s["chart"] = r
    if focused(c) and (s["bt"] is None or now - s["bt_t"] > 1800):           # 📊 3 days of 1-min candles for the live backtest
        d3 = T.coinbase_candles(COINS[c]["cb"], now - 3 * 86400, now, 60)
        if len(d3) > 1000: s["bt"] = backtest_table(d3); s["bt_t"] = now
    if focused(c) and len(d) > 120:                                           # 📦 boxes + swing levels
        sn = T.boxes(d, "1m", n_sw=10, snaps=[now]).get(now) or {}
        s5 = T.boxes(T.resample(d, 300), "5m", n_sw=4, snaps=[now]).get(now) or {}
        s["boxes"] = dict(boxes=(sn.get("boxes") or []) + (s5.get("boxes") or []), sweep=sn.get("sweep") or s5.get("sweep") or 0,
                          swl=sn.get("swl"), swh=sn.get("swh"), swl2=s5.get("swl"), swh2=s5.get("swh"), snap=sn)


# ---------------- Kraken (second exchange: price and who's buying) ----------------
def kr_trades(c):
    s = S[c]
    if s["kr_last"] is None or time.time() - (s["kr"][-1][0] if s["kr"] else 0) > 900:
        s["kr_last"] = str(int((time.time() - 600) * 1e9))                  # start 10 min back (since=0 would mean the oldest trades ever)
    j = get("https://api.kraken.com/0/public/Trades", pair=COINS[c]["kr"], since=s["kr_last"])
    if j.get("error"): raise RuntimeError(",".join(j["error"]))
    res = j.get("result") or {}; s["kr_last"] = res.get("last", s["kr_last"])
    for k, v in res.items():
        if k != "last":
            for x in v: s["kr"].append((float(x[2]), float(x[0]), float(x[1]), 1 if x[3] == "b" else -1))


# ---------------- Kalshi ----------------
def k_market(c):
    s = S[c]; m = s["mk"]
    if m and m["t1"] - time.time() > 2 and time.time() - m["t"] < 120: return
    ms = get(f"{KALSHI}/markets", series_ticker=SERIES[c], status="open", limit=5).get("markets") or []
    ms = [x for x in ms if x.get("floor_strike") is not None and ts_of(x["close_time"]) > time.time() + 1]
    if ms: s["gap0"] = None
    elif not s.get("gap0"): s["gap0"] = time.time()
    s["closed"] = bool(s.get("gap0")) and time.time() - s["gap0"] > 90      # a fresh window can take ~a minute to list
    if not ms:
        if m and m["t1"] < time.time(): s["mk"] = None; s["kbook"] = None      # no open window: daily break / weekend / halt
        return
    x = min(ms, key=lambda x: x["close_time"])
    if not m or m["tk"] != x["ticker"]: s["ktr"].clear(); s["kbook"] = None
    t1 = ts_of(x["close_time"]); s["mk"] = dict(tk=x["ticker"], strike=float(x["floor_strike"]), t1=t1, t0=t1 - 900, t=time.time())


def k_book(c):
    m = S[c]["mk"]
    if not m: return
    j = get(f"{KALSHI}/markets/{m['tk']}/orderbook", depth=10); ob = j.get("orderbook_fp") or j.get("orderbook") or {}
    def lv(k):
        if ob.get(f"{k}_dollars"): return [(float(p), float(q)) for p, q in ob[f"{k}_dollars"]]
        return [(float(p) / 100, float(q)) for p, q in (ob.get(k) or [])]
    y, n = sorted(lv("yes"), reverse=True), sorted(lv("no"), reverse=True)
    S[c]["kbook"] = dict(t=time.time(), tk=m["tk"], yb=y[0][0] if y else None, ya=round(1 - n[0][0], 4) if n else None, yes=y[:6], no=n[:6])
    kb = S[c]["kbook"]
    if kb["yb"] is not None and kb["ya"] is not None: S[c]["kh"].append((kb["t"], m["tk"], (kb["yb"] + kb["ya"]) / 2))


def k_trades(c):
    m = S[c]["mk"]
    if not m: return
    j = get(f"{KALSHI}/markets/trades", ticker=m["tk"], limit=100); s = S[c]; have = {t[3] for t in s["ktr"]}
    for x in reversed(j.get("trades") or []):
        if x.get("trade_id") in have: continue
        yp = float(x.get("yes_price_dollars") or (x.get("yes_price") or 0) / 100); q = float(x.get("count_fp") or x.get("count") or 0)
        s["ktr"].append((ts_of(x.get("created_time")), x.get("taker_side"), q * (yp if x.get("taker_side") == "yes" else 1 - yp), x.get("trade_id"), yp))


def k_settled(c):
    """Last 24 settled windows: result and the settlement price (for commodities: Pyth's close, used for the futures basis)."""
    ms = get(f"{KALSHI}/markets", series_ticker=SERIES[c], status="settled", limit=24).get("markets") or []
    out = []
    for x in ms:
        if x.get("result") not in ("yes", "no"): continue      # just closed, not determined yet: never read as DOWN (2026-12-14 fix)
        try: ev_ = float(x.get("expiration_value")) if x.get("expiration_value") not in (None, "") else None
        except ValueError: ev_ = None
        out.append(dict(t1=ts_of(x["close_time"]), tk=x["ticker"], strike=float(x["floor_strike"]) if x.get("floor_strike") is not None else None,
                        close=ev_, up=x.get("result") == "yes"))
    S[c]["settled"] = sorted(out, key=lambda r: r["t1"])


# ---------------- commodities: Yahoo futures (trend, levels, backtest; ≈10 min delayed) + PAXG ----------------
def yahoo(sym, interval, rng):
    r = YH.get(f"https://query1.finance.yahoo.com/v8/finance/chart/{sym}", params=dict(interval=interval, range=rng, includePrePost="true"), timeout=12)
    r.raise_for_status(); j = r.json()["chart"]["result"][0]; q = j["indicators"]["quote"][0]
    import pandas as pd
    d = pd.DataFrame(dict(ts=j.get("timestamp") or [], o=q.get("open") or [], h=q.get("high") or [], l=q.get("low") or [], c=q.get("close") or [], v=q.get("volume") or []))
    return d.dropna(subset=["o", "h", "l", "c"]).astype(float).drop_duplicates("ts").sort_values("ts").reset_index(drop=True)


def yf_bars(c):
    s = S[c]; now = time.time(); sym = T.YF[c]
    d = yahoo(sym, "1m", "1d")
    if len(d): s["fut"], s["fut_px"], s["fut_t"] = d, float(d.c.iloc[-1]), float(d.ts.iloc[-1]) + 60
    st = [r for r in s["settled"] if r["close"]]
    if len(d) and st:                                   # basis: futures 1-min close − Pyth settlement at the same minute
        cm = dict(zip(d.ts.astype(int), d.c)); b = [cm[int(r["t1"]) - 60] - r["close"] for r in st[-8:] if int(r["t1"]) - 60 in cm]
        if b: s["basis"] = float(np.median(b))
    if s["chart"] is None or now - s["chart"]["t"] > 600:                     # 📈 4h / 1h trend (CME 4h blocks) from futures hourlies
        h = yahoo(sym, "60m", "120d"); r = {"t": now}
        for tf, cd in (("4h", T.to_4h(h, False)), ("1h", T.to_1h(h))):
            if not len(cd): continue
            cd = T.indicators(cd); i = int(np.searchsorted(cd.te.values, now, side="right") - 1)
            if i >= 50: x = cd.iloc[i]; r[tf] = dict(trend=x.trend, txt=T.text(x, tf), pat=x.pat, rsi=float(x.rsi))
        s["chart"] = r
    if focused(c) and (s["bt"] is None or now - s["bt_t"] > 1800):           # 📊 5 days of 1-min futures for the live backtest + boxes
        d5 = yahoo(sym, "1m", "5d")
        if len(d5) > 500: s["bt"] = backtest_table(d5); s["bt_t"] = now; s["candles"] = d5
    if s["candles"] is not None and len(d): s["candles"] = (s["candles"].pipe(lambda x: x[x.ts < d.ts.iloc[0]]).pipe(lambda x: __import__("pandas").concat([x, d]))).tail(8000).reset_index(drop=True)
    elif len(d): s["candles"] = d
    dd = s["candles"]
    if focused(c) and dd is not None and len(dd) > 200:                       # 📦 boxes + swing levels on 5m / 15m (like the bot)
        d5m = T.resample(dd.tail(2000), 300)
        sn = T.boxes(d5m, "5m", n_sw=6, snaps=[now]).get(now) or {}; s15 = T.boxes(T.resample(dd.tail(4000), 900), "15m", n_sw=3, snaps=[now]).get(now) or {}
        s["boxes"] = dict(boxes=(sn.get("boxes") or []) + (s15.get("boxes") or []), sweep=sn.get("sweep") or s15.get("sweep") or 0,
                          swl=sn.get("swl"), swh=sn.get("swh"), swl2=s15.get("swl"), swh2=s15.get("swh"), snap=sn)


# ---------------- TradingView: technical ratings (public scanner, same numbers as its Technical Analysis widget) ----------------
TV_SYM = {"BTC": "COINBASE:BTCUSD", "ETH": "COINBASE:ETHUSD", "SOL": "COINBASE:SOLUSD", "XRP": "COINBASE:XRPUSD", "DOGE": "COINBASE:DOGEUSD",
          "BNB": "BINANCE:BNBUSDT", "HYPE": "COINBASE:HYPEUSD", "ZEC": "COINBASE:ZECUSD", "NEAR": "COINBASE:NEARUSD",
          "GOLD": "TVC:GOLD", "SILVER": "TVC:SILVER", "WTI": "TVC:USOIL", "BRENT": "TVC:UKOIL", "COPPER": "OANDA:XCUUSD",
          "NATGAS": "OANDA:NATGASUSD", "PLATINUM": "TVC:PLATINUM", "PALLADIUM": "TVC:PALLADIUM"}
TV_TF = (1, 5, 15, 60, 240)
TV = {"t": 0, "d": {}, "err": None}


def tv_label(x):
    if x is None: return "—"
    return "STRONG SELL" if x <= -0.5 else "SELL" if x <= -0.1 else "NEUTRAL" if x < 0.1 else "BUY" if x < 0.5 else "STRONG BUY"


def tv_scan(_=None):
    """One request for every market and timeframe (every 15 s): Recommend.All / MA / Other, RSI, close."""
    cols = [f"{k}|{tf}" for tf in TV_TF for k in ("Recommend.All", "Recommend.MA", "Recommend.Other", "RSI")] + ["close|1"]
    r = requests.post("https://scanner.tradingview.com/global/scan", timeout=15, headers={"User-Agent": "Mozilla/5.0", "Content-Type": "application/json"},
                      data=json.dumps({"symbols": {"tickers": list(TV_SYM.values()), "query": {"types": []}}, "columns": cols}))
    r.raise_for_status(); inv = {v: k for k, v in TV_SYM.items()}; d = {}
    for x in r.json().get("data", []):
        c = inv.get(x.get("s")); v = x.get("d") or []
        if not c: continue
        d[c] = dict(px=v[-1], tf={str(tf): dict(all=v[i * 4], ma=v[i * 4 + 1], osc=v[i * 4 + 2], rsi=v[i * 4 + 3]) for i, tf in enumerate(TV_TF)})
    TV.update(t=time.time(), d=d, err=None)


def tv_of(c, now):
    x = TV["d"].get(c)
    if not x or now - TV["t"] > 120: return None
    return dict(sym=TV_SYM[c], px=x["px"], age=round(now - TV["t"]), tf={k: dict(v, lab=tv_label(v["all"])) for k, v in x["tf"].items()})


def paxg(c):                                             # gold only: PAXG (gold token, trades 24/7, live)
    j = get(f"{CB}/products/PAXG-USD/ticker"); S[c]["paxg"].append((time.time(), float(j["price"])))


def backtest_table(d):
    """Every 15-min window in 1-min candles: at each minute, price vs the window's opening price in σ (bot's σ: 30 one-min
    returns), minutes left, and whether the window closed on that side. The page asks it 'from here, how often did it hold?'"""
    ts, o, c = d.ts.to_numpy(float), d.o.to_numpy(float), d.c.to_numpy(float); lr = np.diff(np.log(c), prepend=np.log(c[0]))
    idx = {int(t): i for i, t in enumerate(ts)}; Z, TL, UP = [], [], []
    for t0 in sorted({int(t) // 900 * 900 for t in ts}):
        ii = [idx.get(t0 + 60 * k) for k in range(15)]
        if any(i is None for i in ii) or ii[0] < 31: continue
        K = o[ii[0]]; up = c[ii[14]] >= K
        for m in range(1, 14):
            i = ii[m - 1]; sv = float(np.std(lr[i - 29:i + 1], ddof=1)) or 1e-6; tl = 15 - m
            Z.append(math.log(c[i] / K) / (sv * math.sqrt(max(tl - 0.5, 0.25)))); TL.append(tl); UP.append(up)
    return dict(z=np.array(Z), tl=np.array(TL), up=np.array(UP, bool), n_win=len(UP) // 13 if UP else 0, days=(ts[-1] - ts[0]) / 86400 if len(ts) else 0)


def bt_query(c, z, tl):
    """'From z σ with tl min left, the side price was on finished on that side X of N times' (widens the bin if thin)."""
    b = S[c]["bt"]
    if not b or z is None or tl is None or not len(b["z"]): return None
    side_up = z >= 0
    for dz, dt in ((0.25, 1.0), (0.5, 1.5), (1.0, 2.5)):
        k = (np.abs(b["z"] - z) <= dz) & (np.abs(b["tl"] - tl) <= dt)
        if k.sum() >= 25 or dz == 1.0:
            n = int(k.sum())
            if not n: return None
            held = int((b["up"][k] == side_up).sum())
            return dict(n=n, held=held, rate=held / n, dz=dz, dt=dt, side="UP" if side_up else "DOWN", days=b["days"], windows=b["n_win"])


# ---------------- the bot's real calls (your ntfy topic) ----------------
LINE = re.compile(r"^(⭐|🔒|🔐|🚨|👀|🙈|🚫)\S*\s*(" + "|".join(MARKETS) + r")\b(.*)$")
TITLE = re.compile(r"(?:^|·\s*)\S*\s*(" + "|".join(MARKETS) + r"): BUY (UP|DOWN)")
KIND = {"⭐": "CALL", "🔒": "HOLDING", "🔐": "LOCK", "🚨": "FLIPPED", "👀": "in play", "🙈": "skip", "🚫": "no call"}
LIVE = ("CALL", "HOLDING", "LOCK", "FLIPPED")


def note_bot(c, t, kind, side, line):
    prev = BOT["last"].get(c)
    if prev and prev["kind"] in LIVE and kind not in LIVE and int(prev["t"] // 900) == int(t // 900): return   # a sheet line doesn't erase a live call
    BOT["last"][c] = dict(t=t, kind=kind, side=side, line=line[:240])


def ntfy_stream(topic, gen):
    tg = {v: k for k, v in BOT["topics"].items()}
    while BOT["gen"] == gen:
        try:
            with H.get(f"https://ntfy.sh/{topic}/json", params={"since": BOT["last_id"] or "12h"}, stream=True, timeout=90) as r:
                BOT["ok"] = r.status_code == 200; BOT["err"] = "" if BOT["ok"] else f"ntfy {r.status_code}"
                for raw in r.iter_lines():
                    if BOT["gen"] != gen: return
                    if not raw: continue
                    m = json.loads(raw)
                    if m.get("event") != "message" or m.get("id") in BOT["seen"]: continue
                    BOT["seen"].add(m.get("id")); BOT["last_id"] = m.get("id")
                    t = float(m.get("time", time.time())); title = (m.get("title") or "").replace("🌐 ALL · ", "")
                    BOT["feed"].appendleft(dict(t=t, title=title[:160], group=tg.get(m.get("topic"), "crypto")))
                    g = TITLE.search(title)
                    if g: note_bot(g.group(1), t, "CALL", g.group(2), "⭐ " + title); log_call(g.group(1), t, "model", g.group(2), title)
                    for ln in (m.get("message") or "").splitlines():
                        g = LINE.match(ln.strip())
                        if not g: continue
                        em, c, rest = g.groups()
                        up, dn = bool(re.search(r"\bUP\b", rest)), bool(re.search(r"\bDOWN\b", rest))
                        side = "UP" if up and not dn else "DOWN" if dn and not up else None
                        if em == "🚨": side = "UP" if "flipped UP" in rest else "DOWN" if "flipped DOWN" in rest else side
                        elif side is None and up and dn: side = "UP" if rest.find("UP") < rest.find("DOWN") else "DOWN"
                        note_bot(c, t, KIND[em], side, em + " " + c + rest)
                        if side and em in "⭐🔐🚨": log_call(c, t, {"⭐": "model", "🔐": "lock", "🚨": "flip"}[em] + ("+lag" if em == "⭐" and "⏱" in rest else ""), side, rest)
                        elif side and "⏱ LAG" in rest: log_call(c, t, "lag", side, rest)
                        mm = re.search(r"model (\d+)%", rest)
                        if mm and side: BOT["model"][c] = dict(t=t, side=side, p=int(mm.group(1)) / 100)
        except Exception as e: BOT["ok"] = False; BOT["err"] = str(e)[:120]; time.sleep(5)


def log_call(c, t, branch, side, text):
    """One row per window per branch: the bot's ⭐ call, 🔐 lock, 🚨 flip or ⏱ lag (first time each shows up)."""
    if c not in CALLS: return
    t1 = (int(t) // 900 + 1) * 900
    if any(x["t1"] == t1 and x["branch"].split("+")[0] == branch.split("+")[0] for x in CALLS[c]): return
    if branch == "lag" and any(x["t1"] == t1 and x["branch"].startswith("model") for x in CALLS[c]): return
    a = re.search(r"vs ask (\d+)¢", text) or re.search(r"≤(\d+)¢", text)
    CALLS[c].append(dict(t=t, t1=t1, side=side, branch=branch, ask=int(a.group(1)) / 100 if a else None, minute=int((t - (t1 - 900)) // 60) + 1,
                         result=None, peak=None, tk=None))
    CALLS[c].sort(key=lambda x: x["t"]); del CALLS[c][:-60]
    ev(c, None, t, f"{'⭐ bot called' if branch.startswith('model') else '🔐 lock' if branch == 'lock' else '🚨 flipped to' if branch == 'flip' else '⏱ lag'} "
       f"{side}" + (f" at {int(a.group(1))}¢" if a else ""), t1=t1)


def ev(c, tk, t, text, t1=None):
    """Add a line to this round's log (shown under the gate array)."""
    t1 = t1 or (S[c]["mk"] or {}).get("t1")
    if not t1: return
    L = EVENTS.setdefault((c, int(t1)), [])
    if L and L[-1]["text"] == text: return
    L.append(dict(t=t, minute=max(1, int((t - (t1 - 900)) // 60) + 1), text=text)); del L[:-40]
    for k in [k for k in EVENTS if k[1] < time.time() - 3 * 3600]: EVENTS.pop(k, None)


def settle_loop():
    """Every minute: Kalshi results (and each call's peak price after it) for the call log."""
    while True:
        for c, rows in CALLS.items():
            todo = [x for x in rows if x["result"] is None and x["t1"] < time.time() - 20]
            if not todo: continue
            try:
                ms = get(f"{KALSHI}/markets", series_ticker=SERIES[c], status="settled", limit=100).get("markets") or []
                byt = {int(ts_of(m_["close_time"])): m_ for m_ in ms}
                for x in todo:
                    m_ = byt.get(x["t1"])
                    if not m_ or not m_.get("result"): continue
                    x["tk"] = m_["ticker"]; x["result"] = "WIN" if (m_["result"] == "yes") == (x["side"] == "UP") else "LOSS"
                    try: x["peak"] = peak_after(c, x)
                    except Exception: pass
                if S[c]["err"].startswith("results:"): S[c]["err"] = ""
            except Exception as e: S[c]["err"] = f"results: {str(e)[:80]}"
        time.sleep(60)


def peak_after(c, x):
    """Best price you could have sold the called side at after the call (Kalshi 1-min candles)."""
    j = get(f"{KALSHI}/series/{SERIES[c]}/markets/{x['tk']}/candlesticks", start_ts=int(x["t"]) - 60, end_ts=int(x["t1"]), period_interval=1)
    def v(d, k):
        if not isinstance(d, dict): return None
        if d.get(k + "_dollars") is not None: return float(d[k + "_dollars"])
        return float(d[k]) / 100 if d.get(k) is not None else None
    best = None
    for cd in j.get("candlesticks") or []:
        if cd.get("end_period_ts", 0) < x["t"]: continue
        p = v(cd.get("yes_bid"), "high") if x["side"] == "UP" else (1 - v(cd.get("yes_ask"), "low") if v(cd.get("yes_ask"), "low") is not None else None)
        if p is not None and 0 < p <= 1: best = p if best is None else max(best, p)
    return best


def set_topic(topic, group="crypto"):
    topic = (topic or "").strip()
    if topic and not re.fullmatch(r"[A-Za-z0-9_-]{1,64}", topic): raise ValueError("topic can only have letters, numbers, - and _")
    if group not in TOPIC_FILE: raise ValueError("unknown group")
    try:
        if topic: open(TOPIC_FILE[group], "w").write(topic)
        elif os.path.exists(TOPIC_FILE[group]): os.remove(TOPIC_FILE[group])
    except Exception: pass
    if topic: BOT["topics"][group] = topic
    else: BOT["topics"].pop(group, None)
    restart_ntfy()


def restart_ntfy():
    """One ntfy connection for both channels (crypto + commodity topics), replaying the last 12 h."""
    BOT["gen"] += 1; BOT["ok"] = False; BOT["feed"].clear(); BOT["last"].clear(); BOT["model"].clear(); BOT["seen"].clear(); BOT["last_id"] = None
    for v in CALLS.values(): v.clear()
    ts_ = ",".join(dict.fromkeys(BOT["topics"].values()))
    if ts_: threading.Thread(target=ntfy_stream, args=(ts_, BOT["gen"]), daemon=True).start()


def topic_on(c): return GROUP[c] in BOT["topics"]


# ---------------- reads (same math as the bot) ----------------
Phi = lambda x: 0.5 * (1 + math.erf(x / math.sqrt(2)))
from statistics import NormalDist
iPhi = NormalDist().inv_cdf


def comm_sv(c):
    d = S[c]["fut"]
    if d is None or len(d) < 40:
        hc = S[c]["hlc"] or []
        if len(hc) < 40: return None
        return max(float(np.std(np.diff(np.log([k["close"] for k in hc[-31:]])), ddof=1)), 2e-5)
    return max(float(np.std(np.diff(np.log(d.c.to_numpy(float)[-31:])), ddof=1)), 2e-5)   # same σ as the bot: 30 one-minute returns


def summary_comm(c, now):
    """Commodity tab: live price = Kalshi-implied (strike + Kalshi's UP price + volatility); 'futures check' = Yahoo futures
    shifted to Pyth's level, ≈10 min old, turned into a chance of UP that allows for the delay."""
    s = S[c]; m = s["mk"]; out = dict(coin=c, group="commodity", closed=s["closed"] and not m, unit=UNIT[c])
    if hl_ok(s, now):                               # the perp trades 24/7: show it even with no Kalshi window
        hp = s["hl_px"] + (s["hb"] or 0.0); out.update(px=hp, live=True, px_src="hyperliquid")
        if not m:
            s["px"], s["px_t"] = hp, s["hl_t"]
            if not s["ticks"] or now - s["ticks"][-1][0] >= 1: s["ticks"].append((now, hp))
    if not m: return out
    tl = (m["t1"] - now) / 60; K = m["strike"]; out.update(tk=m["tk"], strike=K, t1=m["t1"], t0=m["t0"], tl=tl)
    kb = s["kbook"]; sv = comm_sv(c); h = math.sqrt(max(tl - 0.5, 0.25))
    if kb and kb.get("tk") == m["tk"] and now - kb["t"] < 30:
        out["kbook"] = kb
        if kb.get("yb") is not None and kb.get("ya") is not None: out["kmid"] = (kb["yb"] + kb["ya"]) / 2
    if "kmid" in out and sv:
        zi = iPhi(min(max(out["kmid"], 0.02), 0.98)); px = K * math.exp(zi * sv * h)
        out.update(px=px, live=True, z=zi, dist=px - K, dist_pct=(px / K - 1) * 100, sigma_usd=px * sv * h, px_src="kalshi", px_k=px)
        if not (hl_ok(s, now)):
            if not s["ticks"] or now - s["ticks"][-1][0] >= 1: s["ticks"].append((now, px))
            s["px"], s["px_t"] = px, kb["t"]
    if hl_ok(s, now) and sv:                       # live perp price at Pyth's level (preferred)
        hp = s["hl_px"] + (s["hb"] or 0.0); zh = math.log(hp / K) / (sv * h)
        out.update(px=hp, live=True, z=zh, dist=hp - K, dist_pct=(hp / K - 1) * 100, sigma_usd=hp * sv * h, px_src="hyperliquid",
                   px_est=hp, est_age=now - s["hl_t"], z_fut=zh, p_fair=Phi(zh), basis=s["hb"], fut_px=s["hl_px"], est_src="hyperliquid")
        if not s["ticks"] or now - s["ticks"][-1][0] >= 1: s["ticks"].append((now, hp))
        s["px"], s["px_t"] = hp, s["hl_t"]
    elif s["fut_px"] and s["basis"] is not None and sv:
        est = s["fut_px"] - s["basis"]; age = now - s["fut_t"]
        zf = math.log(est / K) / (sv * math.sqrt(max(tl - 0.5, 0) + max(age, 0) / 60 + 0.25))
        out.update(px_est=est, est_age=age, z_fut=zf, p_fair=Phi(zf), basis=s["basis"], fut_px=s["fut_px"])
    if c == "GOLD" and s["paxg"]:
        pg = [(t, p) for t, p in s["paxg"] if t >= m["t0"]]; last = s["paxg"][-1]
        if pg and now - last[0] < 30: out["paxg"] = dict(px=last[1], since_open=(last[1] / pg[0][1] - 1) * 100, t=last[0])
    bc = BOT["last"].get(c)
    if bc and bc["t"] >= m["t0"] - 5: out["bot"] = bc
    st = s.setdefault("evs", {})
    if st.get("tk") != m["tk"]: st.clear(); st["tk"] = m["tk"]
    if "kmid" in out:
        sd = 1 if out["kmid"] >= 0.6 else -1 if out["kmid"] <= 0.4 else 0
        if sd and st.get("sd") and sd != st["sd"]: ev(c, m["tk"], now, f"Kalshi swung to {'UP' if sd > 0 else 'DOWN'} ({out['kmid'] * 100:.0f}¢ UP)")
        if sd: st["sd"] = sd
    return out


def spot_sv(c):
    d = S[c]["candles"]
    if d is None or len(d) < 40: return None
    return max(float(np.std(np.diff(np.log(d.c.to_numpy(float)[-31:])), ddof=1)), 1e-5)    # the bot's σ: 30 one-minute returns


def flow(tr, now, sec):
    b = s_ = bq = sq = 0.0; n = 0
    for t, p, q, sd in tr:
        if now - t > sec: continue
        n += 1
        if sd > 0: b += p * q; bq += q
        else: s_ += p * q; sq += q
    return dict(buy_usd=b, sell_usd=s_, buy=bq, sell=sq, share=b / (b + s_) if b + s_ else None, n=n)


def summary(c, now=None):
    """What a tab shows: price vs target ($, %, σ), Kalshi's price, the bot's call, lock status."""
    now = now or time.time()
    if GROUP[c] == "commodity": return summary_comm(c, now)
    s = S[c]; m = s["mk"]; px = s["px"]; out = dict(coin=c, group="crypto", px=px, live=now - s["px_t"] < 15, closed=s["closed"] and not m)
    if m:
        tl = (m["t1"] - now) / 60; out.update(tk=m["tk"], strike=m["strike"], t1=m["t1"], t0=m["t0"], tl=tl)
        if px:
            out["dist"] = px - m["strike"]; out["dist_pct"] = (px / m["strike"] - 1) * 100
            sv = spot_sv(c)
            if sv:
                h = math.sqrt(max(tl - 0.5, 0.25)); out["z"] = math.log(px / m["strike"]) / (sv * h); out["p_fair"] = Phi(out["z"])
                out["sigma_usd"] = px * sv * h
    kb = s["kbook"]
    if kb and m and kb.get("tk") == m["tk"] and now - kb["t"] < 30:
        out["kbook"] = kb
        if kb.get("yb") is not None and kb.get("ya") is not None: out["kmid"] = (kb["yb"] + kb["ya"]) / 2
    if "z" in out and "kmid" in out:
        up = out["z"] > 0; ask = kb["ya"] if up else 1 - kb["yb"]
        ok_t = LOCK_TL[0] <= out["tl"] <= LOCK_TL[1]; ok_z = abs(out["z"]) >= LOCK_Z; ok_p = LOCK_LO <= ask <= LOCK_HI
        out["lock"] = dict(side="UP" if up else "DOWN", ask=ask, z=abs(out["z"]), met=ok_t and ok_z and ok_p, checks=dict(z=ok_z, time=ok_t, price=ok_p))
    bc = BOT["last"].get(c)
    if bc and m and bc["t"] >= m["t0"] - 5: out["bot"] = bc
    if m: out["eng_call"] = next(({"side": y["side"], "ask": y["ask"]} for y in ENG_CALLS if y["c"] == c and y["t1"] == int(m["t1"])), None)
    lag(c, out, now)
    if m:                                                                   # round log: what changed this round
        st = s.setdefault("evs", {})
        if st.get("tk") != m["tk"]: st.clear(); st["tk"] = m["tk"]
        if "z" in out:
            sd = 1 if out["z"] >= 0.25 else -1 if out["z"] <= -0.25 else 0
            if sd and st.get("sd") and sd != st["sd"]: ev(c, m["tk"], now, f"price crossed to the {'UP' if sd > 0 else 'DOWN'} side ({out['z']:+.2f}σ)")
            if sd: st["sd"] = sd
        lk = out.get("lock") or {}
        if lk.get("met") and not st.get("lock"): ev(c, m["tk"], now, f"🔐 lock rule met: {lk['side']} at {lk['ask'] * 100:.0f}¢ ({lk['z']:.1f}σ)"); st["lock"] = 1
        lg = out.get("lag") or {}
        if lg.get("on") and not st.get("lag"): ev(c, m["tk"], now, f"⏱ lag: {lg['side']} {lg['disc'] * 100:.0f}¢ under the bot's model ({lg['model']:.0%} vs ask {lg['ask'] * 100:.0f}¢)")
        st["lag"] = bool(lg.get("on"))
    return out


def lag(c, out, now):
    """⏱ LAG: Kalshi still prices the bot's side ≥10¢ under the bot's own model % (research_lag.py: model − ask ≥ 10¢ made
    +7% to +9% per $ in both halves on 6 days of live sheets; the same gap from the coin's price alone LOST money at every
    size, so that one is shown only as information). The model % comes from your ntfy pushes; Kalshi's ask is live."""
    s = S[c]; kb = out.get("kbook")
    if not kb or kb.get("ya") is None or kb.get("yb") is None or not (1.0 <= out.get("tl", 0) <= 14.5): s["lag0"] = None; return
    r = {}
    if "p_fair" in out:                                                                       # price-only gap (info)
        du, dd = out["p_fair"] - kb["ya"], kb["yb"] - out["p_fair"]
        r["price"] = dict(side="UP" if du >= dd else "DOWN", disc=max(du, dd))
    bm = model_of(c, out, now)
    if bm:
        ask = kb["ya"] if bm["side"] == "UP" else 1 - kb["yb"]; disc = bm["p"] - ask; sg = 1 if bm["side"] == "UP" else -1
        r.update(side=bm["side"], disc=disc, ask=ask, model=bm["p"], age=now - bm["t"], tested=bm["side"] in LAG_SIDES,
                 on=disc >= LAG_MIN and 0.40 <= ask <= 0.70 and bm["side"] in LAG_SIDES)
        old = [p for t, p in s["ticks"] if now - 35 <= t <= now - 25]
        if old and s["px"] and out.get("sigma_usd"):
            sv = out["sigma_usd"] / s["px"] / math.sqrt(max(out["tl"] - 0.5, 0.25))
            r["spot30"] = math.log(s["px"] / old[0]) / (sv * math.sqrt(0.5)) * sg
        kh = [x for x in s["kh"] if x[1] == out.get("tk") and now - 35 <= x[0] <= now - 25]
        if kh and "kmid" in out: r["k30"] = (out["kmid"] - kh[0][2]) * sg
        if r["on"]:
            if not s["lag0"] or s["lag0"][0] != bm["side"] or s["lag0"][2] != out.get("tk"): s["lag0"] = (bm["side"], now, out.get("tk"))
            r["since"] = now - s["lag0"][1]
        else: s["lag0"] = None
    else: s["lag0"] = None
    if r: out["lag"] = r


def vbars(c, now):
    """The last 15 clock minutes of taker buy/sell $ (oldest → newest, the last one still forming)."""
    m = int(now // 60 * 60); V = S[c]["vol"]
    return [dict(b=(V.get(m - 60 * k) or [0, 0])[0], s=(V.get(m - 60 * k) or [0, 0])[1], t=m - 60 * k) for k in range(14, -1, -1)]


def m_ok(out, t): return out.get("t0") is not None and t >= out["t0"] - 5


LVL_CAL = {"touch": dict(a=-0.09, b=0.90), "brk": dict(a=-0.69, b=0.57)}   # research_levels.py (133k level-minutes, both crypto models)


def lvl_cal(p, kind):
    """Raw random-walk chance -> corrected chance (research fit, then the Dell's own record once it has enough: learn.py)."""
    k = (LEARN.cal.get(kind) if LEARN else None) or LVL_CAL[kind]; p = min(max(p, 1e-4), 1 - 1e-4)
    return 1 / (1 + math.exp(-(k["a"] + k["b"] * math.log(p / (1 - p)))))


def level_read(c, out, now):
    """📐 Nearest support below / resistance above (1m + 5m swings and boxes; 5m + 15m for commodities), the chance price
    touches / BREAKS each before the close, and where they sit against the target (backtested: research_levels.py)."""
    lv = out.get("levels") or {}; px = out.get("px") or out.get("px_est"); K = out.get("strike"); tl = out.get("tl")
    if not lv or not px or not tl or tl <= 0: return None
    sup, res = [], []
    for k in ("swl", "swh", "swl2", "swh2"):
        v = lv.get(k)
        if v: (sup if v < px else res).append(v)
    for b in lv.get("boxes") or []:
        if b["hi"] < px: sup.append(b["hi"])
        elif b["lo"] > px: res.append(b["lo"])
    cs = candles_of(c, 62); cl = np.array([x["close"] for x in cs], float) if cs else np.array([])
    if len(cl) < 31: return None
    sg = float(np.std(np.diff(np.log(cl[-61:])), ddof=1)) or 1e-6; sT = sg * math.sqrt(max(tl, 0.5))
    def fc(L):
        if L is None: return None
        raw = min(1.0, 2 * (1 - NormalDist().cdf(abs(math.log(L / px)) / sT)))
        return dict(px=L, d=abs(math.log(L / px)) / sT, raw=raw, touch=lvl_cal(raw, "touch"), brk=lvl_cal(raw, "brk"))
    S_, R_ = (max(sup) if sup else None), (min(res) if res else None)
    o = dict(S=fc(S_), R=fc(R_), sT=sT, sg=sg, px=px, K=K, tl=tl)
    if K:
        o["above"] = px > K
        o["s_way"] = bool(o["above"] and S_ is not None and S_ > K)          # support between the target and price (DOWN must break it)
        o["r_way"] = bool((not o["above"]) and R_ is not None and R_ < K)    # resistance between price and the target (UP must break it)
    return o


def model_of(c, out, now):
    """Model % for this window: the Dell's own reading (every minute, all crypto coins) first, else the phone bot's push."""
    if out.get("t1"):
        o = DM.get(c, out["t1"], now)
        if o: return dict(side=o["side"], p=o["p"], t=o["t"], src="dell")
    bm = BOT["model"].get(c)
    if bm and m_ok(out, bm["t"]) and now - bm["t"] <= LAG_AGE: return dict(bm, src="bot")
    return None


def kalshi_flow(s, now, m, out, whale, gap=5.0, span=1e9):
    """Kalshi takers: who's buying UP vs DOWN ($), per-minute bars, and whale orders (same-side trades within 5 s merged)."""
    kt = sorted(s["ktr"], key=lambda x: x[0])
    def sh(sec):
        k = [x for x in kt if now - x[0] <= sec]; yu = sum(x[2] for x in k if x[1] == "yes"); nu = sum(x[2] for x in k if x[1] == "no")
        return dict(yes_usd=yu, no_usd=nu, share_up=yu / (yu + nu) if yu + nu else None, n=len(k))
    out["kflow"], out["kflow1"], out["kflow_win"] = sh(180), sh(60), sh(now - m["t0"] if m else 900)
    bars = [[0.0, 0.0] for _ in range(15)]
    for t, sd, usd, _, _ in kt:
        k = int((now - t) // 60)
        if 0 <= k < 15: bars[14 - k][0 if sd == "yes" else 1] += usd
    out["kbars"] = [dict(b=b, s=s_) for b, s_ in bars]
    wh, cur = [], None
    for t, sd, usd, _, yp in kt:
        if cur and cur["sd"] == sd and t - cur["t_last"] <= gap and t - cur["t"] <= span: cur["usd"] += usd; cur["t_last"] = t; cur["n"] += 1; continue
        if cur and cur["usd"] >= whale: wh.append(cur)
        cur = dict(t=t, t_last=t, sd=sd, usd=usd, n=1, px=yp if sd == "yes" else 1 - yp)
    if cur and cur["usd"] >= whale: wh.append(cur)
    out["kwhales"] = [dict(t=w["t"], side="UP" if w["sd"] == "yes" else "DOWN", usd=w["usd"], n=w["n"], px=w["px"]) for w in wh if now - w["t"] < 900][-12:][::-1]


def state_comm(c, s, out, now, m):
    kalshi_flow(s, now, m, out, CWHALE); out["whale_min"], out["whale_alert"] = CWHALE, CWHALE_ALERT
    sv = comm_sv(c); pj = PROJ["kwhale"]
    if m and "kmid" in out and sv and out.get("px"):
        km = min(max(out["kmid"], .01), .99); bl = pj.get("blend") or [0, 1, 0]; sA = float(pj.get("sA", 1.0)); q80 = float(pj.get("q80", 1.2816 * sA))
        sh = sv * math.sqrt(max(out["tl"], 0.5)); px = out["px"]
        out["proj"] = dict(mid=px, lo80=px * math.exp(-q80 * sh), hi80=px * math.exp(q80 * sh), mu=0.0,
                           p_up=1 / (1 + math.exp(-(bl[0] + bl[1] * math.log(km / (1 - km))))))
    tr = list(s["trades"]); out["flow1"], out["flow5"] = flow(tr, now, 60), flow(tr, now, 300)
    if m: out["flow_win"] = flow([t for t in tr if t[0] >= m["t0"]], now, 900)
    out["bars"] = vbars(c, now); big = HL_BIG[c]; out["big_min"] = big
    out["big"] = [dict(t=t, px=p, q=q, usd=p * q, side="BUY" if sd > 0 else "SELL") for t, p, q, sd in tr[-4000:] if p * q >= big and now - t < 900][-12:][::-1]
    if s["book"] and hl_ok(s, now): out["book"] = s["book"]
    out["hl_live"] = bool(hl_ok(s, now)); out["src"] = "hyperliquid" if out["hl_live"] else "kalshi"
    try: out["live"] = live_read(c) if (s["hlc"] or s["lc"]) else None
    except Exception: out["live"] = None
    d = s["candles"]; b = s["basis"] or 0.0
    hc = s["hlc"] or []
    if len(hc) > 61:                                                       # moves from the live perp candles (Yahoo is ~10 min late)
        cl = np.array([k["close"] for k in hc[-90:]] + ([s["hl_px"]] if s["hl_px"] else []), float); sd_ = float(np.std(np.diff(np.log(cl[-31:])), ddof=1)) or 1e-6
        out["ret"] = {k: float(np.log(cl[-1] / cl[-1 - n]) / (sd_ * math.sqrt(n))) for k, n in (("r1", 1), ("r5", 5), ("r15", 15), ("r60", 60)) if len(cl) > n}
    elif d is not None and len(d) > 61:
        cl = d.c.to_numpy(float); lr = np.diff(np.log(cl[-91:])); sd_ = float(np.std(lr[-30:], ddof=1)) or 1e-6
        out["ret"] = {k: float(np.log(cl[-1] / cl[-1 - n]) / (sd_ * math.sqrt(n))) for k, n in (("r1", 1), ("r5", 5), ("r15", 15), ("r60", 60))}
    ch = s["chart"] or {}; out["chart"] = {k: v for k, v in ch.items() if k in ("4h", "1h")}
    bx = s["boxes"] or {}; ref = out.get("px") or out.get("px_est")
    if bx and ref:
        out["levels"] = dict(swl=bx["swl"] - b if bx.get("swl") else None, swh=bx["swh"] - b if bx.get("swh") else None, sweep=bx.get("sweep"),
                             swl2=bx["swl2"] - b if bx.get("swl2") else None, swh2=bx["swh2"] - b if bx.get("swh2") else None,
                             boxes=[dict(kind=x[0], dir=x[1], lo=x[2] - b, hi=x[3] - b, tf=x[4]) for x in (bx.get("boxes") or []) if abs((x[2] + x[3]) / 2 - b - ref) / ref < 0.01][-10:])
    out["settled"] = [dict(t1=r["t1"], up=r["up"], close=r["close"], strike=r["strike"]) for r in s["settled"][-16:]]
    bc = out.get("bot")
    if bc and bc.get("side") and "kmid" in out:
        sd = bc["side"]; other = "DOWN" if sd == "UP" else "UP"; warn = []
        k_side = out["kmid"] if sd == "UP" else 1 - out["kmid"]
        if k_side < 0.5: warn.append(f"Kalshi now prices {sd} at {k_side * 100:.0f}¢")
        if out.get("p_fair") is not None and (out["p_fair"] if sd == "UP" else 1 - out["p_fair"]) < 0.4: warn.append(f"futures check leans {other}")
        kf = out["kflow1"]
        if kf["share_up"] is not None and kf["n"] >= 3 and (kf["share_up"] if sd == "UP" else 1 - kf["share_up"]) < 0.3: warn.append(f"last minute Kalshi buyers mostly took {other}")
        pg = out.get("paxg")
        if pg and abs(pg["since_open"]) > 0.03 and (pg["since_open"] > 0) != (sd == "UP"): warn.append(f"PAXG (live gold) is {pg['since_open']:+.2f}% this window")
        out["consistency"] = dict(side=sd, k_side=k_side, warn=warn)
    terminal(c, out, now); stage_step(c, out, now)
    return out


def state(c):
    s = S[c]; now = time.time(); out = summary(c, now); out["err"] = s["err"]; m = s["mk"]; px = s["px"]; d = s["candles"]
    comm = GROUP[c] == "commodity"
    if comm: return state_comm(c, s, out, now, m)
    if m and out.get("tl", 9) <= 1.2:
        avg = [p for t, p in s["ticks"] if t >= m["t1"] - 60]
        if avg: out["avg60"] = float(np.mean(avg))
    # 🎯 close projection (same features and fitted numbers as the bot)
    try:
        pj = PROJ["kcrypto" if c in FIVE else "kcrypto9"] or PROJ["kcrypto"]
        f = T.proj_feats(d, now, m["t1"] - 900) if d is not None and m and px else None
        if f:
            out["ret"] = {k: f.get(k) for k in ("r1", "r5", "r15", "r60")}
            ch = s["chart"] or {}; bx = s["boxes"] or {}
            f["tr4"] = {"bullish": 1.0, "bearish": -1.0}.get((ch.get("4h") or {}).get("trend"), 0.0)
            f["tr1"] = {"bullish": 1.0, "bearish": -1.0}.get((ch.get("1h") or {}).get("trend"), 0.0)
            hc = max((m["t1"] - now) / f["g"], 0.5); sh = f["sv"] * math.sqrt(hc); w = 2 * sh * px; bb = bx.get("boxes") or []
            f["boxb"] = float(sum(1 for b in bb if b[1] > 0 and px - w <= b[3] <= px) - sum(1 for b in bb if b[1] < 0 and px <= b[2] <= px + w))
            f["sweep"] = float(bx.get("sweep") or 0); sn = bx.get("snap") or {}
            ls, lr_ = T.tline(sn.get("lows"), now), T.tline(sn.get("highs"), now)
            f["lsup"] = float(np.sign(ls[1])) if ls else 0.0; f["lres"] = float(np.sign(lr_[1])) if lr_ else 0.0
            mu, s_ = 0.0, float(pj.get("sA", 1.0))
            if pj.get("use_drift") and pj.get("beta"):
                zz = [(f.get(k, 0.0) - a) / (b or 1) for k, a, b in zip(pj["feats"], pj["mean"], pj["std"])]
                mu = float(pj.get("b0", 0) + np.dot(zz, pj["beta"])); s_ = float(pj.get("sB", s_))
            q80 = float(pj.get("q80", 1.2816 * s_))
            p = dict(mid=px * math.exp(mu * sh), lo80=px * math.exp((mu - q80) * sh), hi80=px * math.exp((mu + q80) * sh), mu=mu,
                     p_up=Phi((math.log(px / m["strike"]) / sh + mu) / s_))
            if pj.get("blend") and "kmid" in out:
                km = min(max(out["kmid"], .01), .99); bl = pj["blend"]
                p["p_up"] = 1 / (1 + math.exp(-(bl[0] + bl[1] * math.log(km / (1 - km)) + bl[2] * mu / s_)))
            out["proj"] = p
    except Exception as e: out["err"] = f"projection: {e}"
    tr = list(s["trades"]); out["flow1"], out["flow5"] = flow(tr, now, 60), flow(tr, now, 300)
    if m: out["flow_win"] = flow([t for t in tr if t[0] >= m["t0"]], now, 900)
    out["bars"] = vbars(c, now)
    big = COINS[c]["big"]
    out["big"] = [dict(t=t, px=p, q=q, usd=p * q, side="BUY" if sd > 0 else "SELL") for t, p, q, sd in tr[-4000:] if p * q >= big and now - t < 900][-12:][::-1]
    out["big_min"] = big
    kr = list(s["kr"]); out["kraken"] = dict(px=kr[-1][1] if kr and now - kr[-1][0] < 900 else None, **flow(kr, now, 300))
    kt = [x for x in s["ktr"] if now - x[0] <= 180]; yu = sum(x[2] for x in kt if x[1] == "yes"); nu = sum(x[2] for x in kt if x[1] == "no")
    out["kflow"] = dict(yes_usd=yu, no_usd=nu, share_up=yu / (yu + nu) if yu + nu else None, n=len(kt))
    kalshi_flow(s, now, m, out, 1000.0, gap=1.0, span=5.0)                 # crypto: one order = fills ≤1 s apart, ≤5 s span (as tested)
    if s["book"] and now - s["book"]["t"] < 10: out["book"] = s["book"]
    ch = s["chart"] or {}; out["chart"] = {k: v for k, v in ch.items() if k in ("4h", "1h")}
    try: out["live"] = live_read(c)
    except Exception: out["live"] = None
    bx = s["boxes"] or {}
    if bx: out["levels"] = dict(swl=bx.get("swl"), swh=bx.get("swh"), sweep=bx.get("sweep"), swl2=bx.get("swl2"), swh2=bx.get("swh2"),
                                 boxes=[dict(kind=b[0], dir=b[1], lo=b[2], hi=b[3], tf=b[4]) for b in (bx.get("boxes") or []) if px and abs((b[2] + b[3]) / 2 / px - 1) < 0.01][-10:])
    # does the live data still back the bot's call?
    bc = out.get("bot")
    if bc and bc.get("side") and "p_fair" in out:
        sd = bc["side"]; p_side = out["p_fair"] if sd == "UP" else 1 - out["p_fair"]
        k_side = (out["kmid"] if sd == "UP" else 1 - out["kmid"]) if "kmid" in out else None
        fl = out["flow1"]["share"]; fl_side = (fl if sd == "UP" else 1 - fl) if fl is not None else None
        other = "DOWN" if sd == "UP" else "UP"; warn = []
        if p_side < 0.5: warn.append(f"price is now on the {other} side of the target")
        if k_side is not None and k_side < 0.5: warn.append(f"Kalshi now prices {sd} at {k_side * 100:.0f}¢")
        if fl_side is not None and fl_side < 0.35 and out["flow1"]["n"] > 20: warn.append(f"last minute {100 - fl_side * 100:.0f}% of Coinbase volume went against {sd}")
        if out.get("proj") and (out["proj"]["p_up"] if sd == "UP" else 1 - out["proj"]["p_up"]) < 0.5: warn.append(f"🎯 projection now leans {other}")
        out["consistency"] = dict(side=sd, p_side=p_side, k_side=k_side, flow_side=fl_side, warn=warn)
    terminal(c, out, now); stage_step(c, out, now)
    return out


def eng_grade(c):
    """Grade engine calls from Kalshi's final yes/no only. Re-checks every call still in Kalshi's list (last ~6 h), so a
    grade written by the old code before Kalshi had decided gets corrected, and stores the proof (settle price vs target)."""
    st = {int(r["t1"]): r for r in S[c].get("settled") or []}; ch = False
    bytk = {r["tk"]: r for r in S[c].get("settled") or [] if r.get("tk")}
    for x in ENG_CALLS:
        r = (bytk.get(x.get("tk")) or st.get(int(x["t1"]))) if x["c"] == c else None   # the exact Kalshi market the call was made on
        if not r: continue
        res = "WIN" if r["up"] == (x["side"] == "UP") else "LOSS"
        if x.get("result") != res:
            if x.get("result"): x["regraded"] = f"was {x['result']}"
            x["result"] = res; ch = True
        if x.get("settle") is None and r.get("close") is not None:
            x["settle"], x["target"], x["went"] = r["close"], r.get("strike"), "UP" if r["up"] else "DOWN"; ch = True
    if ch: eng_save()


def book_feats(c, out, now):
    """P(UP) from the BOOK model (research_obook.py weights): Kalshi price + time + spot (z, momentum, trend) + depth."""
    W = (ENG_INFO.get(GROUP[c]) or {}).get("book")
    D = S[c]["depth"]; r = out.get("ret") or {}; ch = out.get("chart") or {}; kb = out.get("kbook") or {}
    if not W or not D or now - D[-1]["t"] > 90 or out.get("z") is None or kb.get("yb") is None or kb.get("ya") is None: return None
    def ago(sec):
        old = [d for d in D if d["t"] <= D[-1]["t"] - sec + 10]
        return old[-1] if old and D[-1]["t"] - old[-1]["t"] <= sec + 40 else None
    d = D[-1]; d5, d2 = ago(300), ago(120)
    mid = min(max((kb["yb"] + kb["ya"]) / 2, .02), .98); lgm = math.log(mid / (1 - mid)); tl = out.get("tl") or 0; late = (10 - tl) / 8
    trn = lambda tf: {"bullish": 1, "bearish": -1}.get((ch.get(tf) or {}).get("trend"), 0)
    cl = lambda v, a: max(-a, min(a, v))
    f = [lgm, lgm * late, cl(out["z"], 6), cl(r.get("r15") or 0, 6), cl(r.get("r60") or 0, 6), trn("1h"), trn("4h"),
         d["i02"], d["i1"], d["i2"], (d["i1"] - d5["i1"]) if d5 else 0.0,
         cl(d["a1"] / d2["a1"] - 1, 1) if d2 and d2["a1"] else 0.0, cl(d["b1"] / d2["b1"] - 1, 1) if d2 and d2["b1"] else 0.0,
         d["i1"] * late, d["i02"] * late]
    zz = W["icept"] + sum(w * v for w, v in zip(W["coef"], f))
    return 1 / (1 + math.exp(-max(-30, min(30, zz))))


# user: calls only where the tested LAG rule fits; the rest are sunset (data only) until viable. The Dell now computes the
# model % itself for all 9 coins (dellmodel.py), so the test per coin decides (research_lagcoin.py, 9-coin model, 12-09 → 12-16,
# DOWN · 4-8 min · 40-70¢ · gap ≥ 5¢; kept if positive overall and neither half below −5%/$):
#   BNB +22% (n 45) · BTC +20% · DOGE +18% · ETH +14% · SOL +15% · XRP +20% · ZEC +13% (n 53)  -> calls on
#   HYPE +2% (older −6%) · NEAR −7% (both halves negative)                                     -> data only
#   commodities: the rule tested 56% right, +3%/$ (older half −1%)                              -> data only
CALL_MKTS = ("BTC", "ETH", "SOL", "XRP", "DOGE", "BNB", "ZEC")    # engine.json "call_mkts" overrides this (synced from GitHub)


def apply_settings(j):
    """Install engine.json settings (local at start, then GitHub every 30 min): rules, call markets, level correction."""
    global CALL_MKTS
    for g in ("crypto", "commodity"):
        if (j.get(g) or {}).get("params"): EP[g] = EN.load(g, j); EP[g]["off_gates"] = tuple(LEARN.off)
    ENG_INFO.clear(); ENG_INFO.update(j)
    cm = (j.get("crypto") or {}).get("call_mkts")
    if cm is not None: CALL_MKTS = tuple(cm)                        # [] = LAG buys data only on every market
    STG.settings(j)
    lc = (j.get("crypto") or {}).get("lvl_cal")
    if lc: LVL_CAL.update(lc)


def learn_loop():
    """Every minute: grade skipped calls and level forecasts; every 5 min re-decide gates/pauses; settings from GitHub."""
    last_r = 0
    while True:
        try:
            now = time.time(); LEARN.sync(apply_settings, VERSION)
            for c in list(COINS) + list(COMMS):
                try:
                    LEARN.grade(c, [dict(r, tk=r.get("tk")) for r in S[c].get("settled") or []])
                    LEARN.lv_grade(c, candles_of(c, 40), now)
                    STG.grade(c, S[c].get("settled") or [])
                except Exception as e: print(f"  learn {c}: {e}", flush=True)
            if now - last_r > 300:
                last_r = now
                for t in LEARN.review(ENG_CALLS, now): print("  🧠 " + t, flush=True)
                LEARN.lv_refit(dict(LVL_CAL)); EP["crypto"]["off_gates"] = tuple(LEARN.off)
            LEARN.save(); STG.save()
        except Exception as e: print(f"  learn loop: {e}", flush=True)
        time.sleep(60)
LAG_OFF_WHY = ("⏱ LAG buys are DATA ONLY on every market (user, 2026-12-18): live since 12-14 they went 54-55% right at ~53¢, about "
               "break-even, well under the 68% they tested at. The steady one-per-window call above is the Dell's call now.")
SUNSET_WHY = ("Calls off on this market: in the per-coin test the Dell's LAG rule didn't hold up here (HYPE +2%/$ with a losing older half, "
              "NEAR −7%/$, commodities +3%/$ with a losing older half). Live data only until a rule passes testing.")


def run_engine(c, out, now, comm, age):
    """One engine step per market every 2 s (not per page request), with the window's state kept between steps."""
    m = S[c]["mk"]; key = (c, int(m["t1"])); last = ENG_OUT.get(key)
    if last and now - last[0] < 2: return last[1]
    kb = out.get("kbook") or {}; r = out.get("ret") or {}; ch = out.get("chart") or {}
    trn = lambda tf: {"bullish": 1, "bearish": -1}.get((ch.get(tf) or {}).get("trend"), 0)
    flow = None
    if comm:
        kf = out.get("kflow") or {}
        if kf.get("share_up") is not None and kf.get("n", 0) >= 2: flow = kf["share_up"]
    else:
        f1 = out.get("flow1") or {}
        if f1.get("share") is not None and f1.get("n", 0) >= 5: flow = f1["share"]
    x = dict(tl=out.get("tl") or 0, z=out.get("z_fut") if comm else out.get("z"), kmid=out.get("kmid"), yb=kb.get("yb"), ya=kb.get("ya"),
             r1=r.get("r1"), r5=r.get("r5"), r15=r.get("r15"), r60=r.get("r60"), tr1=trn("1h"), tr4=trn("4h"), flow=flow, age=age,
             infvg5=((out.get("live") or {}).get("5m") or {}).get("infvg") if not comm else None)
    t1_ = ((out.get("tv") or {}).get("tf") or {}).get("1") or {}           # 📺 TradingView 1-min rating (gate + confirmation, backtested)
    x["tv1"], x["tv1o"] = t1_.get("all"), t1_.get("osc")
    x["lvl"] = out.get("lvl"); x["coin_pause"] = LEARN.paused.get(c) if GROUP[c] == "crypto" else None
    bm = model_of(c, out, now)                                   # model % for the tested ⏱ LAG: the Dell's own, else the bot's push
    if bm: x["model"] = dict(side=bm["side"], p=bm["p"])
    if not comm and "BOOK" in EP[GROUP[c]]["branches"]:
        try: x["book_p"] = book_feats(c, out, now); out["book_p"] = x["book_p"]
        except Exception as e: S[c]["err"] = f"book model: {str(e)[:60]}"
    st = ENG_ST.setdefault(key, {})
    if "call" not in st:                                         # dashboard restarted mid-window: the call it made stays
        old = next((y for y in ENG_CALLS if y["c"] == c and y["t1"] == key[1]), None)
        if old: st["call"] = dict(side=old["side"], branch=old["branch"], tl=old["tl"], ask=old["ask"], k=None, fair=None, tier=old.get("tier"))
    if "call" not in st and GROUP[c] == "crypto":                # the phone bot's ⭐ ⏱ LAG call (same tested rule, checked every minute)
        bc = next((y for y in CALLS.get(c, []) if y["t1"] == key[1] and y["branch"] == "model+lag" and y.get("ask")), None)
        if bc and x.get("coin_pause"):                          # coin below its normal: data only; the bot's call is graded as a would-be call
            if not st.get("pause_logged"):
                st["pause_logged"] = True; LEARN.shadow(c, key[1], m.get("tk"), bc["side"], bc["ask"], ["COIN RECORD"])
                ev(c, None, now, f"⏸ phone bot called {bc['side']} at {bc['ask'] * 100:.0f}¢; {c} is DATA ONLY (below its normal), so the Dell only grades it", t1=key[1])
            bc = None
        if bc and (st.get("tv_skip") or (EP[GROUP[c]].get("tv_gate") and bc["side"] == "DOWN" and x.get("tv1") is not None and x["tv1"] >= 0.5)):
            if not st.get("tv_skip"):                            # the Dell's own rule is stricter than the phone's: TradingView 1m STRONG BUY = no call
                st["tv_skip"] = True; ev(c, None, now, f"📺 phone bot called {bc['side']} at {bc['ask'] * 100:.0f}¢; the Dell skipped it: TradingView 1m STRONG BUY ({x['tv1']:+.2f})", t1=key[1])
            bc = None
        if bc:                                                   # becomes this window's call here too, at the bot's price, so phone and page match
            tl_ = round(max(0.0, (key[1] - bc["t"]) / 60), 2)
            st["call"] = dict(side=bc["side"], branch="LAG", tl=tl_, ask=bc["ask"], k=None, fair=None, tier="STRONG")   # the bot uses the ≥10¢ rule
            with ENG_LOCK:
                ENG_CALLS.append(dict(c=c, t1=key[1], tk=m.get("tk"), side=bc["side"], branch="LAG", tier="STRONG", ask=bc["ask"], tl=tl_,
                                      minute=int(max(1, min(15, 15 - tl_ + 1))), t=int(bc["t"]), result=None, src="bot"))
            eng_save(); ev(c, None, now, f"🧭 took the bot's ⭐ LAG call: {bc['side']} at {bc['ask'] * 100:.0f}¢", t1=key[1])
    if "call" not in st and c not in CALL_MKTS:                 # sunset market: no new calls (a call already made would still be held above)
        o = dict(side=None, why=SUNSET_WHY if CALL_MKTS else LAG_OFF_WHY, gates=[], off=True); ENG_OUT[key] = (now, o); return o
    o = EN.step(x, EP[GROUP[c]], st)
    if x.get("coin_pause") and not o.get("side"):              # below its normal: shown as DATA ONLY until its record recovers
        o = dict(o, off=True, why=f"DATA ONLY · {c} " + x["coin_pause"])
    if o.get("blocked") and o.get("branch") == "LAG" and o.get("lean") and not o.get("side"):   # a call the rule would make, blocked: graded anyway
        sd = o["lean"]; ask_ = kb.get("ya") if sd == "UP" else (1 - kb["yb"] if kb.get("yb") is not None else None)
        if ask_: LEARN.shadow(c, int(m["t1"]), m.get("tk"), sd, round(ask_, 2), [b.split(":")[0] for b in o["blocked"]])
    if o.get("new"):
        k = o["called"]; lv_ = x.get("lvl") or {}
        wb = [g for g, on in (("TV 1M", x.get("tv1") is not None and x["tv1"] >= 0.5), ("SUPPORT IN WAY", bool(lv_.get("above") and lv_.get("s_way"))),
                              ("5M BEAR GAP", x.get("infvg5") == -1)) if on]     # gates that would have blocked it (only when the record turned them off)
        with ENG_LOCK:
            ENG_CALLS.append(dict(c=c, t1=int(m["t1"]), tk=m.get("tk"), side=k["side"], branch=k["branch"], tier=k.get("tier"), ask=k["ask"], tl=round(k["tl"], 2),
                                  minute=int(max(1, min(15, 15 - k["tl"] + 1))), t=int(now), result=None, tvc=bool(k.get("tvc")), lvc=k.get("lvc") or None, wb=wb or None))
        eng_save()
    if o.get("flip"):
        for xx in ENG_CALLS:
            if xx["c"] == c and xx["t1"] == int(m["t1"]): xx["flip"] = o["flip"]
    ENG_OUT[key] = (now, o)
    for k in [k for k in ENG_ST if k[1] < now - 3600]: ENG_ST.pop(k, None); ENG_OUT.pop(k, None)
    return o


MV = {}                                                                  # coin -> (time, typical $ per minute)


def minute_vol(c, trades, now):
    """Median $ traded per minute over the last hour (complete minutes): the yardstick for a spot/perp whale (R = order ÷ this)."""
    t_, v = MV.get(c, (0, None))
    if now - t_ < 60: return v
    m = {}
    for t, p, q, sd in trades:
        if now - 3600 <= t < now // 60 * 60: m[int(t // 60)] = m.get(int(t // 60), 0.0) + p * q
    v = float(np.median(list(m.values()))) if len(m) >= 20 else None
    MV[c] = (now, v); return v


def stage_step(c, out, now):
    """3-stage calls + 2-min feed + whale alerts for this market (runs for every market every few seconds)."""
    try:
        g = GROUP[c]
        allt = list(S[c]["trades"]); tr = [x for x in allt[-6000:] if now - x[0] <= 300]
        STG.whale_scan(c, g, out, now, minute_vol(c, allt, now), fnum, tr)
        V = out.get("verdict") or {}
        out["stages"] = STG.step(c, g, out, now, list(S[c]["kh"]), dict(minute=out.get("minute"), fnum=fnum, eng=dict(side=V["side"]) if V.get("side") else None))
        A = (out["stages"] or {}).get("active")
        if A and A["src"] == "LAG BUY" and out.get("t1"):           # the LAG call's grade, kept in its call log row
            for xx in ENG_CALLS:
                if xx["c"] == c and xx["t1"] == int(out["t1"]) and not xx.get("grade"): xx["grade"] = A["grade"]; eng_save()
    except Exception as e:
        out["stages"] = None; S[c]["err"] = f"stages: {type(e).__name__}: {str(e)[:80]}"


def state_locked(c):
    lk = SLOCK.setdefault(c, threading.Lock())
    with lk: return state(c)


def sweep():
    """Every market, every few seconds, even when no page shows it: calls, stages, feed and whale alerts never wait for a viewer."""
    while True:
        t0 = time.time()
        for c in MARKETS:
            try: state_locked(c)
            except Exception as e: S[c]["err"] = f"sweep: {type(e).__name__}: {str(e)[:60]}"
        time.sleep(max(1.0, 6 - (time.time() - t0)))


def terminal(c, out, now):
    """Everything the terminal-style page needs beyond the basics: verdict, minute bar, tape, gates, round log, call log."""
    s = S[c]; m = s["mk"]; comm = GROUP[c] == "commodity"
    out["tv"] = tv_of(c, now)
    try:
        out["lvl"] = level_read(c, out, now)
        lv = out["lvl"]
        if lv and lv["tl"] >= 3: LEARN.lv_log(c, now, lv["px"], lv["sg"], (lv.get("S") or {}).get("px"), (lv.get("R") or {}).get("px"), min(6, int(lv["tl"])))
    except Exception as e: out["lvl"] = None; S[c]["err"] = f"levels: {str(e)[:60]}"
    rows = CALLS.get(c, []); out["calls"] = rows[::-1][:30]
    out["record"] = dict(w=sum(x["result"] == "WIN" for x in rows), l=sum(x["result"] == "LOSS" for x in rows))
    grp = [v for k, v in CALLS.items() if GROUP[k] == GROUP[c]]
    out["record_all"] = dict(w=sum(x["result"] == "WIN" for v in grp for x in v), l=sum(x["result"] == "LOSS" for v in grp for x in v))
    held = next((y for y in reversed(ENG_CALLS) if y["c"] == c and y["t1"] > now), None)
    if not m and held:
        out["verdict"] = dict(word=held["side"], side=held["side"], fired=[held["branch"], "HOLD"], ask=held["ask"], lean=None, branch=held["branch"],
                              called_min=held["minute"], why=f"called {held['side']} at {held['ask'] * 100:.0f}¢ via {held['branch']} · final, never switches (Kalshi data reconnecting)")
        out["story"] = [dict(k="🧭", t=out["verdict"]["why"], tone="up" if held["side"] == "UP" else "dn")]; out["gates"] = []; out["events"] = []
        out["eng_calls"] = [y for y in ENG_CALLS if y["c"] == c and y["t1"] > now - 43200][::-1][:30]
        return
    if not m and not s["closed"]:
        out["verdict"] = dict(word="NEXT", side=None, fired=[], why="next window starting: waiting for Kalshi to list it and set the strike (usually under a minute)", lean=None)
        out["story"] = [dict(k="⏳", t=out["verdict"]["why"])]; out["gates"] = []; out["events"] = []
        return
    if not m:
        out["verdict"] = dict(word="CLOSED", side=None, fired=[], why="no open 15-min window right now" + (": CME daily break (5-6 PM ET) or the weekend (Fri 5 PM to Sun 6 PM ET). It reopens when Kalshi lists the next window." if comm else ""), lean=None)
        out["story"] = [dict(k="⏸", t=out["verdict"]["why"])]; out["gates"] = []; out["events"] = []
        return
    out["minute"] = (now - m["t0"]) / 60
    tp = [(t, p) for t, p in s["ticks"] if t >= m["t0"]]
    if tp:
        step = max(1, len(tp) // 300); pts = tp[::step]
        if pts[-1] != tp[-1]: pts.append(tp[-1])
        out["tape"] = [[round(t, 1), p] for t, p in pts]
        ps = [p for _, p in tp]; out["sess_hi"], out["sess_lo"] = max(ps), min(ps)
    d = s["candles"]
    if d is not None and len(d) > 300:
        q = T.resample(d, 900); h, l, cl = q.h.to_numpy(float), q.l.to_numpy(float), q.c.to_numpy(float)
        tr = np.maximum(h[1:] - l[1:], np.maximum(abs(h[1:] - cl[:-1]), abs(l[1:] - cl[:-1])))
        if len(tr) >= 14: out["atr14"] = float(np.mean(tr[-14:]))
    # verdict: the ENGINE's call (engine.py: selection stack + gate array). The old bot is shown as a second opinion.
    kb = out.get("kbook") or {}; ya, yb = kb.get("ya"), kb.get("yb")
    age_p = now - s["px_t"] if s["px_t"] else 99; age_k = now - kb["t"] if kb.get("t") else 99
    age = age_k if comm else max(age_p, age_k)
    eng_grade(c)
    o = run_engine(c, out, now, comm, age); P = EP[GROUP[c]]
    side = o.get("side"); word = side or ("DATA ONLY" if o.get("off") else "STAY OUT"); fired = [o["branch"]] if side and o.get("branch") else []
    k = o.get("called") or {}
    if side: fired.append("HOLD")
    out["trouble"] = False                                        # user: a call never looks like it changes once made
    why = o.get("why") or ""
    if not side and not o.get("off") and EN.special(P) and "LAG" in P["branches"]:
        if not model_of(c, out, now):
            mi = DM.INFO.get(DM.OF.get(c)) or {}
            why += (" · model: " + mi["err"]) if mi.get("err") else " · waiting for this minute's model reading"
    bc, lk, lg = out.get("bot") or {}, out.get("lock") or {}, out.get("lag") or {}
    if bc.get("kind") in ("CALL", "HOLDING", "LOCK", "FLIPPED") and bc.get("side"): old = dict(side=bc["side"], txt=bc["line"])
    elif bc.get("kind"): old = dict(side=None, txt=bc["line"])
    elif not topic_on(c): old = dict(side=None, txt="not connected (type your ntfy topic to compare)")
    else: old = dict(side=None, txt="no call this round yet")
    out["oldbot"] = old
    # live lean from the data alone (not a call): price-vs-target odds, Kalshi's price and the 🎯 projection, averaged
    ps = [x for x in ((out.get("proj") or {}).get("p_up"), out.get("p_fair"), out.get("kmid")) if x is not None]
    lean = None
    if ps:
        pu = float(np.mean(ps)); agree = all((x >= 0.5) == (pu >= 0.5) for x in ps)
        lean = dict(side="UP" if pu >= 0.5 else "DOWN", p=max(pu, 1 - pu), agree=agree, n=len(ps),
                    strength="strong" if agree and max(pu, 1 - pu) >= 0.80 else "leaning" if agree and max(pu, 1 - pu) >= 0.60 else "toss-up")
    ch = out.get("chart") or {}
    up_side = side == "UP" if side else (out.get("kmid") or 0.5) >= 0.5
    ask = k.get("ask") if side else ((ya if up_side else (1 - yb if yb is not None else None)) if ya is not None else None)
    lagonly = EN.special(P)
    lo, hi = (min(EN.window(P, b)[0] for b in P["branches"]), max(EN.window(P, b)[1] for b in P["branches"])) if lagonly else P["win"]
    out["eng"] = dict(win=[lo, hi], lean=o.get("lean"), lean_branch=None if side else o.get("branch"), blocked=o.get("blocked") or [],
                      tested=(ENG_INFO.get(GROUP[c]) or {}).get("tested"), cap=max([P["lag_cap"]] + ([P.get("book_cap", .96)] if "BOOK" in P["branches"] else [])) if lagonly else P["cap"], branches=list(P["branches"]))
    out["verdict"] = dict(word=word, side=side, fired=fired, why=why[:260], ask=ask, called_min=int(max(1, min(15, 15 - k["tl"] + 1))) if side else None,
                          branch=k.get("branch"), tier=k.get("tier") if side else None, lean=lean, off=bool(o.get("off")),
                          tvc=bool(k.get("tvc")) if side else False, lvc=k.get("lvc") if side else None)
    mine = [x for x in ENG_CALLS if x["c"] == c and x["t1"] > now - 43200]
    out["eng_calls"] = mine[::-1][:30]
    gall = [x for x in ENG_CALLS if GROUP.get(x["c"]) == GROUP[c] and x["t1"] > now - 43200]
    out["eng_record"] = dict(w=sum(x.get("result") == "WIN" for x in mine), l=sum(x.get("result") == "LOSS" for x in mine),
                             aw=sum(x.get("result") == "WIN" for x in gall), al=sum(x.get("result") == "LOSS" for x in gall))
    # gate array: the engine's gates for the side it called (or leans), then extra live checks
    G = [dict(name=g[0], st=g[1], txt=g[2]) for g in (o.get("gates") or [])]
    have = {g["name"] for g in G}
    if comm:
        if out.get("p_fair") is not None:
            fs = "UP" if out["p_fair"] >= 0.5 else "DOWN"; agree = not side or fs == side
            bs = f"basis {out['basis']:+.3g}" if out.get("basis") is not None else "basis still measuring"
            nm = "PERP LIVE" if out.get("est_src") == "hyperliquid" else "FUTURES CHECK"
            src = "Hyperliquid perp" if out.get("est_src") == "hyperliquid" else "futures"
            G.append(dict(name=nm, st="ok" if agree else "warn", txt=f"{src} ≈ {out['px_est']:.5g} (Pyth level, {bs}) → UP {out['p_fair'] * 100:.0f}%" + ("" if agree else f" · against {side}")))
        pg = out.get("paxg")
        if pg: G.append(dict(name="PAXG LIVE", st="ok", txt=f"PAXG {pg['px']:,.2f} · {pg['since_open']:+.3f}% this window (24/7 gold token)"))
        fa = out.get("est_age")
        if "DATA FRESHNESS" not in have: G.append(dict(name="DATA FRESHNESS", st="ok" if age_k < 10 else "warn", txt=f"Kalshi {age_k:.1f}s"))
        if fa is not None: G.append(dict(name="FUTURES AGE", st="ok", txt=f"futures {fa / 60:.0f} min old (Yahoo delay, allowed for)"))
    if (ch.get("4h") or {}).get("trend"):
        G.append(dict(name="TREND 4H", st="ok", txt=ch["4h"]["trend"] + (" · with the call" if side and ch["4h"]["trend"] == ("bullish" if side == "UP" else "bearish") else "")))
    if lk:
        G.append(dict(name="LOCK RULE", st="ok" if lk["met"] else "idle", txt=f"{lk['side']} {lk['z']:.2f}σ (needs 2.5) · {out['tl']:.1f} min left (3-8) · ask {lk['ask'] * 100:.0f}¢ (80-97)" + (" · MET" if lk["met"] else "")))
    if lg.get("model") is not None:
        G.append(dict(name="OLD-BOT LAG", st="ok" if lg.get("on") else "idle", txt=f"{lg['side']} {lg['disc'] * 100:+.0f}¢ under the old bot's model {lg['model']:.0%}"))
    tv = out.get("tv")
    if tv:
        sd = side or (out.get("eng") or {}).get("lean")
        for k, nm in (("5", "TV 5M"), ("15", "TV 15M")):
            v = (tv["tf"].get(k) or {}).get("all")
            if v is None: continue
            agree = None if abs(v) < 0.1 or not sd else (v < 0) == (sd == "DOWN")
            G.append(dict(name=nm, st="idle" if agree is None else "ok" if agree else "warn", txt=f"TradingView {tv_label(v)} ({v:+.2f})" + ("" if agree is None else " · agrees" if agree else " · against the call") + " · info only"))
    if old["side"]:
        G.append(dict(name="OLD BOT", st="ok" if not side or old["side"] == side else "warn", txt=f"old bot says {old['side']}" + ("" if not side or old["side"] == side else f" · engine says {side}")))
    cs = out.get("consistency")
    if cs: G.append(dict(name="OLD-BOT CHECK", st="bad" if cs["warn"] else "ok", txt="; ".join(cs["warn"]) if cs["warn"] else f"live data backs {cs['side']}"))
    bk = out.get("book")
    if bk: G.append(dict(name="BOOK", st="warn" if (bk["fake_buy"] + bk["fake_sell"]) else "ok", txt=f"{'buy' if bk['imb'] >= 0 else 'sell'} side heavier {abs(bk['imb']) * 100:.0f}% near price · pulled walls {bk['fake_buy']} buy / {bk['fake_sell']} sell"))
    if out.get("sigma_usd") and "SIGMA" not in have: G.append(dict(name="SIGMA", st="ok", txt=f"{out['sigma_usd']:.4g} to the close" + (f" · ATR14 (15m) {out['atr14']:.4g}" if out.get("atr14") else "")))
    out["gates"] = G
    if cs and cs["warn"]:
        for w in cs["warn"]: ev(c, m["tk"], now, "⚠ " + w)
    out["events"] = EVENTS.get((c, int(m["t1"])), [])
    out["story"] = story(c, out, now)


def fnum(v, ref=None):
    r = abs(ref if ref is not None else v)
    return f"{v:,.2f}" if r >= 10 else f"{v:,.4f}" if r >= 1 else f"{v:,.5f}"


def usd_s(v): return f"${v / 1e6:.2f}M" if v >= 1e6 else f"${v / 1e3:.1f}K" if v >= 1e3 else f"${v:.0f}"


BRIEF_LAB = {"🧭": "LAG BUY", "🧪": "TESTED", "📍": "PRICE", "🛢": "FUTURES", "🪙": "FUTURES", "🟡": "PAXG", "🎯": "PROJECTED",
             "📊": "BACKTEST", "📈": "MOVES", "📦": "LEVELS", "💸": "PRESSURE", "🕘": "LAST 10", "🤖": "OLD BOT", "🧠": "MODEL", "📺": "TRADINGVIEW", "📐": "BREAK FORECAST", "🎓": "LEARNING", "⏳": "NEXT", "🕯": "CANDLES"}


def story(c, out, now):
    """The live briefing under the call: where price is, where it's projected, what the backtest says from here, moves by
    interval, nearest gaps/levels, pressure, the bot. Rebuilt every second from the live data."""
    L = []; comm = GROUP[c] == "commodity"; px, K, tl = out.get("px"), out.get("strike"), out.get("tl")
    end = datetime.fromtimestamp(out["t1"]).strftime("%I:%M %p").lstrip("0") if out.get("t1") else ""
    V, EG = out.get("verdict") or {}, out.get("eng") or {}
    if V.get("side"):
        L.append(dict(k="🧭", t=f"engine: {V['why']}", tone="up" if V["side"] == "UP" else "dn",
                      s=f"{V['side']}" + (f" @ {V['ask'] * 100:.0f}¢" if V.get("ask") else "") + " · final"))
    elif EG:
        lo, hi = EG["win"]
        t = V.get("why") or "no branch fired"
        if EG.get("blocked"): t += " (" + "; ".join(EG["blocked"])[:160] + ")"
        if tl is not None and tl > hi: t += f" · calls open in {tl - hi:.1f} min"
        L.append(dict(k="🧭", t="engine: " + t, tone="",
                      s=(f"opens in {tl - hi:.1f} min" if tl is not None and tl > hi else "waiting · " + (V.get("why") or "no branch fired").split(" · ")[0][:40])))
    tt = EG.get("tested")
    if tt: L.append(dict(k="🧪", t=f"tested {tt['days']} days: {tt['right'] * 100:.0f}% right" + (f" at {tt['ask'] * 100:.0f}¢ avg" if tt.get("ask") else "") + f", {tt['per'] * 100:+.0f}% per $ after fees"
                          + (f" · STRONG tier (≥10¢ gap) {tt['strong']['right'] * 100:.0f}% right, {tt['strong']['per'] * 100:+.0f}%/$" if tt.get("strong") else "")
                          + (f" · BOOK CONFIDENT {tt['book']['right'] * 100:.0f}% right at {tt['book']['ask'] * 100:.0f}¢, {tt['book']['per'] * 100:+.0f}%/$ over {tt['book']['days']} days" if tt.get("book") and "BOOK" in EG.get("branches", []) else "")
                          + (f", {tt['flip'] * 100:.1f}% flipped" if tt.get("flip") is not None else "") + f", ~{tt['perday']:.0f} calls/day (all coins)"
                          + (f" · {tt['halves']}" if tt.get("halves") else "")
                          + (f" · with the 📺 TradingView skip: ~{tt['tv']['right9'] * 100:.0f}% right, ~{tt['tv']['per9'] * 100:+.0f}%/$" if tt.get("tv") and EP[GROUP[c]].get("tv_gate") else ""), tone="",
                          s=f"{tt['right'] * 100:.0f}% · {tt['per'] * 100:+.0f}%/$ · {tt['days']}d"))
    elif EG: L.append(dict(k="🧪", t="engine settings not backtested for this market group yet", tone="", s="not backtested"))
    lv = out.get("lvl")                                          # 📐 support / resistance: chance to break before the close
    if lv and (lv.get("S") or lv.get("R")):
        f = lambda v: fnum(v, lv["px"]); parts, short = [], []
        for nm, k in (("support", "S"), ("resistance", "R")):
            x_ = lv.get(k)
            if not x_: continue
            verb = "projected to BREAK" if x_["brk"] >= 0.5 else "likely to HOLD" if x_["brk"] < 0.25 else "may break"
            parts.append(f"{nm} {f(x_['px'])} ({x_['d']:.1f}σ {'below' if k == 'S' else 'above'}): {verb} before the close · {x_['brk'] * 100:.0f}% close beyond, {x_['touch'] * 100:.0f}% touch")
            nm2 = 'sup' if k == 'S' else 'res'
            short.append(f"{nm2} breaks {x_['brk'] * 100:.0f}%" if x_['brk'] >= 0.25 else f"{nm2} holds {(1 - x_['brk']) * 100:.0f}%")
        if lv.get("K"):
            if lv.get("s_way"): parts.append("price is above the target with support in between: a DOWN call has to break it (such calls won 44-46% in testing, so the Dell skips them)")
            elif lv.get("above"): parts.append("clear path down: no support between price and the target (DOWN calls here won 58-74% in testing)")
            elif lv.get("r_way"): parts.append("price is below the target with resistance in between: UP has to break it")
            else: parts.append("price is below the target, no resistance before it")
        ow = (LEARN.lv_record() or {})
        if ow: parts.append(f"forecast check on the Dell's own {ow['n']:,} levels: said {ow['said'] * 100:.0f}% break, {ow['hap'] * 100:.0f}% happened")
        L.append(dict(k="📐", t=" · ".join(parts), tone="dn" if lv.get("above") is False or ((lv.get("S") or {}).get("brk") or 0) >= 0.5 else "up" if lv.get("s_way") else "", s=" · ".join(short)))
    tv = out.get("tv")                                           # 📺 TradingView's own technical ratings, every timeframe
    if tv:
        nm = {"1": "1m", "5": "5m", "15": "15m", "60": "1h", "240": "4h"}
        parts = [f"{nm[k]} {v['lab']}" + (f" ({v['all']:+.2f})" if v.get("all") is not None else "") for k, v in tv["tf"].items()]
        rs = (tv["tf"].get("5") or {}).get("rsi")
        L.append(dict(k="📺", t=f"TradingView {tv['sym']}: " + " · ".join(parts) + (f" · RSI 5m {rs:.0f}" if rs else "") + f" (updated {tv['age']}s ago; shown, not yet used for calls)",
                      tone="dn" if ((tv["tf"].get("5") or {}).get("all") or 0) <= -0.1 else "up" if ((tv["tf"].get("5") or {}).get("all") or 0) >= 0.1 else "",
                      s=f"5m {tv['tf'].get('5', {}).get('lab', '—')} · 15m {tv['tf'].get('15', {}).get('lab', '—')}"))
    if not comm:                                                 # 🎓 what the Dell learned from its own results
        lt = []; tot = getattr(LEARN, "total", None)
        if tot: lt.append(f"Dell calls 14d {tot['w']}-{tot['n'] - tot['w']} ({tot['roi'] * 100:+.0f}%/$)")
        for nm, v in (getattr(LEARN, "tags", None) or {}).items(): lt.append(f"{nm} {v['w']}-{v['n'] - v['w']} ({v['roi'] * 100:+.0f}%/$)")
        for g, v in (getattr(LEARN, "gate_rec", None) or {}).items(): lt.append(f"gate {g}{' (OFF)' if g in LEARN.off else ''}: the calls it blocked went {v['w']}-{v['n'] - v['w']} ({v['roi'] * 100:+.0f}%/$)")
        cr = (getattr(LEARN, "coin_rec", None) or {}).get(c)
        if cr: lt.append(f"{c} last {cr['n']}: {cr['w']}-{cr['n'] - cr['w']} ({cr['roi'] * 100:+.0f}%/$)" + (" · PAUSED" if c in LEARN.paused else ""))
        if LEARN.cal.get("brk"): lt.append(f"break forecast re-fitted on {LEARN.cal['brk'].get('n', 0):,} own checks")
        if LEARN.notes: lt.append("latest change: " + LEARN.notes[-1]["txt"])
        if not lt: lt.append("no graded Dell calls yet: it starts learning as its calls and skipped calls settle")
        L.append(dict(k="🎓", t=" · ".join(lt), tone="", s=(f"{tot['w']}-{tot['n'] - tot['w']} · {tot['roi'] * 100:+.0f}%/$" if tot else "collecting") + (" · PAUSED" if c in LEARN.paused else "")))
    if not comm:                                                 # 🧠 the model % the LAG rule uses: the Dell's own, the bot's push beside it
        o = DM.get(c, out["t1"], now) if out.get("t1") else None; bm = BOT["model"].get(c)
        bp = bm if bm and m_ok(out, bm["t"]) and now - bm["t"] <= LAG_AGE else None
        mi = DM.INFO.get(DM.OF.get(c)) or {}
        if o:
            t = (f"Dell model {o['side']} {o['p'] * 100:.0f}% (read {now - o['t']:.0f}s ago, {o['tl']:.1f} min left; same code as the phone bot"
                 + (", live-corrected" if o.get("cal") else "") + f", model from {mi.get('src', '?')}) · Kalshi {o['mid'] * 100:.0f}% UP")
            if bp: t += f" · phone bot pushed {bp['side']} {bp['p'] * 100:.0f}%" + (" (matches)" if bp["side"] == o["side"] and abs(bp["p"] - o["p"]) <= 0.03 else " (differs: timing or correction)")
            L.append(dict(k="🧠", t=t, tone="up" if o["side"] == "UP" else "dn", s=f"{o['side']} {o['p'] * 100:.0f}% · Dell"))
        elif bp: L.append(dict(k="🧠", t=f"phone bot's model {bp['side']} {bp['p'] * 100:.0f}% (Dell reading not ready)", tone="", s=f"{bp['side']} {bp['p'] * 100:.0f}% · bot"))
        else: L.append(dict(k="🧠", t="model: " + (mi.get("err") or "first reading comes a minute into the window (3-14.6 min left)"), tone="", s="waiting"))
    if px and K:
        d = px - K
        L.append(dict(k="📍", t=(f"Pyth ≈ {fnum(px)} (Kalshi-implied, live) " if comm else f"{c} {fnum(px)} ")
                      + f"is {'▲' if d >= 0 else '▼'} {fnum(abs(d), px)} ({abs(out.get('dist_pct', 0)):.2f}%) {'over' if d >= 0 else 'under'} the "
                      + (f"strike {fnum(K)}" if comm else f"{end} target {fnum(K)}") + (f" · {out['z']:+.2f}σ" if out.get("z") is not None else "")
                      + f" · {max(tl, 0):.1f} min left", tone="up" if d >= 0 else "dn",
                      s=f"{'▲' if d >= 0 else '▼'} {fnum(abs(d), px)} ({abs(out.get('dist_pct', 0)):.2f}%)" + (f" · {out['z']:+.1f}σ" if out.get("z") is not None else "")))
    if comm and out.get("est_src") == "hyperliquid":
        pk = out.get("px_k")
        L.append(dict(k="🛢" if c in ("WTI", "BRENT", "NATGAS") else "🪙", t=f"live price from the Hyperliquid perp at Pyth level ({'basis ' + format(out['basis'], '+.3g') if out.get('basis') is not None else 'basis still measuring'})"
                      + (f" · Kalshi's price implies {fnum(pk, px)} ({pk - px:+.4g})" if pk else ""), tone="",
                      s=(f"Kalshi implies {fnum(pk, px)}" if pk else "perp live")))
    elif comm and out.get("px_est") is not None and out.get("basis") is not None:
        L.append(dict(k="🛢" if c in ("WTI", "BRENT", "NATGAS") else "🪙", t=f"futures check: {fnum(out['px_est'])} at Pyth level ({out['est_age'] / 60:.0f} min old, basis {out['basis']:+.3g})"
                      f" → UP {out['p_fair'] * 100:.0f}% allowing for the delay", tone="up" if out["p_fair"] >= .5 else "dn",
                      s=f"{fnum(out['px_est'])} → UP {out['p_fair'] * 100:.0f}%"))
    pg = out.get("paxg")
    if pg: L.append(dict(k="🟡", t=f"PAXG (live gold token) {pg['since_open']:+.3f}% since the window opened → leans {'UP' if pg['since_open'] >= 0 else 'DOWN'}", tone="up" if pg["since_open"] >= 0 else "dn",
                      s=f"{pg['since_open']:+.3f}% → {'UP' if pg['since_open'] >= 0 else 'DOWN'}"))
    pj = out.get("proj")
    if pj:
        pu = pj["p_up"]; ps = "UP" if pu >= .5 else "DOWN"
        L.append(dict(k="🎯", t=f"projected close {fnum(pj['mid'], px)} (80% range {fnum(pj['lo80'], px)}–{fnum(pj['hi80'], px)}) → {ps} {max(pu, 1 - pu) * 100:.0f}%"
                      + (f" · Kalshi {ps} at {(out['kmid'] if ps == 'UP' else 1 - out['kmid']) * 100:.0f}¢" if out.get("kmid") is not None else ""), tone="up" if pu >= .5 else "dn",
                      s=f"{fnum(pj['mid'], px)} → {ps} {max(pu, 1 - pu) * 100:.0f}%"))
    zq = out.get("z_fut") if comm else out.get("z")
    bq = bt_query(c, zq, tl)
    if bq:
        L.append(dict(k="📊", t=f"backtest ({bq['days']:.0f} days, {bq['windows']} windows of 1-min {'futures' if comm else 'prices'}): from {zq:+.1f}σ (±{bq['dz']:g}) with "
                      f"{max(tl - bq['dt'], 0):.0f}-{tl + bq['dt']:.0f} min left, {bq['side']} held {bq['rate'] * 100:.0f}% ({bq['held']} of {bq['n']})", tone="up" if bq["side"] == "UP" else "dn",
                      s=f"{bq['side']} held {bq['rate'] * 100:.0f}% · {bq['n']} cases"))
    elif S[c]["bt"] is None: L.append(dict(k="📊", t="backtest loading (1-min history for this market)…", tone=""))
    r = out.get("ret") or {}; ch = out.get("chart") or {}
    mv = " · ".join(f"{k} {r[n]:+.2f}σ" for k, n in (("1m", "r1"), ("5m", "r5"), ("15m", "r15"), ("1h", "r60")) if r.get(n) is not None)
    tr = " · ".join(f"{tf} {ch[tf]['trend']}" + (f" (RSI {ch[tf]['rsi']:.0f})" if ch[tf].get("rsi") == ch[tf].get("rsi") else "") for tf in ("1h", "4h") if ch.get(tf))
    if mv or tr: L.append(dict(k="📈", t=("moves " + mv if mv else "") + (" · trend " + tr if tr else "") + (" (futures)" if comm else ""), tone=""))
    lv = out.get("levels") or {}; ref = px or out.get("px_est")
    if ref and lv:
        bx = lv.get("boxes") or []; below = [b for b in bx if b["hi"] <= ref]; above = [b for b in bx if b["lo"] >= ref]
        parts = []
        if below: b = max(below, key=lambda b: b["hi"]); parts.append(f"support {b['tf']} {b['kind']} {fnum(b['lo'], ref)}–{fnum(b['hi'], ref)} ({fnum(ref - b['hi'], ref)} below)")
        if above: b = min(above, key=lambda b: b["lo"]); parts.append(f"resistance {b['tf']} {b['kind']} {fnum(b['lo'], ref)}–{fnum(b['hi'], ref)} ({fnum(b['lo'] - ref, ref)} above)")
        if lv.get("swl") and lv.get("swh"): parts.append(f"swing {fnum(lv['swl'], ref)} / {fnum(lv['swh'], ref)}")
        if lv.get("sweep"): parts.append("swept the lows and reclaimed" if lv["sweep"] > 0 else "swept the highs and rejected")
        if K and below and above:
            gb = [b for b in bx if min(K, ref) < (b["lo"] + b["hi"]) / 2 < max(K, ref)]
            if gb: parts.append(f"{len(gb)} level(s) between price and the {'strike' if comm else 'target'}: price must break them to flip")
        if parts: L.append(dict(k="📦", t=" · ".join(parts), tone=""))
    if comm:
        kf, kw = out.get("kflow") or {}, out.get("kwhales") or []
        t = (f"Kalshi takers {kf['share_up'] * 100:.0f}% UP over 3 min ({usd_s(kf['yes_usd'])} UP / {usd_s(kf['no_usd'])} DOWN)" if kf.get("share_up") is not None else "no Kalshi trades in 3 min")
        if kw: w = kw[0]; t += f" · {'🐋' if w['usd'] >= CWHALE_ALERT else 'big'} {w['side']} {usd_s(w['usd'])} at {w['px'] * 100:.0f}¢ {int(now - w['t'])}s ago"
        L.append(dict(k="💸", t=t, tone="up" if (kf.get("share_up") or .5) >= .5 else "dn",
                      s=f"Kalshi {kf['share_up'] * 100:.0f}% UP" if kf.get("share_up") is not None else "no trades 3 min"))
    else:
        f1, f5, kf = out.get("flow1") or {}, out.get("flow5") or {}, out.get("kflow") or {}
        t = " · ".join(x for x in (f"Coinbase takers {f1['share'] * 100:.0f}% buy (60 s)" if f1.get("share") is not None else "",
                                   f"{f5['share'] * 100:.0f}% (5 min)" if f5.get("share") is not None else "",
                                   f"Kalshi takers {kf['share_up'] * 100:.0f}% UP (3 min)" if kf.get("share_up") is not None else "") if x)
        bg = out.get("big") or []
        if bg: t += f" · whale {bg[0]['side']} {usd_s(bg[0]['usd'])} {int(now - bg[0]['t'])}s ago"
        if t: L.append(dict(k="💸", t=t, tone="up" if (f1.get("share") or .5) >= .5 else "dn",
                            s=" · ".join(x for x in (f"{f1['share'] * 100:.0f}% buy" if f1.get("share") is not None else "",
                                                     f"K {kf['share_up'] * 100:.0f}% UP" if kf.get("share_up") is not None else "") if x) or t[:46]))
    lv = out.get("live") or {}
    if lv:                                                       # forming 1/5/15-min candles: body, wick closes, gaps, runs (info, not in the call)
        def cd(m):
            r = lv.get(m) or {}
            if not r: return ""
            w = " upper-wick rejection" if r["wick"] < 0 else " lower-wick rejection" if r["wick"] > 0 else ""
            g = r.get("gap"); gs = f" · {'bearish' if g['dir'] < 0 else 'bullish'} gap {fnum(g['lo'], px)}–{fnum(g['hi'], px)}" if g else ""
            rn = " · 3 green in a row" if r["run"] > 0 else " · 3 red in a row" if r["run"] < 0 else ""
            return f"{m} {'▲' if r['dir'] > 0 else '▼' if r['dir'] < 0 else '·'} {r['body']:+.2f}%{w}{gs}{rn} ({int(r['left'])}s left)"
        r15 = lv.get("15m") or {}
        L.append(dict(k="🕯", t="candles forming now: " + " | ".join(x for x in (cd("1m"), cd("5m"), cd("15m")) if x),
                      tone="up" if r15.get("dir", 0) > 0 else "dn" if r15.get("dir", 0) < 0 else "",
                      s=" · ".join(f"{m}{'▲' if (lv.get(m) or {}).get('dir', 0) > 0 else '▼' if (lv.get(m) or {}).get('dir', 0) < 0 else '·'}"
                                   + (" wick" if (lv.get(m) or {}).get("wick") else "") + (" gap" if (lv.get(m) or {}).get("gap") else "") for m in ("1m", "5m", "15m"))))
    st = S[c]["settled"][-10:]
    if st: L.append(dict(k="🕘", t="last windows " + "".join("▲" if r["up"] else "▼" for r in st) + f" (oldest → newest) · {sum(r['up'] for r in st)} of {len(st)} UP", tone="",
                         s="".join("▲" if r["up"] else "▼" for r in st) + f" · {sum(r['up'] for r in st)}/{len(st)} UP"))
    od = out.get("oldbot") or {}; V = out.get("verdict") or {}
    if od: L.append(dict(k="🤖", t="old bot: " + od["txt"][:200] + (f" · {'agrees with' if od['side'] == V['side'] else 'DIFFERS from'} the engine" if od.get("side") and V.get("side") else ""),
                         tone="up" if od.get("side") == "UP" else "dn" if od.get("side") == "DOWN" else "",
                         s=(od.get("side") or "no call") + (" · same as engine" if od.get("side") and od.get("side") == V.get("side") else "")))
    for x in L:                                                  # one-line tile text (tap a tile for the full sentence)
        x["lab"] = BRIEF_LAB.get(x["k"], "")
        if not x.get("s"):
            t = re.sub(r"^(engine|old bot|moves|futures check|last windows):? ", "", x["t"])
            x["s"] = t.split(" · ")[0][:46] + ("…" if len(t.split(" · ")[0]) > 46 else "")
    return L


def candles_json(c):
    if GROUP[c] != "commodity" or S[c]["hlc"] or S[c]["lc"]: return candles_of(c)
    d = S[c]["candles"]
    if d is None: return []
    b = (S[c]["basis"] or 0.0) if GROUP[c] == "commodity" else 0.0           # commodities: futures shifted to Pyth's level
    d = d.tail(150); return [dict(time=int(t), open=o - b, high=h - b, low=l - b, close=cl - b) for t, o, h, l, cl in zip(d.ts, d.o, d.h, d.l, d.c)]


class Handler(BaseHTTPRequestHandler):
    def log_message(self, *a): pass
    def send(self, body, ctype="application/json", code=200):
        b = body.encode() if isinstance(body, str) else body
        self.send_response(code); self.send_header("Content-Type", ctype); self.send_header("Cache-Control", "no-store")
        self.send_header("Content-Length", str(len(b))); self.end_headers(); self.wfile.write(b)
    def coin(self, q):
        c = (q.get("coin") or ["BTC"])[0].upper(); return c if c in GROUP else "BTC"
    def do_GET(self):
        u = urlparse(self.path); q = parse_qs(u.query)
        try:
            if u.path in ("/", "/index.html"): return self.send(open(os.path.join(HERE, "index.html"), "rb").read(), "text/html; charset=utf-8")
            if u.path == "/api/state":
                c = self.coin(q); FOCUS[c] = time.time(); st = state_locked(c); now = time.time()
                g = GROUP[c]; st["tabs"] = [summary(k, now) for k in (COINS if g == "crypto" else COMMS)]
                for x in st["tabs"]: x.pop("kbook", None); x["stg"] = STG.tab(x["coin"], x.get("tk"))
                st["whales"] = STG.recent_whales(now); st["alert_topic_on"] = bool(STG.alert_topic)
                st["whale_rules"] = dict(STG.WH, mv=MV.get(c, (0, None))[1])
                st.update(group=g, feed=[x for x in BOT["feed"] if x.get("group") == g][:15], bot_ok=BOT["ok"], bot_on=topic_on(c), bot_err=BOT["err"], now=now,
                          lag_min=LAG_MIN, lag_note=LAG_NOTE, version=VERSION, call_mkts=list(CALL_MKTS), update=LEARN.update_available(VERSION), groups={k: dict(on=k in BOT["topics"]) for k in TOPIC_FILE})
                return self.send(json.dumps(st, default=float))
            if u.path == "/api/candles": return self.send(json.dumps(candles_json(self.coin(q))))
            if u.path == "/api/live":                                     # fast path for the chart: forming candle + price, ~4×/s
                c = self.coin(q); s_ = S[c]
                cs_ = candles_of(c, 2)
                return self.send(json.dumps(dict(px=s_["px"], t=s_["px_t"], candle=cs_[-1] if cs_ else None, prev=cs_[-2] if len(cs_) > 1 else None)))
            return self.send("not found", "text/plain", 404)
        except Exception as e: return self.send(json.dumps(dict(error=str(e), tb=traceback.format_exc()[-800:])), code=500)
    def do_POST(self):
        u = urlparse(self.path)
        try:
            if u.path == "/api/topic":
                n = int(self.headers.get("Content-Length") or 0); body = json.loads(self.rfile.read(n) or b"{}")
                g = body.get("group") or "crypto"; set_topic(body.get("topic"), g); return self.send(json.dumps(dict(ok=True, on=g in BOT["topics"])))
            if u.path == "/api/alert_topic":
                n = int(self.headers.get("Content-Length") or 0); body = json.loads(self.rfile.read(n) or b"{}")
                STG.set_topic(body.get("topic")); return self.send(json.dumps(dict(ok=True, on=bool(STG.alert_topic))))
            return self.send("not found", "text/plain", 404)
        except Exception as e: return self.send(json.dumps(dict(ok=False, error=str(e))), code=400)


def start():
    threading.Thread(target=cb_stream, daemon=True).start(); threading.Thread(target=settle_loop, daemon=True).start()
    threading.Thread(target=hl_stream, daemon=True).start()
    threading.Thread(target=DM.loop, args=(lambda: {c: S[c]["mk"] for c in COINS if S[c].get("mk")}, lambda m: print("  " + m, flush=True)), daemon=True).start()
    for c in COINS:
        loop(cb_ticker, 2, 5, c); loop(k_market, 5, 10, c); loop(k_book, 2, 8, c); loop(cb_candles, 15, 60, c)
        loop(cb_book, 2, 10, c); loop(cb_trades, 2, 5, c); loop(k_trades, 4, 20, c); loop(kr_trades, 4, 15, c); loop(k_settled, 120, 600, c)
    for c in COMMS:
        loop(k_market, 5, 15, c); loop(k_book, 2, 10, c); loop(k_trades, 4, 30, c); loop(k_settled, 60, 300, c); loop(yf_bars, 20, 120, c)
        loop(hl_candles, 30, 120, c)
    loop(paxg, 3, 30, "GOLD")
    def tv_run():
        while True:
            try: tv_scan()
            except Exception as e: TV["err"] = f"{type(e).__name__}: {str(e)[:80]}"
            time.sleep(15)
    threading.Thread(target=tv_run, daemon=True).start()
    apply_settings(dict(ENG_INFO)); threading.Thread(target=learn_loop, daemon=True).start()
    threading.Thread(target=sweep, daemon=True).start()
    env = [x.strip() for x in os.getenv("NTFY_TOPICS", "").split(",")]
    for i, g in enumerate(("crypto", "commodity")):
        t = env[i] if i < len(env) and env[i] else (open(TOPIC_FILE[g]).read().strip() if os.path.exists(TOPIC_FILE[g]) else "")
        if t and re.fullmatch(r"[A-Za-z0-9_-]{1,64}", t): BOT["topics"][g] = t
    restart_ntfy()


def lan_ip():
    try:
        s = socket.socket(socket.AF_INET, socket.SOCK_DGRAM); s.connect(("10.255.255.255", 1)); ip = s.getsockname()[0]; s.close(); return ip
    except Exception: return None


if __name__ == "__main__":
    port = int(os.getenv("PORT", 8090)); ipad = "--ipad" in sys.argv
    try: srv = ThreadingHTTPServer(("0.0.0.0" if ipad else "127.0.0.1", port), Handler)
    except OSError:
        print(f"\nPort {port} is already in use: an OLDER dashboard window is probably still open.\n"
              "Close every other black dashboard window (or restart the computer), then double-click start_dashboard again.\n", flush=True)
        sys.exit(1)
    start()
    print(f"\nVersion {VERSION}")
    print(f"Kalshi live dashboard is running (read-only, public data). Leave this window open.\n  On this computer: http://localhost:{port}")
    if ipad: print(f"  On your iPad (same Wi-Fi): http://{lan_ip() or '<this computer IP>'}:{port}\n  If Windows asks about the firewall, allow it on Private networks.")
    print(flush=True)
    srv.serve_forever()
