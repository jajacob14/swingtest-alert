"""CI probe: what Kalshi's 'settled' market list says for the newest BTC windows (status, result, settlement value),
polled for ~6 min across a window close, to see whether a just-closed window shows up with an empty result."""
import time, requests
K = "https://api.elections.kalshi.com/trade-api/v2"
seen = {}
end = time.time() + float(__import__("os").getenv("PROBE_S", 600))
while time.time() < end:
    for st in ("settled", "closed"):
        ms = requests.get(f"{K}/markets", params=dict(series_ticker="KXBTC15M", status=st, limit=4), timeout=10).json().get("markets") or []
        for m in ms:
            k = (m["ticker"], st, m.get("status"), m.get("result"), m.get("expiration_value"))
            if k not in seen:
                seen[k] = time.strftime("%H:%M:%S", time.gmtime())
                print(seen[k], "filter", st, "|", m["ticker"], "status", m.get("status"), "result", repr(m.get("result")),
                      "value", m.get("expiration_value"), "strike", m.get("floor_strike"), "close", m.get("close_time"), flush=True)
    time.sleep(4)
print("SETTLE PROBE DONE")
