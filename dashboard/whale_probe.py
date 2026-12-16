"""CI probe: how often would a spot/perp 'whale' alert fire? One order ≈ same-side fills within 1 s (not chained).
Pulls the latest Coinbase trades (several pages) per coin and recent Hyperliquid trades per commodity perp."""
import time, requests
H = requests.Session(); H.headers["User-Agent"] = "whale-probe/1.0"
COIN = {"BTC": 10000, "ETH": 10000, "SOL": 5000, "BNB": 5000, "XRP": 5000, "DOGE": 2500, "HYPE": 2500, "ZEC": 2500, "NEAR": 1000}
HL = {"GOLD": ("xyz:GOLD", 20000), "SILVER": ("xyz:SILVER", 20000), "WTI": ("xyz:CL", 20000), "BRENT": ("xyz:BRENTOIL", 20000), "COPPER": ("xyz:COPPER", 5000),
      "NATGAS": ("xyz:NATGAS", 10000), "PALLADIUM": ("xyz:PALLADIUM", 2000), "PLATINUM": ("xyz:PLATINUM", 3000)}
iso = lambda s: time.mktime(time.strptime(s[:19], "%Y-%m-%dT%H:%M:%S")) - time.timezone + (float("0" + s[19:].split("Z")[0].split("+")[0]) if s[19:20] == "." else 0)


def groups(tr):
    out, cur = [], None
    for t, usd, sd in sorted(tr):
        if cur and cur[2] == sd and t - cur[0] <= 1.0: cur[1] += usd; continue
        if cur: out.append(cur)
        cur = [t, usd, sd]
    if cur: out.append(cur)
    return out


def report(name, tr, big):
    if len(tr) < 50: print(f"{name:10s} too few trades ({len(tr)})"); return
    span = (max(t for t, _, _ in tr) - min(t for t, _, _ in tr)) / 3600; G = groups(tr)
    s = f"{name:10s} {len(tr):6d} trades over {span * 60:5.0f} min · biggest 1-s order ${max(g[1] for g in G):,.0f}"
    for k in (5, 10, 20, 50):
        n = sum(g[1] >= big * k for g in G); s += f" | ≥${big * k / 1000:,.0f}K: {n / max(span, 1e-6):6.1f}/h"
    print(s, flush=True)


for c, big in COIN.items():
    tr, after = [], None
    for _ in range(10):
        try:
            r = H.get(f"https://api.exchange.coinbase.com/products/{c}-USD/trades", params=dict(limit=1000, **({"after": after} if after else {})), timeout=15)
            j = r.json(); after = r.headers.get("cb-after")
        except Exception as e: print(c, e); break
        if not isinstance(j, list) or not j: break
        tr += [(iso(x["time"]), float(x["price"]) * float(x["size"]), 1 if x["side"] == "sell" else -1) for x in j]   # Coinbase 'side' = maker side
        if not after: break
        time.sleep(0.3)
    report(c, tr, big)
for c, (sym, big) in HL.items():
    try: j = H.post("https://api.hyperliquid.xyz/info", json={"type": "recentTrades", "coin": sym}, timeout=15).json()
    except Exception as e: print(c, e); continue
    tr = [(x["time"] / 1000, float(x["px"]) * float(x["sz"]), 1 if x["side"] == "B" else -1) for x in j or []]
    report(c, tr, big)
print("WHALE PROBE DONE")
