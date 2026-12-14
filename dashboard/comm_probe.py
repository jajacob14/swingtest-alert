"""CI probe: Pyth (Kalshi's commodity settlement source) live + 1-min history, vs Kalshi strikes."""
import time, json, requests
from datetime import datetime
H = requests.Session(); H.headers["User-Agent"] = "kalshi-live-dashboard probe"
K = "https://api.elections.kalshi.com/trade-api/v2"
SYM = {"WTI": "Commodities.Index.PYTHOIL/USD", "BRENT": "Commodities.Index.BRENT/USD", "NATGAS": "Commodities.Index.NATGAS/USD",
       "GOLD": "Metal.Index.1OZGOLD/USD", "SILVER": "Metal.Index.SILVER/USD", "COPPER": "Commodities.Index.CU/USD",
       "PLATINUM": "Metal.XPT/USD", "PALLADIUM": "Metal.XPD/USD"}
ts = lambda s: datetime.fromisoformat(s.replace("Z", "+00:00")).timestamp()
now = time.time()
for q, at in (("OIL", "commodities"), ("BRENT", "commodities"), ("NATGAS", "commodities"), ("CU", "commodities"), ("GOLD", "metal"), ("SILVER", "metal"), ("XPT", "metal"), ("XPD", "metal")):
    try:
        r = H.get("https://hermes.pyth.network/v2/price_feeds", params=dict(query=q, asset_type=at), timeout=10); j = r.json()
        print("FEEDS", q, r.status_code, [(x["id"][:66], x["attributes"].get("symbol"), x["attributes"].get("generic_symbol")) for x in j][:8])
    except Exception as e: print("FEEDS", q, "ERR", e)
ids = {}
for c, sym in SYM.items():
    try:
        r = H.get("https://hermes.pyth.network/v2/price_feeds", params=dict(query=sym.split(".")[-1].split("/")[0]), timeout=10).json()
        hit = [x for x in r if x["attributes"].get("symbol") == sym]
        if hit: ids[c] = hit[0]["id"]
        print("ID", c, sym, ids.get(c))
    except Exception as e: print("ID", c, "ERR", e)
if ids:
    r = H.get("https://hermes.pyth.network/v2/updates/price/latest", params=[("ids[]", i) for i in ids.values()] + [("parsed", "true")], timeout=10); j = r.json()
    rev = {v.replace("0x", ""): k for k, v in ids.items()}
    for p in j.get("parsed") or []:
        pr = p["price"]; px = int(pr["price"]) * 10 ** pr["expo"]
        print("LIVE", rev.get(p["id"].replace("0x", "")), px, "conf", int(pr["conf"]) * 10 ** pr["expo"], "age", now - pr["publish_time"])
    print("SSE url ok?", H.get("https://hermes.pyth.network/v2/updates/price/stream", params=[("ids[]", list(ids.values())[0]), ("parsed", "true")], stream=True, timeout=10).status_code)
for c, sym in SYM.items():
    try:
        r = H.get("https://benchmarks.pyth.network/v1/shims/tradingview/history", params=dict(symbol=sym, resolution="1", **{"from": int(now - 3600), "to": int(now)}), timeout=15); j = r.json()
        t = j.get("t") or []; print("HIST1m", c, r.status_code, j.get("s"), len(t), "last age", now - t[-1] if t else None, "last c", (j.get("c") or [None])[-1])
        ms = H.get(f"{K}/markets", params=dict(series_ticker=f"KX{c}15M", status="settled", limit=4), timeout=10).json().get("markets") or []
        cm = dict(zip(t, j.get("c") or []))
        for m in ms[:3]:
            t1 = int(ts(m["close_time"])); t0 = t1 - 900
            print(f"   {m['ticker']} strike {m['floor_strike']} exp {m.get('expiration_value')} | pyth c@t0-60 {cm.get(t0 - 60)} c@t0 {cm.get(t0)} | c@t1-60 {cm.get(t1 - 60)} c@t1 {cm.get(t1)}")
        r = H.get("https://benchmarks.pyth.network/v1/shims/tradingview/history", params=dict(symbol=sym, resolution="60", **{"from": int(now - 60 * 86400), "to": int(now)}), timeout=15).json()
        print("   HIST1h bars", len(r.get("t") or []), r.get("s"))
    except Exception as e: print("HIST", c, "ERR", e)
    time.sleep(0.3)
print("PROBE DONE")
