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
ids = {"WTI": "67784f72e95ac01337edb7d7bd5bbd1c03669101b7068a620df228ed4e52ef14", "BRENT": "f33ce961935076ef4dc98be75cf2126046eac1bffdcd7a0fa05ccf18b746fda6",
       "NATGAS": "45f95717fbe158e896415d1cea33814d73e54169022a8f7bcbb815ebef92f71c", "GOLD": "7fd2c87083dd8fd5af2486a43f40b8e444acd77fda4e96263a53421cd079c387",
       "SILVER": "6afca47e1c79ecd0d2844327efb463478417a9d498dfb0915ce5e88ae6d952d3", "COPPER": "b2b238aeb6ef5a722c5cf278595bf40434e174cac4f88c8ad5b6f5009b548c59",
       "PLATINUM": "398e4bbc7cbf89d6648c21e08019d878967677753b3096799595c78f805a34e5", "PALLADIUM": "80367e9664197f37d89a07a804dffd2101c479c7c4e8490501bc9d9e1e7f9021"}
rev = {v: k for k, v in ids.items()}
for url, prm in (("https://hermes.pyth.network/v2/updates/price/latest", [("ids[]", i) for i in ids.values()] + [("parsed", "true"), ("encoding", "hex")]),
                 ("https://hermes.pyth.network/v2/updates/price/latest", [("ids[]", "0x" + i) for i in ids.values()]),
                 ("https://hermes.pyth.network/api/latest_price_feeds", [("ids[]", i) for i in ids.values()])):
    try:
        r = H.get(url, params=prm, timeout=10); print("LATEST", url[-30:], r.status_code, r.text[:200].replace("\n", " "))
        j = r.json(); L = j.get("parsed") if isinstance(j, dict) else j
        for p in L or []:
            pr = p["price"]; px = int(pr["price"]) * 10 ** pr["expo"]
            print("   LIVE", rev.get(p["id"].replace("0x", "")), px, "conf", int(pr["conf"]) * 10 ** pr["expo"], "age", round(now - pr["publish_time"], 1))
        break
    except Exception as e: print("   ERR", e)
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
