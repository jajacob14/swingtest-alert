# Kalshi crypto 15-min model report
Trained 2026-11-29 01:55 ET

Model = Kalshi's own price + what it misses (quote changes, spread, volume, order flow, big-money flow, time left, session, market).
**Weeks** = trained on the older 70% of the last 3 weeks, tested on the newest 30%. **Months** = trained on the 3 weeks, tested on older months it never saw. Edge bets buy at the ask + fee when the model beats it by 4+ pts (≤70¢), held to settlement.
Order-flow coverage: 0% of rows · commodity whale events on file: 114388

| Market | Weeks test | Months test | Proven |
|---|---|---|---|
| DOGE | 598 windows · right 72% vs Kalshi 72% · logloss 0.5389 vs 0.5398 · edge bets 35: won 43%, ROI -23% | 1617 windows · right 76% vs Kalshi 76% · logloss 0.4774 vs 0.4795 · edge bets 7: won 86%, ROI +54% | — |
| XRP | 598 windows · right 72% vs Kalshi 72% · logloss 0.534 vs 0.5334 · edge bets 22: won 36%, ROI -29% | 1618 windows · right 76% vs Kalshi 76% · logloss 0.4882 vs 0.4881 | — |
| ETH | 597 windows · right 73% vs Kalshi 74% · logloss 0.5224 vs 0.5218 · edge bets 25: won 56%, ROI +6% | 1622 windows · right 76% vs Kalshi 76% · logloss 0.4918 vs 0.4904 · edge bets 1: won 100%, ROI +70% | — |
| BTC | 597 windows · right 73% vs Kalshi 73% · logloss 0.531 vs 0.5285 · edge bets 41: won 46%, ROI -16% | 1621 windows · right 74% vs Kalshi 74% · logloss 0.5199 vs 0.5214 · edge bets 20: won 70%, ROI +19% | — |
| SOL | 598 windows · right 75% vs Kalshi 75% · logloss 0.5089 vs 0.5098 · edge bets 19: won 63%, ROI +17% | 1622 windows · right 76% vs Kalshi 76% · logloss 0.4902 vs 0.4901 | — |
| NEAR | 597 windows · right 75% vs Kalshi 75% · logloss 0.5019 vs 0.5021 · edge bets 26: won 62%, ROI +14% | 1619 windows · right 75% vs Kalshi 75% · logloss 0.5016 vs 0.5032 · edge bets 6: won 83%, ROI +49% | — |
| HYPE | 598 windows · right 74% vs Kalshi 73% · logloss 0.5177 vs 0.5192 · edge bets 19: won 47%, ROI -13% | 1619 windows · right 75% vs Kalshi 75% · logloss 0.5021 vs 0.5038 · edge bets 5: won 80%, ROI +41% | — |
| BNB | 598 windows · right 73% vs Kalshi 73% · logloss 0.5281 vs 0.5284 · edge bets 41: won 61%, ROI +11% | 1616 windows · right 76% vs Kalshi 76% · logloss 0.4877 vs 0.4899 · edge bets 31: won 68%, ROI +23% | ✅ |
| ZEC | 597 windows · right 75% vs Kalshi 75% · logloss 0.5 vs 0.4985 · edge bets 21: won 52%, ROI -6% | 1465 windows · right 76% vs Kalshi 75% · logloss 0.4988 vs 0.5 | — |

**All weeks:** 5378 windows · right 74% vs Kalshi 74% · logloss 0.5204 vs 0.5202 · edge bets 249: won 52%, ROI -5%

**All months:** 14419 windows · right 76% vs Kalshi 75% · logloss 0.4954 vs 0.4963 · edge bets 70: won 73%, ROI +29%

| Month | Result |
|---|---|
| 2026-09 | 822 windows · right 76% vs Kalshi 76% · logloss 0.4799 vs 0.4813 · edge bets 2: won 100%, ROI +87% |
| 2026-10 | 8744 windows · right 76% vs Kalshi 75% · logloss 0.4947 vs 0.4954 · edge bets 35: won 74%, ROI +30% |
| 2026-11 | 4853 windows · right 75% vs Kalshi 75% · logloss 0.4992 vs 0.5005 · edge bets 33: won 70%, ROI +24% |

Strongest signals: `sgap` +0.067, `tleft` -0.035, `sr1` +0.032, `s_US` -0.030, `dmid5` +0.030

## Cheap-spike alerts
Contracts at 20¢ or less, 2-13 min left. Buy at the ask + fee, sell at 2x (at least +10¢) if the bid gets there before the close, otherwise hold to settlement. Alert when expected profit ≥ 3¢ per contract.

| Market | Weeks test | Months test | Proven |
|---|---|---|---|
| DOGE | setups 2,262, target reached normally 25% | setups 7,252, target reached normally 21% | — |
| XRP | setups 2,479, target reached normally 25% | setups 7,160, target reached normally 21% | — |
| ETH | setups 2,336, target reached normally 22% | setups 6,696, target reached normally 22% | — |
| BTC | setups 2,261, target reached normally 23% | setups 6,436, target reached normally 21% | — |
| SOL | setups 2,424, target reached normally 23% | setups 6,941, target reached normally 22% | — |
| NEAR | setups 2,451, target reached normally 24% | setups 6,934, target reached normally 22% | — |
| HYPE | setups 2,291, target reached normally 21% | setups 6,903, target reached normally 23% | — |
| BNB | setups 2,332, target reached normally 24% | setups 6,772, target reached normally 21% | — |
| ZEC | setups 2,465, target reached normally 20% | setups 6,470, target reached normally 21% | — |

**All weeks:** setups 21,301, target reached normally 23%

**All months:** setups 61,564, target reached normally 22%

## Wave alerts (buy near the low, cash out before the close)
Either side at 12-60¢ with 4-13 min left. Buy at the ask + fee, sell when the bid is 12¢ higher, otherwise hold to settlement. Alert when expected profit ≥ 3¢.

| Market | Weeks test | Months test | Proven |
|---|---|---|---|
| DOGE | setups 6,260, target reached normally 59% | setups 15,201, target reached normally 55% | — |
| XRP | setups 5,900, target reached normally 59% | setups 15,340, target reached normally 55% | — |
| ETH | setups 6,097, target reached normally 57% | setups 15,842, target reached normally 56% | — |
| BTC | setups 6,289, target reached normally 58% | setups 16,517, target reached normally 57% | — |
| SOL | setups 6,013, target reached normally 56% | setups 15,481, target reached normally 56% | — |
| NEAR | setups 5,900, target reached normally 57% | setups 15,426, target reached normally 56% | — |
| HYPE | setups 6,091, target reached normally 57% | setups 15,282, target reached normally 56% | — |
| BNB | setups 6,053, target reached normally 60% | setups 15,346, target reached normally 55% | — |
| ZEC | setups 5,786, target reached normally 56% | setups 13,676, target reached normally 56% | — |
