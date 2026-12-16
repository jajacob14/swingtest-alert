"""CI probe: TradingView's public technical-ratings scanner for every Dell market and timeframe."""
import json, requests
P = lambda *a: print(*a, flush=True)
TF = ("1", "5", "15", "60", "240")
COLS = ["close", "Recommend.All", "Recommend.MA", "Recommend.Other", "RSI"]
CAND = {
    "crypto": ["COINBASE:BTCUSD", "COINBASE:ETHUSD", "COINBASE:SOLUSD", "COINBASE:XRPUSD", "COINBASE:DOGEUSD", "BINANCE:BNBUSDT",
               "COINBASE:ZECUSD", "BINANCE:ZECUSDT", "COINBASE:NEARUSD", "BINANCE:NEARUSDT", "BYBIT:HYPEUSDT", "KUCOIN:HYPEUSDT", "BITGET:HYPEUSDT", "COINBASE:HYPEUSD"],
    "cfd": ["TVC:GOLD", "TVC:SILVER", "TVC:USOIL", "TVC:UKOIL", "TVC:PLATINUM", "TVC:PALLADIUM", "OANDA:XAUUSD", "OANDA:XAGUSD", "OANDA:XCUUSD", "OANDA:NATGASUSD", "OANDA:XPTUSD", "OANDA:XPDUSD"],
    "futures": ["COMEX:GC1!", "COMEX:SI1!", "NYMEX:CL1!", "ICEEUR:BRN1!", "NYMEX:BZ1!", "COMEX:HG1!", "NYMEX:NG1!", "NYMEX:PL1!", "NYMEX:PA1!"],
}
H = {"User-Agent": "Mozilla/5.0", "Content-Type": "application/json"}
for scr, tks in CAND.items():
    cols = [c + ("" if tf == "1D" else f"|{tf}") for tf in TF for c in COLS]
    try:
        r = requests.post(f"https://scanner.tradingview.com/{scr}/scan", headers=H, timeout=20,
                          data=json.dumps({"symbols": {"tickers": tks, "query": {"types": []}}, "columns": cols}))
        P(f"\n== {scr}: HTTP {r.status_code}")
        if r.status_code != 200: P(r.text[:300]); continue
        got = {d["s"]: d["d"] for d in r.json().get("data", [])}
        for t in tks:
            d = got.get(t)
            if not d: P(f"  {t:22s} MISSING"); continue
            row = []
            for i, tf in enumerate(TF):
                v = d[i * len(COLS):(i + 1) * len(COLS)]
                row.append(f"{tf}m: px {v[0]} all {v[1] if v[1] is None else round(v[1], 2)} ma {None if v[2] is None else round(v[2], 2)} osc {None if v[3] is None else round(v[3], 2)}")
            P(f"  {t:22s} " + " | ".join(row))
    except Exception as e: P(scr, "ERROR", e)
# global endpoint (one call for everything)?
try:
    r = requests.post("https://scanner.tradingview.com/global/scan", headers=H, timeout=20,
                      data=json.dumps({"symbols": {"tickers": ["COINBASE:BTCUSD", "TVC:GOLD", "COMEX:HG1!"], "query": {"types": []}}, "columns": ["close", "Recommend.All|5"]}))
    P("\n== global:", r.status_code, r.text[:300])
except Exception as e: P("global ERROR", e)
P("TV PROBE DONE")
