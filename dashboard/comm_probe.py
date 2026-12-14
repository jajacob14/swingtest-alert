"""CI probe: what the commodity page can use (Yahoo futures delay, Kalshi commodity strikes/rules/hours, Kraken PAXG)."""
import time, json, requests
from datetime import datetime
H = requests.Session(); H.headers["User-Agent"] = "Mozilla/5.0 (dashboard probe)"
K = "https://api.elections.kalshi.com/trade-api/v2"
YF = {"WTI": "CL=F", "BRENT": "BZ=F", "NATGAS": "NG=F", "GOLD": "GC=F", "SILVER": "SI=F", "COPPER": "HG=F", "PLATINUM": "PL=F", "PALLADIUM": "PA=F"}
ts = lambda s: datetime.fromisoformat(s.replace("Z", "+00:00")).timestamp()
now = time.time(); print("now", datetime.utcfromtimestamp(now))
for c, sym in YF.items():
    try:
        r = H.get(f"https://query1.finance.yahoo.com/v8/finance/chart/{sym}", params=dict(interval="1m", range="1d", includePrePost="true"), timeout=10)
        j = r.json()["chart"]["result"][0]; m = j["meta"]; t = j.get("timestamp") or []; q = j["indicators"]["quote"][0]
        last = [(a, b) for a, b in zip(t, q["close"]) if b is not None][-1]
        print(f"YF {c} {r.status_code} px {m.get('regularMarketPrice')} mkt_t_age {now - m.get('regularMarketTime', 0):.0f}s last1m age {now - last[0]:.0f}s close {last[1]} bars {len(t)} delayed {m.get('exchangeDataDelayedBy')} tz {m.get('exchangeTimezoneName')} keys {sorted(m)[:40]}")
    except Exception as e: print("YF", c, "ERR", e)
    try:
        r2 = H.get(f"https://query2.finance.yahoo.com/v7/finance/quote", params=dict(symbols=sym), timeout=10); print("  v7 quote", r2.status_code, r2.text[:150])
    except Exception as e: print("  v7 ERR", e)
    try:
        ms = H.get(f"{K}/markets", params=dict(series_ticker=f"KX{c}15M", status="open", limit=5), timeout=10).json().get("markets") or []
        for x in ms[:2]:
            print(f"  K {x['ticker']} strike {x.get('floor_strike')} close in {ts(x['close_time']) - now:.0f}s yb {x.get('yes_bid_dollars') or x.get('yes_bid')} ya {x.get('yes_ask_dollars') or x.get('yes_ask')} type {x.get('strike_type')}")
        if ms: print("  rules:", (ms[0].get("rules_primary") or "")[:400].replace("\n", " "))
        st = H.get(f"{K}/markets", params=dict(series_ticker=f"KX{c}15M", status="settled", limit=200), timeout=10).json().get("markets") or []
        cl = sorted(ts(x["close_time"]) for x in st)
        gaps = [(datetime.utcfromtimestamp(a).strftime("%a %H:%M"), (b - a) / 60) for a, b in zip(cl, cl[1:]) if b - a > 900]
        print(f"  settled {len(st)} span {(cl[-1] - cl[0]) / 3600 if cl else 0:.1f}h gaps(UTC start, min) {gaps[:6]}")
        if st: print("  sample settled", {k: st[0].get(k) for k in ("ticker", "floor_strike", "result", "expiration_value")})
        sr = H.get(f"{K}/series/KX{c}15M", timeout=10).json().get("series") or {}
        print("  series", sr.get("title"), "| src", json.dumps(sr.get("settlement_sources"))[:200])
    except Exception as e: print("  K ERR", e)
    time.sleep(0.3)
for p in ("PAXGUSD", "XAUTUSD"):
    try: j = H.get("https://api.kraken.com/0/public/Ticker", params=dict(pair=p), timeout=10).json(); print("KR", p, j.get("error"), {k: v.get("c") for k, v in (j.get("result") or {}).items()})
    except Exception as e: print("KR", p, "ERR", e)
try: print("CB PAXG", H.get("https://api.exchange.coinbase.com/products/PAXG-USD/ticker", timeout=10).text[:200])
except Exception as e: print("CB PAXG ERR", e)
print("PROBE DONE")
