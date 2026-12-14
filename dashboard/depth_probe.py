"""CI probe: Binance public data archive (futures order-book depth snapshots) + live depth endpoints reachability."""
import io, zipfile, requests, pandas as pd
day = "2026-12-12"
for sym in ("BTCUSDT", "ETHUSDT", "SOLUSDT", "XRPUSDT", "DOGEUSDT", "BNBUSDT", "HYPEUSDT", "ZECUSDT", "NEARUSDT"):
    u = f"https://data.binance.vision/data/futures/um/daily/bookDepth/{sym}/{sym}-bookDepth-{day}.zip"
    r = requests.get(u, timeout=30)
    if r.status_code != 200: print(sym, "bookDepth", r.status_code); continue
    z = zipfile.ZipFile(io.BytesIO(r.content)); d = pd.read_csv(z.open(z.namelist()[0]))
    ts = pd.to_datetime(d.iloc[:, 0]); print(sym, "rows", len(d), "cols", list(d.columns), "levels", sorted(d.percentage.unique().tolist()) if "percentage" in d else "",
                                       "snapshots", ts.nunique(), "median gap s", ts.drop_duplicates().diff().dt.total_seconds().median())
    if sym == "BTCUSDT": print(d.head(12).to_string())
for sym in ("BTCUSDT",):
    u = f"https://data.binance.vision/data/futures/um/daily/bookTicker/{sym}/{sym}-bookTicker-{day}.zip"
    r = requests.head(u, timeout=20); print("bookTicker", r.status_code, r.headers.get("Content-Length"))
    u = f"https://data.binance.vision/data/futures/um/daily/bookDepth/{sym}/{sym}-bookDepth-2026-09-15.zip"; print("3 months back", requests.head(u, timeout=20).status_code)
for u in ("https://fapi.binance.com/fapi/v1/depth?symbol=BTCUSDT&limit=5", "https://api.binance.com/api/v3/depth?symbol=BTCUSDT&limit=5",
          "https://api.binance.us/api/v3/depth?symbol=BTCUSDT&limit=5", "https://api.exchange.coinbase.com/products/BTC-USD/book?level=2"):
    try: r = requests.get(u, timeout=15); print("live", u.split("/")[2], r.status_code, len(r.content))
    except Exception as e: print("live", u.split("/")[2], "ERR", e)
print("DEPTH PROBE DONE")
