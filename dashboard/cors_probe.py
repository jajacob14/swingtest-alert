"""Which public feeds a phone browser page can read directly (CORS), and which coins each venue lists. CI only."""
import requests, json
O = {"Origin": "https://jajacob14.github.io"}
K = "https://api.elections.kalshi.com/trade-api/v2"; CB = "https://api.exchange.coinbase.com"
coins = ["BTC", "ETH", "SOL", "XRP", "DOGE", "NEAR", "HYPE", "BNB", "ZEC"]
def probe(name, url, **p):
    try:
        r = requests.get(url, params=p, headers=O, timeout=10)
        print(f"{name:28} {r.status_code} ACAO={r.headers.get('access-control-allow-origin')!r} len={len(r.content)}")
        return r
    except Exception as e: print(f"{name:28} ERR {e}")
probe("coinbase ticker", f"{CB}/products/BTC-USD/ticker"); probe("coinbase book L2", f"{CB}/products/BTC-USD/book", level=2)
probe("coinbase trades", f"{CB}/products/BTC-USD/trades", limit=100); probe("coinbase candles", f"{CB}/products/BTC-USD/candles", granularity=60)
probe("kraken trades", "https://api.kraken.com/0/public/Trades", pair="XBTUSD"); probe("kraken ticker", "https://api.kraken.com/0/public/Ticker", pair="XBTUSD")
r = probe("kalshi markets", f"{K}/markets", series_ticker="KXBTC15M", status="open", limit=2)
tk = ((r.json().get("markets") or [{}])[0].get("ticker")) if r is not None and r.ok else None
if tk: probe("kalshi orderbook", f"{K}/markets/{tk}/orderbook", depth=5); probe("kalshi trades", f"{K}/markets/trades", ticker=tk, limit=5)
probe("ntfy json poll", "https://ntfy.sh/kalshi-dash-probe-x/json", poll=1)
probe("binance (alt) ticker", "https://api.binance.us/api/v3/ticker/price", symbol="BTCUSD")
print()
for c in coins:
    a = requests.get(f"{CB}/products/{c}-USD/ticker", timeout=10)
    k = requests.get(f"{K}/markets", params=dict(series_ticker=f"KX{c}15M", status="open", limit=1), timeout=10).json().get("markets") or []
    kr = requests.get("https://api.kraken.com/0/public/Ticker", params=dict(pair=f"{'XBT' if c == 'BTC' else 'XDG' if c == 'DOGE' else c}USD"), timeout=10).json()
    print(f"{c:5} coinbase {a.status_code} {a.json().get('price') if a.ok else ''} | kalshi {k[0]['ticker'] if k else '-'} strike {k[0].get('floor_strike') if k else ''}"
          f" | kraken {'ok ' + list(kr['result'])[0] if kr.get('result') else kr.get('error')}")
print("PROBE DONE")
