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
import json, math, os, re, socket, sys, threading, time, traceback
from collections import deque
from datetime import datetime
from http.server import ThreadingHTTPServer, BaseHTTPRequestHandler
from urllib.parse import urlparse, parse_qs
import numpy as np, requests

HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(HERE); sys.path.insert(0, ROOT)
import trend as T

KALSHI = "https://api.elections.kalshi.com/trade-api/v2"
CB = "https://api.exchange.coinbase.com"
KR = {"BTC": "XBTUSD", "DOGE": "XDGUSD"}
BIG = {"BTC": 10000, "ETH": 10000, "SOL": 5000, "BNB": 5000, "XRP": 5000, "DOGE": 2500, "HYPE": 2500, "ZEC": 2500, "NEAR": 1000}
COINS = {c: dict(cb=f"{c}-USD", kr=KR.get(c, f"{c}USD"), k=f"KX{c}15M", big=float(os.getenv("BIG_USD") or BIG[c]))
         for c in ("BTC", "ETH", "SOL", "XRP", "DOGE", "BNB", "HYPE", "ZEC", "NEAR")}
FIVE = ("BTC", "ETH", "SOL", "XRP", "DOGE")                              # the 5-coin bot; the other 4 come from crypto9
LOCK_Z, LOCK_LO, LOCK_HI, LOCK_TL = 2.5, 0.80, 0.97, (3.0, 8.0)        # same as kalshi_whale.py
LAG_MIN = float(os.getenv("LAG_MIN", 0.10))                             # ⏱ lag: a side priced this far under its fair value
LAG_AGE = 240                                                           # use the bot's model % for up to 4 min after its push
LAG_SIDES = os.getenv("LAG_SIDES", "DOWN")                               # only DOWN lags paid in both halves (UP lost in older days)
LAG_NOTE = "tested 6 days: DOWN lags won 60-64% at 51-52¢, +13% to +18%/$ (both halves)"


def _proj(d):
    try: return json.load(open(os.path.join(ROOT, d, "proj.json")))
    except Exception: return {}
PROJ = {"kcrypto": _proj("kcrypto"), "kcrypto9": _proj("kcrypto9")}
S = {c: dict(px=None, px_t=0, ticks=deque(maxlen=1200), book=None, walls={}, pulls=deque(maxlen=60), trades=deque(maxlen=20000), seen=set(),
             kr=deque(maxlen=3000), kr_last=None, mk=None, kbook=None, kh=deque(maxlen=600), lag0=None, ktr=deque(maxlen=600), candles=None, chart=None, boxes=None, err="")
     for c in COINS}
BOT = dict(feed=deque(maxlen=80), last={}, model={}, ok=False, err="", topic=None, gen=0, seen=set(), last_id=None)
CALLS = {c: [] for c in ("BTC", "ETH", "SOL", "XRP", "DOGE", "BNB", "HYPE", "ZEC", "NEAR")}   # the bot's calls (from ntfy) + results
EVENTS = {}                                                               # (coin, ticker) -> this round's log
FOCUS = {}                                                                # coin -> last time a page showed it (fast refresh)
H = requests.Session(); H.headers["User-Agent"] = "kalshi-live-dashboard/1.1"
TOPIC_FILE = os.path.join(HERE, "ntfy_topic.txt")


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
def cb_stream():
    import websocket
    rev = {v["cb"]: k for k, v in COINS.items()}
    while True:
        try:
            ws = websocket.create_connection("wss://ws-feed.exchange.coinbase.com", timeout=30)
            ws.send(json.dumps({"type": "subscribe", "product_ids": list(rev), "channels": ["ticker"]}))
            while True:
                m = json.loads(ws.recv())
                if m.get("type") == "ticker" and m.get("product_id") in rev:
                    c = rev[m["product_id"]]; now = time.time(); px = float(m["price"]); s = S[c]
                    s["px"], s["px_t"] = px, now
                    if s["ticks"] and now - s["ticks"][-1][0] < 1: s["ticks"][-1] = (s["ticks"][-1][0], px)
                    else: s["ticks"].append((now, px))
        except Exception: time.sleep(3)


def cb_ticker(c):                                    # backup if the price stream drops
    if time.time() - S[c]["px_t"] < 5: return
    j = get(f"{CB}/products/{COINS[c]['cb']}/ticker"); now = time.time()
    S[c]["px"], S[c]["px_t"] = float(j["price"]), now; S[c]["ticks"].append((now, float(j["price"])))


def step_of(px):
    raw = px * 2e-4; e = 10 ** math.floor(math.log10(raw)); return min((1, 2, 5, 10), key=lambda m: abs(m * e - raw)) * e


def cb_book(c):
    j = get(f"{CB}/products/{COINS[c]['cb']}/book", level=2); now = time.time(); s = S[c]
    bids = [(float(p), float(q)) for p, q, *_ in j.get("bids", [])]; asks = [(float(p), float(q)) for p, q, *_ in j.get("asks", [])]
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
    s["book"] = dict(t=now, mid=mid, step=st, bids=sorted(B.items(), reverse=True)[:8], asks=sorted(A.items())[:8], med=med,
                     imb=(bq - aq) / (bq + aq) if bq + aq else 0.0, bq=bq, aq=aq,
                     fake_buy=sum(1 for p in recent if p["side"] == "buy"), fake_sell=sum(1 for p in recent if p["side"] == "sell"),
                     fake_lv=[(p["side"], p["px"]) for p in recent][-6:])


def cb_trades(c):
    j = get(f"{CB}/products/{COINS[c]['cb']}/trades", limit=1000); s = S[c]; new = []
    for x in reversed(j):
        tid = x.get("trade_id")
        if tid in s["seen"]: continue
        s["seen"].add(tid)
        new.append((ts_of(x["time"]), float(x["price"]), float(x["size"]), 1 if x["side"] == "sell" else -1))   # side = maker's: maker sell = taker BUY
    if new:
        merged = sorted(list(s["trades"]) + new); s["trades"].clear(); s["trades"].extend(merged[-20000:])
    if len(s["seen"]) > 60000: s["seen"] = set(t for t in list(s["seen"])[-20000:])


def cb_candles(c):
    s = S[c]; now = time.time()
    d = T.coinbase_candles(COINS[c]["cb"], now - 8 * 3600, now, 60)          # same 8 h of 1-min candles the bot uses
    if len(d): s["candles"] = d
    if s["chart"] is None or now - s["chart"]["t"] > 300:                    # 📈 4h / 1h trend from closed hourlies
        h = T.coinbase_candles(COINS[c]["cb"], now - 600 * 3600, now, 3600); r = {"t": now}
        for tf, cd in (("4h", T.to_4h(h, True)), ("1h", T.to_1h(h))):
            cd = T.indicators(cd); i = int(np.searchsorted(cd.te.values, now, side="right") - 1) if len(cd) else -1
            if i >= 50: x = cd.iloc[i]; r[tf] = dict(trend=x.trend, txt=T.text(x, tf), pat=x.pat, rsi=float(x.rsi))
        s["chart"] = r
    if focused(c) and len(d) > 120:                                           # 📦 boxes + swing levels
        sn = T.boxes(d, "1m", n_sw=10, snaps=[now]).get(now) or {}
        s5 = T.boxes(T.resample(d, 300), "5m", n_sw=4, snaps=[now]).get(now) or {}
        s["boxes"] = dict(boxes=(sn.get("boxes") or []) + (s5.get("boxes") or []), sweep=sn.get("sweep") or s5.get("sweep") or 0,
                          swl=sn.get("swl"), swh=sn.get("swh"), snap=sn)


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
    ms = get(f"{KALSHI}/markets", series_ticker=COINS[c]["k"], status="open", limit=5).get("markets") or []
    ms = [x for x in ms if x.get("floor_strike") is not None and ts_of(x["close_time"]) > time.time() + 1]
    if not ms: return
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


# ---------------- the bot's real calls (your ntfy topic) ----------------
LINE = re.compile(r"^(⭐|🔒|🔐|🚨|👀|🙈|🚫)\S*\s*(" + "|".join(COINS) + r")\b(.*)$")
TITLE = re.compile(r"(?:^|·\s*)\S*\s*(" + "|".join(COINS) + r"): BUY (UP|DOWN)")
KIND = {"⭐": "CALL", "🔒": "HOLDING", "🔐": "LOCK", "🚨": "FLIPPED", "👀": "in play", "🙈": "skip", "🚫": "no call"}
LIVE = ("CALL", "HOLDING", "LOCK", "FLIPPED")


def note_bot(c, t, kind, side, line):
    prev = BOT["last"].get(c)
    if prev and prev["kind"] in LIVE and kind not in LIVE and int(prev["t"] // 900) == int(t // 900): return   # a sheet line doesn't erase a live call
    BOT["last"][c] = dict(t=t, kind=kind, side=side, line=line[:240])


def ntfy_stream(topic, gen):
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
                    BOT["feed"].appendleft(dict(t=t, title=title[:160]))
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
                ms = get(f"{KALSHI}/markets", series_ticker=COINS[c]["k"], status="settled", limit=100).get("markets") or []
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
    j = get(f"{KALSHI}/series/{COINS[c]['k']}/markets/{x['tk']}/candlesticks", start_ts=int(x["t"]) - 60, end_ts=int(x["t1"]), period_interval=1)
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


def set_topic(topic):
    topic = (topic or "").strip()
    if topic and not re.fullmatch(r"[A-Za-z0-9_-]{1,64}", topic): raise ValueError("topic can only have letters, numbers, - and _")
    BOT["gen"] += 1; BOT["topic"] = topic or None; BOT["ok"] = False; BOT["feed"].clear(); BOT["last"].clear(); BOT["model"].clear()
    BOT["seen"].clear(); BOT["last_id"] = None
    for v in CALLS.values(): v.clear()
    try:
        if topic: open(TOPIC_FILE, "w").write(topic)
        elif os.path.exists(TOPIC_FILE): os.remove(TOPIC_FILE)
    except Exception: pass
    if topic: threading.Thread(target=ntfy_stream, args=(topic, BOT["gen"]), daemon=True).start()


# ---------------- reads (same math as the bot) ----------------
Phi = lambda x: 0.5 * (1 + math.erf(x / math.sqrt(2)))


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
    s = S[c]; now = now or time.time(); m = s["mk"]; px = s["px"]; out = dict(coin=c, px=px, live=now - s["px_t"] < 15)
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
    bm = BOT["model"].get(c)
    if bm and m_ok(out, bm["t"]) and now - bm["t"] <= LAG_AGE:
        ask = kb["ya"] if bm["side"] == "UP" else 1 - kb["yb"]; disc = bm["p"] - ask; sg = 1 if bm["side"] == "UP" else -1
        r.update(side=bm["side"], disc=disc, ask=ask, model=bm["p"], age=now - bm["t"], tested=bm["side"] in LAG_SIDES,
                 on=disc >= LAG_MIN and 0.05 <= ask <= 0.95 and bm["side"] in LAG_SIDES)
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


def m_ok(out, t): return out.get("t0") is not None and t >= out["t0"] - 5


def state(c):
    s = S[c]; now = time.time(); out = summary(c, now); out["err"] = s["err"]; m = s["mk"]; px = s["px"]; d = s["candles"]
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
    bars = [[0.0, 0.0] for _ in range(15)]
    for t, p, q, sd in tr:
        k = int((now - t) // 60)
        if 0 <= k < 15: bars[14 - k][0 if sd > 0 else 1] += p * q
    out["bars"] = [dict(b=b, s=s_) for b, s_ in bars]
    big = COINS[c]["big"]
    out["big"] = [dict(t=t, px=p, q=q, usd=p * q, side="BUY" if sd > 0 else "SELL") for t, p, q, sd in tr[-4000:] if p * q >= big and now - t < 900][-12:][::-1]
    out["big_min"] = big
    kr = list(s["kr"]); out["kraken"] = dict(px=kr[-1][1] if kr and now - kr[-1][0] < 900 else None, **flow(kr, now, 300))
    kt = [x for x in s["ktr"] if now - x[0] <= 180]; yu = sum(x[2] for x in kt if x[1] == "yes"); nu = sum(x[2] for x in kt if x[1] == "no")
    out["kflow"] = dict(yes_usd=yu, no_usd=nu, share_up=yu / (yu + nu) if yu + nu else None, n=len(kt))
    if s["book"] and now - s["book"]["t"] < 10: out["book"] = s["book"]
    ch = s["chart"] or {}; out["chart"] = {k: v for k, v in ch.items() if k in ("4h", "1h")}
    bx = s["boxes"] or {}
    if bx: out["levels"] = dict(swl=bx.get("swl"), swh=bx.get("swh"), sweep=bx.get("sweep"),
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
    terminal(c, out, now)
    return out


def terminal(c, out, now):
    """Everything the terminal-style page needs beyond the basics: verdict, minute bar, tape, gates, round log, call log."""
    s = S[c]; m = s["mk"]
    if not m: return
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
    # verdict: the bot's call for this round, else a live 🔐 lock or ⏱ lag, else STAY OUT with the reason
    bc, lk, lg = out.get("bot") or {}, out.get("lock") or {}, out.get("lag") or {}
    fired, word, side, why = [], "STAY OUT", None, ""
    if bc.get("kind") in ("CALL", "HOLDING", "LOCK", "FLIPPED") and bc.get("side"):
        side = word = bc["side"]
        fired.append({"CALL": "MODEL", "HOLDING": "MODEL", "LOCK": "LOCK", "FLIPPED": "FLIP"}[bc["kind"]]); why = bc["line"]
    elif lk.get("met"):
        side = word = lk["side"]; fired.append("LOCK"); why = f"lock rule met on live data: {lk['z']:.1f}σ past the target, ask {lk['ask'] * 100:.0f}¢"
    elif lg.get("on"):
        side = word = lg["side"]; fired.append("LAG"); why = f"Kalshi asks {lg['ask'] * 100:.0f}¢ for {lg['side']}; the bot's model says {lg['model']:.0%}"
    else:
        if bc.get("kind") == "skip": why = "bot: " + bc["line"].split(" · ", 1)[-1]
        elif bc.get("kind") in ("in play", "no call"): why = "bot: no call yet · " + bc["line"].split(" · ", 1)[-1]
        elif not BOT["topic"]: why = "bot not connected: type your ntfy topic above to see its real calls"
        else: why = "no call from the bot this round yet"
    # live lean from the data alone (not a bot call): price-vs-target odds, Kalshi's price and the 🎯 projection, averaged
    ps = [x for x in ((out.get("proj") or {}).get("p_up"), out.get("p_fair"), out.get("kmid")) if x is not None]
    lean = None
    if ps:
        pu = float(np.mean(ps)); agree = all((x >= 0.5) == (pu >= 0.5) for x in ps)
        lean = dict(side="UP" if pu >= 0.5 else "DOWN", p=max(pu, 1 - pu), agree=agree, n=len(ps),
                    strength="strong" if agree and max(pu, 1 - pu) >= 0.80 else "leaning" if agree and max(pu, 1 - pu) >= 0.60 else "toss-up")
    if lg.get("on") and "LAG" not in fired and lg["side"] == side: fired.append("LAG")
    ch = out.get("chart") or {}
    if side and (ch.get("4h") or {}).get("trend") == ("bullish" if side == "UP" else "bearish"): fired.insert(0, "TREND")
    first = next((x for x in CALLS.get(c, []) if x["t1"] == int(m["t1"]) and x["branch"] != "flip"), None)
    kb = out.get("kbook") or {}; ya, yb = kb.get("ya"), kb.get("yb")
    up_side = side == "UP" if side else (out.get("kmid") or 0.5) >= 0.5
    ask = (ya if up_side else (1 - yb if yb is not None else None)) if ya is not None else None
    out["verdict"] = dict(word=word, side=side, fired=fired, why=why[:260], ask=ask, called_min=first["minute"] if first else None,
                          branch=first["branch"] if first else None, lean=lean)
    # gate array
    G = []; f1 = out.get("flow1") or {}
    if f1.get("share") is not None and f1.get("n", 0) >= 5:
        bs = f1["share"]; heavy = "UP" if bs >= 0.5 else "DOWN"; strong = max(bs, 1 - bs) >= 0.70
        G.append(dict(name="PRESSURE", st=("bad" if side and heavy != side else "warn") if strong else "ok",
                      txt=f"{bs * 100:.1f}% taker buy · {f1['buy'] + f1['sell']:.4g} {c}/60s" + (f" · {heavy} pressure" if strong else "")
                          + (" · against the call" if strong and side and heavy != side else "")))
    r1h = (ch.get("1h") or {}).get("trend"); r60 = (out.get("ret") or {}).get("r60")
    if r1h:
        against = bool(side) and r1h == ("bearish" if side == "UP" else "bullish")
        G.append(dict(name="REGIME 1H", st="warn" if against else "ok", txt=r1h + (f" · ret1h {r60:+.2f}σ" if r60 is not None else "") + (" · against the call" if against else "")))
    if (ch.get("4h") or {}).get("trend"):
        G.append(dict(name="TREND 4H", st="ok", txt=ch["4h"]["trend"] + (" · with the call" if "TREND" in fired else "")))
    age_p = now - s["px_t"] if s["px_t"] else 99; age_k = now - kb["t"] if kb.get("t") else 99; age = max(age_p, age_k)
    G.append(dict(name="DATA FRESHNESS", st="ok" if age < 6 else "warn" if age < 30 else "bad", txt=f"{'fresh' if age < 6 else 'stale'} · price {age_p:.1f}s · Kalshi {age_k:.1f}s"))
    if ya is not None and yb is not None:
        spr = ya - yb; ok = spr <= 0.03 and (ask is None or 0.05 <= ask <= 0.95)
        G.append(dict(name="EXECUTION", st="ok" if ok else "warn", txt=f"spread {spr * 100:.0f}¢" + (f" · ask {ask * 100:.0f}¢" if ask is not None else "") + (" · inside limits" if ok else " · wide or extreme")))
    if lk:
        G.append(dict(name="LOCK RULE", st="ok" if lk["met"] else "idle", txt=f"{lk['side']} {lk['z']:.2f}σ (needs 2.5) · {out['tl']:.1f} min left (3-8) · ask {lk['ask'] * 100:.0f}¢ (80-97)" + (" · MET" if lk["met"] else "")))
    if lg.get("model") is not None:
        G.append(dict(name="LAG", st="ok" if lg.get("on") else "idle", txt=f"{lg['side']} {lg['disc'] * 100:+.0f}¢ under the bot's model {lg['model']:.0%}" + ("" if lg.get("tested") else " · UP lags untested")))
    cs = out.get("consistency")
    if cs: G.append(dict(name="CALL CHECK", st="bad" if cs["warn"] else "ok", txt="; ".join(cs["warn"]) if cs["warn"] else f"live data backs {cs['side']}"))
    bk = out.get("book")
    if bk: G.append(dict(name="BOOK", st="warn" if (bk["fake_buy"] + bk["fake_sell"]) else "ok", txt=f"{'buy' if bk['imb'] >= 0 else 'sell'} side heavier {abs(bk['imb']) * 100:.0f}% near price · pulled walls {bk['fake_buy']} buy / {bk['fake_sell']} sell"))
    if out.get("sigma_usd"): G.append(dict(name="SIGMA", st="ok", txt=f"{out['sigma_usd']:.4g} to the close" + (f" · ATR14 (15m) {out['atr14']:.4g}" if out.get("atr14") else "")))
    out["gates"] = G
    if cs and cs["warn"]:
        for w in cs["warn"]: ev(c, m["tk"], now, "⚠ " + w)
    out["events"] = EVENTS.get((c, int(m["t1"])), [])
    rows = CALLS.get(c, []); out["calls"] = rows[::-1][:30]
    out["record"] = dict(w=sum(x["result"] == "WIN" for x in rows), l=sum(x["result"] == "LOSS" for x in rows))
    out["record_all"] = dict(w=sum(x["result"] == "WIN" for v in CALLS.values() for x in v), l=sum(x["result"] == "LOSS" for v in CALLS.values() for x in v))


def candles_json(c):
    d = S[c]["candles"]
    if d is None: return []
    d = d.tail(150); return [dict(time=int(t), open=o, high=h, low=l, close=cl) for t, o, h, l, cl in zip(d.ts, d.o, d.h, d.l, d.c)]


class Handler(BaseHTTPRequestHandler):
    def log_message(self, *a): pass
    def send(self, body, ctype="application/json", code=200):
        b = body.encode() if isinstance(body, str) else body
        self.send_response(code); self.send_header("Content-Type", ctype); self.send_header("Cache-Control", "no-store")
        self.send_header("Content-Length", str(len(b))); self.end_headers(); self.wfile.write(b)
    def coin(self, q):
        c = (q.get("coin") or ["BTC"])[0].upper(); return c if c in COINS else "BTC"
    def do_GET(self):
        u = urlparse(self.path); q = parse_qs(u.query)
        try:
            if u.path in ("/", "/index.html"): return self.send(open(os.path.join(HERE, "index.html"), "rb").read(), "text/html; charset=utf-8")
            if u.path == "/api/state":
                c = self.coin(q); FOCUS[c] = time.time(); st = state(c); now = time.time()
                st["tabs"] = [summary(k, now) for k in COINS]
                for x in st["tabs"]: x.pop("kbook", None)
                st.update(feed=list(BOT["feed"])[:15], bot_ok=BOT["ok"], bot_on=bool(BOT["topic"]), bot_err=BOT["err"], now=now, lag_min=LAG_MIN, lag_note=LAG_NOTE)
                return self.send(json.dumps(st, default=float))
            if u.path == "/api/candles": return self.send(json.dumps(candles_json(self.coin(q))))
            return self.send("not found", "text/plain", 404)
        except Exception as e: return self.send(json.dumps(dict(error=str(e), tb=traceback.format_exc()[-800:])), code=500)
    def do_POST(self):
        u = urlparse(self.path)
        try:
            if u.path == "/api/topic":
                n = int(self.headers.get("Content-Length") or 0); body = json.loads(self.rfile.read(n) or b"{}")
                set_topic(body.get("topic")); return self.send(json.dumps(dict(ok=True, on=bool(BOT["topic"]))))
            return self.send("not found", "text/plain", 404)
        except Exception as e: return self.send(json.dumps(dict(ok=False, error=str(e))), code=400)


def start():
    threading.Thread(target=cb_stream, daemon=True).start(); threading.Thread(target=settle_loop, daemon=True).start()
    for c in COINS:
        loop(cb_ticker, 2, 5, c); loop(k_market, 5, 10, c); loop(k_book, 2, 8, c); loop(cb_candles, 15, 60, c)
        loop(cb_book, 2, None, c); loop(cb_trades, 2, None, c); loop(k_trades, 4, None, c); loop(kr_trades, 4, None, c)
    t = os.getenv("NTFY_TOPICS", "").split(",")[0].strip()
    if not t and os.path.exists(TOPIC_FILE): t = open(TOPIC_FILE).read().strip()
    if t: set_topic(t)


def lan_ip():
    try:
        s = socket.socket(socket.AF_INET, socket.SOCK_DGRAM); s.connect(("10.255.255.255", 1)); ip = s.getsockname()[0]; s.close(); return ip
    except Exception: return None


if __name__ == "__main__":
    port = int(os.getenv("PORT", 8090)); ipad = "--ipad" in sys.argv; start()
    print(f"\nKalshi live dashboard is running (read-only, public data). Leave this window open.\n  On this computer: http://localhost:{port}")
    if ipad: print(f"  On your iPad (same Wi-Fi): http://{lan_ip() or '<this computer IP>'}:{port}\n  If Windows asks about the firewall, allow it on Private networks.")
    print(flush=True)
    ThreadingHTTPServer(("0.0.0.0" if ipad else "127.0.0.1", port), Handler).serve_forever()
