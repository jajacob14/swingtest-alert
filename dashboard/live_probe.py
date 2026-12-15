"""CI probe: which live feeds give every market real trades (buy/sell side) and 1-min candles."""
import json, time, requests, threading
H = requests.Session(); H.headers["User-Agent"] = "kalshi-live-dashboard probe"
now = time.time()
# 1) Coinbase 'matches' websocket for all 9 coins: every trade with size and side, no key
try:
    import websocket
    P = ["BTC-USD", "ETH-USD", "SOL-USD", "XRP-USD", "DOGE-USD", "BNB-USD", "HYPE-USD", "ZEC-USD", "NEAR-USD"]
    ws = websocket.create_connection("wss://ws-feed.exchange.coinbase.com", timeout=15)
    ws.send(json.dumps({"type": "subscribe", "product_ids": P, "channels": ["matches", "heartbeat"]}))
    cnt = {}; t0 = time.time(); first = None
    while time.time() - t0 < 20:
        m = json.loads(ws.recv())
        if m.get("type") in ("match", "last_match"): cnt[m["product_id"]] = cnt.get(m["product_id"], 0) + 1; first = first or m
        elif m.get("type") in ("error", "subscriptions"): print("CB", m.get("type"), str(m)[:300])
    print("CB matches in 20 s:", cnt); print("CB sample", json.dumps(first)[:300])
except Exception as e: print("CB ERR", e)
# 2) Hyperliquid: builder-deployed commodity perps (trade.xyz etc.)
try:
    d = H.post("https://api.hyperliquid.xyz/info", json={"type": "perpDexs"}, timeout=15).json()
    print("HL dexs", [x.get("name") if isinstance(x, dict) else x for x in d][:20])
    for dx in [x.get("name") for x in d if isinstance(x, dict)]:
        mm = H.post("https://api.hyperliquid.xyz/info", json={"type": "metaAndAssetCtxs", "dex": dx}, timeout=15).json()
        names = [u["name"] for u in mm[0]["universe"]]; ctx = mm[1]
        hits = [(n, c.get("markPx"), c.get("dayNtlVlm")) for n, c in zip(names, ctx) if any(k in n.upper() for k in ("GOLD", "XAU", "SILVER", "XAG", "CL", "OIL", "WTI", "BRENT", "NATGAS", "NG", "COPPER", "HG", "PLAT", "XPT", "PALL", "XPD"))]
        print("HL", dx, len(names), hits[:20])
except Exception as e: print("HL ERR", e)
for coin in ("xyz:GOLD", "xyz:SILVER", "xyz:CL", "xyz:BRENTOIL", "xyz:NATGAS", "xyz:COPPER", "xyz:PLATINUM", "xyz:PALLADIUM"):
    try:
        c = H.post("https://api.hyperliquid.xyz/info", json={"type": "candleSnapshot", "req": {"coin": coin, "interval": "1m", "startTime": int((now - 900) * 1000), "endTime": int(now * 1000)}}, timeout=15).json()
        tr = H.post("https://api.hyperliquid.xyz/info", json={"type": "recentTrades", "coin": coin}, timeout=15).json()
        print("HL", coin, "candles", len(c) if isinstance(c, list) else c, (c[-1] if isinstance(c, list) and c else None), "| trades", len(tr) if isinstance(tr, list) else str(tr)[:100],
              "last trade age", round(now - tr[0]["time"] / 1000, 1) if isinstance(tr, list) and tr else None)
    except Exception as e: print("HL", coin, "ERR", e)
# 3) Kalshi strikes vs Hyperliquid to see the basis (last settled windows)
K = "https://api.elections.kalshi.com/trade-api/v2"
for k, coin in (("GOLD", "xyz:GOLD"), ("SILVER", "xyz:SILVER"), ("WTI", "xyz:CL")):
    try:
        ms = H.get(f"{K}/markets", params=dict(series_ticker=f"KX{k}15M", status="open", limit=2), timeout=10).json().get("markets") or []
        mid = H.post("https://api.hyperliquid.xyz/info", json={"type": "allMids", "dex": "xyz"}, timeout=15).json()
        print("BASIS", k, [m.get("floor_strike") for m in ms], "HL mid", mid.get(coin) if isinstance(mid, dict) else mid)
    except Exception as e: print("BASIS", k, "ERR", e)
# 4) Pyth benchmarks 1-min history (free?) — how fresh
try:
    r = H.get("https://benchmarks.pyth.network/v1/shims/tradingview/history", params=dict(symbol="Metal.XAU/USD", resolution="1", **{"from": int(now - 1800), "to": int(now)}), timeout=15)
    j = r.json(); t = j.get("t") or []; print("PYTH bench", r.status_code, j.get("s"), len(t), "last age", now - t[-1] if t else None)
except Exception as e: print("PYTH ERR", e)
print("PROBE DONE")
