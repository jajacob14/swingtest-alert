"""Kalshi 15-min live dashboard (2026-12-14). Runs on your own computer, read-only, public data only — no Kalshi account, no
keys, no trading. Open http://localhost:8090 after starting it:

    pip3 install -r requirements.txt
    python3 dashboard/live.py                          # crypto coins
    NTFY_TOPICS=your-crypto-topic python3 dashboard/live.py    # + the bot's real calls from your ntfy channel

Feeds (refresh): Coinbase price stream (live) · Coinbase order book top 50 (2 s) · Coinbase trades (2 s) · Coinbase 1-min
candles (15 s) · Kraken trades (5 s) · Kalshi open window, order book (2 s) and trades (4 s) · your ntfy topic (live stream).
Reads computed the same way the bot does: spot vs target in volatility units (σ), the 🔐 lock rule (|z| ≥ 2.5 with 3-8 min
left at 80-97¢), the 🎯 close projection (trend.proj_feats + the bot's proj.json), 4h/1h trend, 📦 boxes and 📐 trendlines.
"""
import json, math, os, re, sys, threading, time, traceback
from collections import deque
from datetime import datetime, timezone
from http.server import ThreadingHTTPServer, BaseHTTPRequestHandler
from urllib.parse import urlparse, parse_qs
import numpy as np, pandas as pd, requests

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); sys.path.insert(0, ROOT)
import trend as T

KALSHI = "https://api.elections.kalshi.com/trade-api/v2"
CB = "https://api.exchange.coinbase.com"
COINS = {"BTC": dict(cb="BTC-USD", kr="XBTUSD", k="KXBTC15M"), "ETH": dict(cb="ETH-USD", kr="ETHUSD", k="KXETH15M"),
         "SOL": dict(cb="SOL-USD", kr="SOLUSD", k="KXSOL15M"), "XRP": dict(cb="XRP-USD", kr="XRPUSD", k="KXXRP15M"),
         "DOGE": dict(cb="DOGE-USD", kr="XDGUSD", k="KXDOGE15M")}
LOCK_Z, LOCK_LO, LOCK_HI, LOCK_TL = 2.5, 0.80, 0.97, (3.0, 8.0)        # same as kalshi_whale.py
BIG_USD = float(os.getenv("BIG_USD", 10000))
PROJ = {}
try: PROJ = json.load(open(os.path.join(ROOT, "kcrypto", "proj.json")))
except Exception: pass
S = {c: dict(px=None, px_t=0, ticks=deque(maxlen=900), book=None, walls={}, pulls=deque(maxlen=50), trades=deque(maxlen=20000), seen=set(),
             kr=deque(maxlen=3000), kr_last="0", mk=None, kbook=None, ktr=deque(maxlen=500), candles=None, chart=None, boxes=None,
             proj=None, err="") for c in COINS}
BOT = dict(feed=deque(maxlen=80), last={}, ok=False, err="")
H = requests.Session(); H.headers["User-Agent"] = "kalshi-live-dashboard/1.0"


def ts_of(s):
    try: return datetime.fromisoformat(str(s).replace("Z", "+00:00")).timestamp()
    except Exception: return 0.0


def get(url, **p):
    r = H.get(url, params=p, timeout=8); r.raise_for_status(); return r.json()


def loop(fn, every, *a):
    def run():
        while True:
            t0 = time.time()
            try: fn(*a)
            except Exception as e:
                c = a[0] if a and a[0] in S else None
                if c: S[c]["err"] = f"{fn.__name__}: {e}"
            time.sleep(max(0.2, every - (time.time() - t0)))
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
                    s["px"], s["px_t"] = px, now; s["ticks"].append((now, px))
        except Exception: time.sleep(3)


def cb_ticker(c):                                    # fallback if the stream is down
    if time.time() - S[c]["px_t"] < 5: return
    j = get(f"{CB}/products/{COINS[c]['cb']}/ticker"); now = time.time()
    S[c]["px"], S[c]["px_t"] = float(j["price"]), now; S[c]["ticks"].append((now, float(j["price"])))


def step_of(px):
    raw = px * 2e-4; e = 10 ** math.floor(math.log10(raw)); return min((1, 2, 5, 10), key=lambda m: abs(m * e - raw)) * e


def cb_book(c):
    j = get(f"{CB}/products/{COINS[c]['cb']}/book", level=2); now = time.time(); s = S[c]
    bids = [(float(p), float(q)) for p, q, *_ in j.get("bids", [])]; asks = [(float(p), float(q)) for p, q, *_ in j.get("asks", [])]
    if not bids or not asks: return
    mid = (bids[0][0] + asks[0][0]) / 2; st = step_of(mid)
    def binned(lv, down):
        out = {}
        for p, q in lv:
            k = round((math.floor(p / st) if down else math.ceil(p / st)) * st, 10); out[k] = out.get(k, 0) + q
        return out
    B, A = binned(bids, True), binned(asks, False)
    # 🚩 fake-wall watch: a big resting level that vanishes before price gets there, without trades at that price
    old = s["walls"]; allq = list(B.values()) + list(A.values()); med = float(np.median(allq)) if allq else 0
    for side, cur in (("buy", B), ("sell", A)):
        for k, (q0, t0) in list(old.get(side, {}).items()):
            q1 = cur.get(k, 0.0)
            if q0 >= 3 * med and q1 <= 0.3 * q0 and abs(k - mid) >= st:
                traded = sum(t[2] for t in list(s["trades"])[-400:] if t[0] >= t0 and abs(t[1] - k) <= st)
                if traded < 0.3 * (q0 - q1): s["pulls"].append(dict(t=now, side=side, px=k, q=round(q0 - q1, 4)))
    s["walls"] = {"buy": {k: (q, now) for k, q in B.items()}, "sell": {k: (q, now) for k, q in A.items()}}
    near = lambda d, lo, hi: sum(q for p, q in d if lo <= p <= hi)
    bq, aq = near(bids, mid * 0.999, mid), near(asks, mid, mid * 1.001)
    recent = [p for p in s["pulls"] if now - p["t"] < 120]
    s["book"] = dict(t=now, mid=mid, step=st, bids=sorted(B.items(), reverse=True)[:8], asks=sorted(A.items())[:8], med=med,
                     imb=(bq - aq) / (bq + aq) if bq + aq else 0.0, bq=bq, aq=aq,
                     fake_buy=sum(1 for p in recent if p["side"] == "buy"), fake_sell=sum(1 for p in recent if p["side"] == "sell"),
                     fake_lv=[(p["side"], p["px"]) for p in recent][-6:])


def cb_trades(c):
    j = get(f"{CB}/products/{COINS[c]['cb']}/trades", limit=1000); s = S[c]
    for x in reversed(j):
        tid = x.get("trade_id")
        if tid in s["seen"]: continue
        s["seen"].add(tid); px, q = float(x["price"]), float(x["size"])
        s["trades"].append((ts_of(x["time"]), px, q, 1 if x["side"] == "sell" else -1))   # Coinbase side = maker's: maker sell = taker BUY
    if len(s["seen"]) > 50000: s["seen"] = set(t for t in list(s["seen"])[-20000:])


def cb_candles(c):
    s = S[c]; now = time.time()
    d = T.coinbase_candles(COINS[c]["cb"], now - 8 * 3600, now, 60)       # same 8 h of 1-min candles the bot uses
    if len(d): s["candles"] = d
    if s["chart"] is None or now - s["chart"]["t"] > 300:                                      # 📈 4h / 1h trend from hourlies
        h = T.coinbase_candles(COINS[c]["cb"], now - 600 * 3600, now, 3600); r = {"t": now}
        for tf, cd in (("4h", T.to_4h(h, True)), ("1h", T.to_1h(h))):
            cd = T.indicators(cd); i = int(np.searchsorted(cd.te.values, now, side="right") - 1)
            if i >= 50: x = cd.iloc[i]; r[tf] = dict(trend=x.trend, txt=T.text(x, tf), pat=x.pat, rsi=float(x.rsi))
        s["chart"] = r
    if len(d) > 120:                                                                           # 📦 boxes + 📐 lines
        sn = T.boxes(d, "1m", n_sw=10, snaps=[now]).get(now) or {}
        s5 = T.boxes(T.resample(d, 300), "5m", n_sw=4, snaps=[now]).get(now) or {}
        s["boxes"] = dict(boxes=(sn.get("boxes") or []) + (s5.get("boxes") or []), sweep=sn.get("sweep") or s5.get("sweep") or 0,
                          swl=sn.get("swl"), swh=sn.get("swh"), snap=sn)


# ---------------- Kraken (cross-check: price and who's buying on a second exchange) ----------------
def kr_trades(c):
    s = S[c]; j = get("https://api.kraken.com/0/public/Trades", pair=COINS[c]["kr"], since=s["kr_last"])
    res = j.get("result") or {}; s["kr_last"] = res.get("last", s["kr_last"])
    for k, v in res.items():
        if k == "last": continue
        for x in v: s["kr"].append((float(x[2]), float(x[0]), float(x[1]), 1 if x[3] == "b" else -1))


# ---------------- Kalshi ----------------
def k_market(c):
    s = S[c]; m = s["mk"]
    if m and m["t1"] - time.time() > 2 and time.time() - m["t"] < 60: return
    ms = get(f"{KALSHI}/markets", series_ticker=COINS[c]["k"], status="open", limit=5).get("markets") or []
    ms = [x for x in ms if x.get("floor_strike") is not None and ts_of(x["close_time"]) > time.time() + 1]
    if not ms: return
    x = min(ms, key=lambda x: x["close_time"])
    if not m or m["tk"] != x["ticker"]: s["ktr"].clear()
    s["mk"] = dict(tk=x["ticker"], strike=float(x["floor_strike"]), t1=ts_of(x["close_time"]), t0=ts_of(x.get("open_time")) or ts_of(x["close_time"]) - 900, t=time.time())


def k_book(c):
    m = S[c]["mk"]
    if not m: return
    j = get(f"{KALSHI}/markets/{m['tk']}/orderbook", depth=10); ob = j.get("orderbook_fp") or j.get("orderbook") or {}
    def lv(k):
        if ob.get(f"{k}_dollars"): return [(float(p), float(q)) for p, q in ob[f"{k}_dollars"]]
        return [(float(p) / 100, float(q)) for p, q in (ob.get(k) or [])]
    y, n = sorted(lv("yes"), reverse=True), sorted(lv("no"), reverse=True)
    S[c]["kbook"] = dict(t=time.time(), yb=y[0][0] if y else None, ya=round(1 - n[0][0], 4) if n else None,
                         yes=y[:6], no=n[:6], yq=sum(q for _, q in y[:5]), nq=sum(q for _, q in n[:5]))


def k_trades(c):
    m = S[c]["mk"]
    if not m: return
    j = get(f"{KALSHI}/markets/trades", ticker=m["tk"], limit=100); s = S[c]; have = {t[3] for t in s["ktr"]}
    for x in reversed(j.get("trades") or []):
        if x.get("trade_id") in have: continue
        yp = float(x.get("yes_price_dollars") or (x.get("yes_price") or 0) / 100); q = float(x.get("count_fp") or x.get("count") or 0)
        s["ktr"].append((ts_of(x.get("created_time")), x.get("taker_side"), q * (yp if x.get("taker_side") == "yes" else 1 - yp), x.get("trade_id"), yp))


# ---------------- the bot's real calls (your ntfy topic) ----------------
LINE = re.compile(r"^(⭐|🔒|🔐|🚨|👀|🙈|🚫)\S*\s*(BTC|ETH|SOL|XRP|DOGE)\b(.*)$")


def ntfy_stream(topic):
    while True:
        try:
            with H.get(f"https://ntfy.sh/{topic}/json", params={"since": "30m"}, stream=True, timeout=90) as r:
                BOT["ok"] = r.status_code == 200
                for raw in r.iter_lines():
                    if not raw: continue
                    m = json.loads(raw)
                    if m.get("event") != "message": continue
                    t = float(m.get("time", time.time())); title = m.get("title") or ""
                    BOT["feed"].appendleft(dict(t=t, title=title[:140]))
                    for ln in (m.get("message") or "").splitlines():
                        g = LINE.match(ln.strip())
                        if not g: continue
                        em, c, rest = g.groups()
                        side = "UP" if re.search(r"\bUP\b|↑UP", rest) and not re.search(r"\bDOWN\b|↓DOWN", rest) else "DOWN" if re.search(r"\bDOWN\b|↓DOWN", rest) else None
                        if em == "🚨": side = "UP" if "flipped UP" in rest else "DOWN" if "flipped DOWN" in rest else side
                        kind = {"⭐": "CALL", "🔒": "HOLDING", "🔐": "LOCK", "🚨": "FLIPPED", "👀": "in play", "🙈": "skip", "🚫": "no call"}[em]
                        prev = BOT["last"].get(c)
                        if prev and prev["kind"] in ("CALL", "HOLDING", "LOCK", "FLIPPED") and kind in ("in play", "skip", "no call") and t - prev["t"] < 900 \
                                and int(prev["t"] // 900) == int(t // 900): continue        # a sheet line doesn't erase a live call
                        BOT["last"][c] = dict(t=t, kind=kind, side=side, line=(em + " " + c + rest)[:220])
        except Exception as e: BOT["ok"] = False; BOT["err"] = str(e)[:120]; time.sleep(5)


# ---------------- reads (same math as the bot) ----------------
Phi = lambda x: 0.5 * (1 + math.erf(x / math.sqrt(2)))


def flow(tr, now, sec):
    b = sum(q * p for t, p, q, sd in tr if now - t <= sec and sd > 0); s_ = sum(q * p for t, p, q, sd in tr if now - t <= sec and sd < 0)
    bq = sum(q for t, p, q, sd in tr if now - t <= sec and sd > 0); sq = sum(q for t, p, q, sd in tr if now - t <= sec and sd < 0)
    return dict(buy_usd=b, sell_usd=s_, buy=bq, sell=sq, share=b / (b + s_) if b + s_ else None, n=sum(1 for t, *_ in tr if now - t <= sec))


def state(c):
    s = S[c]; now = time.time(); m = s["mk"]; px = s["px"]; out = dict(coin=c, now=now, px=px, err=s["err"])
    d = s["candles"]
    if d is not None and len(d) > 40:
        lr = np.diff(np.log(d.c.to_numpy(float)[-31:])); sv = max(float(np.std(lr, ddof=1)), 1e-5)    # bot: 30 one-min returns
    else: sv = None
    out["sv"] = sv
    if m:
        tl = (m["t1"] - now) / 60; out.update(tk=m["tk"], strike=m["strike"], t1=m["t1"], t0=m["t0"], tl=tl)
        if px:
            out["dist"] = px - m["strike"]
            if sv:
                z = math.log(px / m["strike"]) / (sv * math.sqrt(max(tl - 0.5, 0.25))); out["z"] = z; out["p_fair"] = Phi(z)
                out["sigma_usd"] = px * sv * math.sqrt(max(tl - 0.5, 0.25))
        avg = [p for t, p in s["ticks"] if t >= m["t1"] - 60]
        if tl <= 1.2 and avg: out["avg60"] = float(np.mean(avg))
    kb = s["kbook"]
    if kb and now - kb["t"] < 10: out["kbook"] = kb
    if kb and kb.get("yb") is not None and kb.get("ya") is not None: out["kmid"] = (kb["yb"] + kb["ya"]) / 2
    # 🔐 lock rule, live
    if "z" in out and kb and kb.get("ya") is not None:
        up = out["z"] > 0; ask = kb["ya"] if up else 1 - kb["yb"]
        ok_t = LOCK_TL[0] <= out["tl"] <= LOCK_TL[1]; ok_z = abs(out["z"]) >= LOCK_Z; ok_p = LOCK_LO <= ask <= LOCK_HI
        out["lock"] = dict(side="UP" if up else "DOWN", ask=ask, z=abs(out["z"]), met=ok_t and ok_z and ok_p)
        out["lock"]["checks"] = dict(z=ok_z, time=ok_t, price=ok_p)
    # 🎯 close projection (same features + fitted numbers as the bot)
    try:
        if d is not None and m and px and sv:
            f = T.proj_feats(d, now, m["t1"] - 900)
            if f:
                ch = s["chart"] or {}; bx = s["boxes"] or {}
                f["tr4"] = {"bullish": 1.0, "bearish": -1.0}.get((ch.get("4h") or {}).get("trend"), 0.0)
                f["tr1"] = {"bullish": 1.0, "bearish": -1.0}.get((ch.get("1h") or {}).get("trend"), 0.0)
                hc = max((m["t1"] - now) / f["g"], 0.5); sh = f["sv"] * math.sqrt(hc); w = 2 * sh * px; bb = bx.get("boxes") or []
                f["boxb"] = float(sum(1 for b in bb if b[1] > 0 and px - w <= b[3] <= px) - sum(1 for b in bb if b[1] < 0 and px <= b[2] <= px + w))
                f["sweep"] = float(bx.get("sweep") or 0); sn = bx.get("snap") or {}
                ls, lr_ = T.tline(sn.get("lows"), now), T.tline(sn.get("highs"), now)
                f["lsup"] = float(np.sign(ls[1])) if ls else 0.0; f["lres"] = float(np.sign(lr_[1])) if lr_ else 0.0
                mu, s_ = 0.0, float(PROJ.get("sA", 1.0))
                if PROJ.get("use_drift"):
                    zz = [(f.get(k, 0.0) - a) / (b or 1) for k, a, b in zip(PROJ["feats"], PROJ["mean"], PROJ["std"])]
                    mu = float(PROJ.get("b0", 0) + np.dot(zz, PROJ["beta"])); s_ = float(PROJ.get("sB", s_))
                q80 = float(PROJ.get("q80", 1.2816 * s_))
                pj = dict(mid=px * math.exp(mu * sh), lo80=px * math.exp((mu - q80) * sh), hi80=px * math.exp((mu + q80) * sh), mu=mu,
                          p_up=Phi((math.log(px / m["strike"]) / sh + mu) / s_))
                if PROJ.get("blend") and "kmid" in out:
                    km = min(max(out["kmid"], .01), .99); bl = PROJ["blend"]
                    pj["p_up"] = 1 / (1 + math.exp(-(bl[0] + bl[1] * math.log(km / (1 - km)) + bl[2] * mu / s_)))
                out["proj"] = pj
    except Exception as e: out["err"] = f"proj: {e}"
    # trade flow (Coinbase taker side), Kraken, Kalshi
    tr = list(s["trades"]); out["flow1"], out["flow5"] = flow(tr, now, 60), flow(tr, now, 300)
    if m: out["flow_win"] = flow([t for t in tr if t[0] >= m["t0"]], now, 900)
    out["bars"] = [dict(b=sum(q for t, p, q, sd in tr if sd > 0 and k <= (now - t) // 60 < k + 1), s=sum(q for t, p, q, sd in tr if sd < 0 and k <= (now - t) // 60 < k + 1))
                   for k in range(14, -1, -1)]
    out["big"] = [dict(t=t, px=p, q=q, usd=p * q, side="BUY" if sd > 0 else "SELL") for t, p, q, sd in tr[-3000:] if p * q >= BIG_USD and now - t < 900][-12:][::-1]
    kr = list(s["kr"]); out["kraken"] = dict(px=kr[-1][1] if kr else None, **flow(kr, now, 300))
    kt = [x for x in s["ktr"] if now - x[0] <= 180]; yu = sum(x[2] for x in kt if x[1] == "yes"); nu = sum(x[2] for x in kt if x[1] == "no")
    out["kflow"] = dict(yes_usd=yu, no_usd=nu, share_up=yu / (yu + nu) if yu + nu else None, n=len(kt))
    if s["book"] and now - s["book"]["t"] < 10: out["book"] = s["book"]
    ch = s["chart"] or {}; out["chart"] = {k: v for k, v in ch.items() if k in ("4h", "1h")}
    bx = s["boxes"] or {}
    if bx: out["levels"] = dict(swl=bx.get("swl"), swh=bx.get("swh"), sweep=bx.get("sweep"),
                                 boxes=[dict(kind=b[0], dir=b[1], lo=b[2], hi=b[3], tf=b[4]) for b in (bx.get("boxes") or []) if px and abs((b[2] + b[3]) / 2 / px - 1) < 0.01][-10:])
    # the bot's call and whether the live data still agrees with it
    bc = BOT["last"].get(c)
    if bc and m and bc["t"] >= m["t0"] - 5: out["bot"] = bc
    sides = [x for x in ((out.get("bot") or {}).get("side"),) if x]
    if sides and "p_fair" in out:
        sd = sides[0]; p_side = out["p_fair"] if sd == "UP" else 1 - out["p_fair"]
        k_side = (out["kmid"] if sd == "UP" else 1 - out["kmid"]) if "kmid" in out else None
        fl = out["flow1"]["share"]; fl_side = (fl if sd == "UP" else 1 - fl) if fl is not None else None
        warn = []
        if p_side < 0.5: warn.append(f"price is now on the {('DOWN' if sd == 'UP' else 'UP')} side of the target")
        if k_side is not None and k_side < 0.5: warn.append(f"Kalshi now prices {sd} at {k_side * 100:.0f}¢")
        if fl_side is not None and fl_side < 0.35 and out["flow1"]["n"] > 20: warn.append(f"last minute {100 - fl_side * 100:.0f}% of Coinbase volume went against {sd}")
        out["consistency"] = dict(side=sd, p_side=p_side, k_side=k_side, flow_side=fl_side, warn=warn)
    return out


def candles_json(c):
    s = S[c]; d = s["candles"]
    if d is None: return []
    d = d.tail(120); return [dict(time=int(t), open=o, high=h, low=l, close=cl, value=float(v) if v == v else 0.0)
                            for t, o, h, l, cl, v in zip(d.ts, d.o, d.h, d.l, d.c, d.v if "v" in d else [0] * len(d))]


class Handler(BaseHTTPRequestHandler):
    def log_message(self, *a): pass
    def send(self, body, ctype="application/json", code=200):
        b = body.encode() if isinstance(body, str) else body
        self.send_response(code); self.send_header("Content-Type", ctype); self.send_header("Cache-Control", "no-store")
        self.send_header("Content-Length", str(len(b))); self.end_headers(); self.wfile.write(b)
    def do_GET(self):
        u = urlparse(self.path); q = parse_qs(u.query); c = (q.get("coin") or ["BTC"])[0].upper()
        c = c if c in COINS else "BTC"
        try:
            if u.path in ("/", "/index.html"): return self.send(open(os.path.join(os.path.dirname(__file__), "index.html"), "rb").read(), "text/html; charset=utf-8")
            if u.path == "/api/state":
                st = state(c); st["coins"] = {k: dict(px=S[k]["px"], z=state_z(k), bot=(BOT["last"].get(k) or {}).get("kind")) for k in COINS}
                st["feed"] = list(BOT["feed"])[:15]; st["bot_ok"] = BOT["ok"]; st["bot_on"] = bool(TOPICS)
                return self.send(json.dumps(st, default=float))
            if u.path == "/api/candles": return self.send(json.dumps(candles_json(c)))
            return self.send("not found", "text/plain", 404)
        except Exception as e: return self.send(json.dumps(dict(error=str(e), tb=traceback.format_exc()[-800:])), code=500)


def state_z(c):
    s = S[c]; m = s["mk"]; d = s["candles"]
    if not (m and s["px"] and d is not None and len(d) > 40): return None
    sv = max(float(np.std(np.diff(np.log(d.c.to_numpy(float)[-31:])), ddof=1)), 1e-5)
    return math.log(s["px"] / m["strike"]) / (sv * math.sqrt(max((m["t1"] - time.time()) / 60 - 0.5, 0.25)))


TOPICS = [t.strip() for t in os.getenv("NTFY_TOPICS", "").split(",") if t.strip()]


def start():
    threading.Thread(target=cb_stream, daemon=True).start()
    for c in COINS:
        loop(cb_ticker, 2, c); loop(cb_book, 2, c); loop(cb_trades, 2, c); loop(cb_candles, 15, c)
        loop(kr_trades, 5, c); loop(k_market, 5, c); loop(k_book, 2, c); loop(k_trades, 4, c)
    for t in TOPICS: threading.Thread(target=ntfy_stream, args=(t,), daemon=True).start()


if __name__ == "__main__":
    port = int(os.getenv("PORT", 8090)); start()
    print(f"Kalshi live dashboard: http://localhost:{port}  (read-only, public data){'  · bot calls from ntfy' if TOPICS else '  · set NTFY_TOPICS to show the bot calls'}", flush=True)
    ThreadingHTTPServer(("127.0.0.1", port), Handler).serve_forever()
