# Kalshi 15-min live dashboard

A live screen for the crypto 15-minute markets (BTC, ETH, SOL, XRP, DOGE). It runs on your own computer and shows public data only. It uses no Kalshi account or keys and cannot trade.

## Run it (Mac)

```bash
git clone https://github.com/jajacob14/swingtest-alert.git && cd swingtest-alert
pip3 install -r requirements.txt
python3 dashboard/live.py
```

Then open http://localhost:8090.

To show the bot's real calls next to the live data, start it with your crypto ntfy topic (the same one your phone subscribes to):

```bash
NTFY_TOPICS=your-crypto-topic python3 dashboard/live.py
```

## What it shows (refresh rate)

- **Verdict:** spot vs the target, distance in σ, the chance UP from price + volatility, Kalshi's price, the 🎯 projection, the last-60-second average in the final minute, and the 🔐 lock rule with each of its 3 checks. It uses the same math and settings as the bot.
- **Chart:** 1-min candles with the target line, the 🎯 80% range, 📦 gap/block boxes and swing levels (every 15 s). Below the bot's call, the chance UP over the current window: price + volatility, Kalshi and 🎯, one point per second.
- **The bot's call vs live data:** the latest ⭐/🔒/🔐/🚨 line from your ntfy channel for this window, with a ⚠ box when price, Kalshi or last-minute buying has turned against it.
- **Kalshi book** and Kalshi trades in the last 3 min (every 2–4 s).
- **Coinbase book**, binned into price steps (every 2 s): walls, which side is heavier near the price, and 🚩 walls pulled before price got to them without trading.
- **Who's buying:** Coinbase taker buys vs sells over 1 min, 5 min and since the window opened, plus a 15-minute bar strip; big trades of $10K+ (`BIG_USD=` to change); and a Kraken cross-check.
- **📈 4h / 1h trend** from closed candles, swing levels and sweeps.
