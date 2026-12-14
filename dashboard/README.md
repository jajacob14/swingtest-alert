# Kalshi 15-min live dashboard

A live screen for all 9 of Kalshi's 15-minute crypto markets: BTC, ETH, SOL, XRP, DOGE, BNB, HYPE, ZEC and NEAR. It runs on your own computer and shows public data only. It uses no Kalshi account or keys and cannot trade.

## Set up once on a Windows PC (Dell)

1. Install Python from https://www.python.org/downloads/ and tick **"Add python.exe to PATH"** in the installer.
2. On https://github.com/jajacob14/swingtest-alert, click **Code → Download ZIP**, then unzip it (for example to your Desktop).

## Start it

Open the unzipped folder, go into `dashboard` and double-click **`start_dashboard.bat`**.
- The first run installs a few Python packages, which takes about a minute.
- The page then opens in your browser at http://localhost:8090.
- Keep the black window open while you use the page; closing it stops the dashboard.

**On the iPad:** the black window prints an address such as `http://192.168.1.23:8090`. Open it in Safari on the iPad while both devices are on the same home Wi-Fi. If Windows asks about the firewall, click **Allow** for Private networks.

**The bot's calls:** the first time, type your crypto ntfy topic into the "bot's call" box on the page. It is saved on the Dell only, in `dashboard/ntfy_topic.txt`.

To update later, download the ZIP again and replace the folder (your saved topic file isn't in the ZIP, so type it once more).

## What it shows

- **Tabs for all 9 markets:** how far each is above ▲ or below ▼ its target, in $ and %, its distance in σ, Kalshi's UP price, and the bot's live call (⭐ 🔒 🔐 🚨 with ↑/↓).
- **Verdict:** spot vs the target, distance in σ, the chance UP from price + volatility, Kalshi's price, the 🎯 projection, the last-60-second average in the final minute, and the 🔐 lock rule with its 3 checks. It uses the bot's own math and settings.
- **The bot's call vs live data:** the bot's current call for the window, with a ⚠ box when price, Kalshi, buying or the 🎯 projection has turned against it. Below it, a line chart of the chance UP over the window, one point a second.
- **⏱ LAG:** when Kalshi still prices DOWN 10¢ or more under the bot's own model % (from your ntfy pushes, compared with Kalshi's live ask). Tested over 6 days, DOWN lags won 60–64% at about 51¢, +13% to +18% per $, in both halves for both bots. UP lags and lags measured from price alone lost money in tests, so they're shown as information only.
- **Chart:** 1-min candles with the target line, the 🎯 80% range, 📦 gap/block boxes and swing levels.
- **Kalshi book** and Kalshi trades over the last 3 minutes.
- **Coinbase book** in price steps, showing walls, which side is heavier near the price, and 🚩 walls pulled as price got close without trading there.
- **Who's buying:** Coinbase taker buys vs sells (1 min, 5 min, the window so far, and a per-minute strip), big trades (set per coin), and a Kraken cross-check.
- **📈 4h / 1h trend** from closed candles, swing levels and sweeps.

The coin on screen refreshes every 2 seconds. The other tabs refresh every 5–60 seconds, which keeps the feeds within their rate limits.
