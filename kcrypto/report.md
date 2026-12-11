# Kalshi crypto 15-min model report
Trained 2026-12-11 11:09 ET

Model = Kalshi's own price + what it misses (quote changes, spread, volume, order flow, big-money flow, time left, session, market).
**Weeks** = trained on the older 70% of the last 3 weeks, tested on the newest 30%. **Months** = trained on the 3 weeks, tested on older months it never saw. Edge bets buy at the ask + fee when the model beats it by 4+ pts (≤70¢), held to settlement.
Order-flow coverage: 0% of rows · commodity whale events on file: 777871

| Market | Weeks test | Months test | Proven |
|---|---|---|---|
| DOGE | 597 windows · right 72% vs Kalshi 72% · logloss 0.536 vs 0.5358 · edge bets 1: won 100%, ROI +52% | 4664 windows · right 76% vs Kalshi 76% · logloss 0.4891 vs 0.4883 | — |
| XRP | 598 windows · right 68% vs Kalshi 68% · logloss 0.5706 vs 0.5692 · edge bets 2: won 100%, ROI +87% | 4665 windows · right 76% vs Kalshi 76% · logloss 0.4943 vs 0.4942 | — |
| ETH | 597 windows · right 74% vs Kalshi 74% · logloss 0.5199 vs 0.5188 · edge bets 2: won 0%, ROI -100% | 4664 windows · right 76% vs Kalshi 76% · logloss 0.4911 vs 0.4914 | — |
| BTC | 598 windows · right 72% vs Kalshi 72% · logloss 0.5378 vs 0.5354 · edge bets 14: won 36%, ROI -36% | 4669 windows · right 74% vs Kalshi 74% · logloss 0.5071 vs 0.5065 | — |
| SOL | 598 windows · right 71% vs Kalshi 71% · logloss 0.5589 vs 0.5565 · edge bets 2: won 50%, ROI -12% | 4667 windows · right 75% vs Kalshi 75% · logloss 0.4959 vs 0.4955 | — |

**All weeks:** 2988 windows · right 72% vs Kalshi 72% · logloss 0.5447 vs 0.5432 · edge bets 21: won 43%, ROI -24%

**All months:** 23329 windows · right 75% vs Kalshi 75% · logloss 0.4956 vs 0.4952

| Month | Result |
|---|---|
| 2026-09 | 4475 windows · right 77% vs Kalshi 77% · logloss 0.4721 vs 0.4717 |
| 2026-10 | 9530 windows · right 75% vs Kalshi 75% · logloss 0.4971 vs 0.4969 |
| 2026-11 | 9324 windows · right 75% vs Kalshi 75% · logloss 0.5055 vs 0.5053 |

Strongest signals: `dmid5` +0.030, `s_US` -0.028, `ext` +0.025, `tleft` -0.021, `s_ASIA` +0.019

## Cheap-spike alerts
Contracts at 20¢ or less, 2-13 min left. Buy at the ask + fee, sell at 2x (at least +10¢) if the bid gets there before the close, otherwise hold to settlement. Alert when expected profit ≥ 3¢ per contract.

| Market | Weeks test | Months test | Proven |
|---|---|---|---|
| DOGE | setups 2,190, target reached normally 22% | setups 20,235, target reached normally 21% | — |
| XRP | setups 2,074, target reached normally 24% | setups 20,124, target reached normally 22% | — |
| ETH | setups 2,137, target reached normally 23% | setups 19,491, target reached normally 22% | — |
| BTC | setups 2,104, target reached normally 24% | setups 18,871, target reached normally 21% | — |
| SOL | setups 2,163, target reached normally 24% | setups 19,872, target reached normally 22% | — |

**All weeks:** setups 10,668, target reached normally 23%

**All months:** setups 98,593, target reached normally 22%

## Wave alerts (buy near the low, cash out before the close)
Either side at 12-60¢ with 4-13 min left. Buy at the ask + fee, sell when the bid is 12¢ higher, otherwise hold to settlement. Alert when expected profit ≥ 3¢.

| Market | Weeks test | Months test | Proven |
|---|---|---|---|
| DOGE | setups 6,222, target reached normally 58% | setups 44,138, target reached normally 56% | — |
| XRP | setups 6,306, target reached normally 60% | setups 44,298, target reached normally 56% | — |
| ETH | setups 6,047, target reached normally 57% | setups 44,961, target reached normally 56% | — |
| BTC | setups 6,310, target reached normally 57% | setups 47,321, target reached normally 56% | — |
| SOL | setups 6,147, target reached normally 58% | setups 44,514, target reached normally 56% | — |
