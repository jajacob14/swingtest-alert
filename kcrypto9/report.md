# Kalshi crypto 15-min model report
Trained 2026-11-30 23:55 ET

Model = Kalshi's own price + what it misses (quote changes, spread, volume, order flow, big-money flow, time left, session, market).
**Weeks** = trained on the older 70% of the last 3 weeks, tested on the newest 30%. **Months** = trained on the 3 weeks, tested on older months it never saw. Edge bets buy at the ask + fee when the model beats it by 4+ pts (≤70¢), held to settlement.
Order-flow coverage: 0% of rows · commodity whale events on file: 160822

| Market | Weeks test | Months test | Proven |
|---|---|---|---|
| DOGE | 598 windows · right 73% vs Kalshi 73% · logloss 0.5244 vs 0.5253 · edge bets 45: won 42%, ROI -25% | 1801 windows · right 76% vs Kalshi 76% · logloss 0.4799 vs 0.4816 · edge bets 14: won 71%, ROI +34% | — |
| XRP | 598 windows · right 73% vs Kalshi 73% · logloss 0.5172 vs 0.5147 · edge bets 36: won 50%, ROI -5% | 1802 windows · right 76% vs Kalshi 76% · logloss 0.4942 vs 0.494 · edge bets 3: won 100%, ROI +76% | — |
| ETH | 598 windows · right 74% vs Kalshi 74% · logloss 0.5115 vs 0.5109 · edge bets 32: won 56%, ROI +6% | 1805 windows · right 76% vs Kalshi 76% · logloss 0.4928 vs 0.4918 · edge bets 1: won 100%, ROI +96% | — |
| BTC | 597 windows · right 72% vs Kalshi 73% · logloss 0.524 vs 0.5202 · edge bets 81: won 48%, ROI -12% | 1805 windows · right 74% vs Kalshi 74% · logloss 0.5134 vs 0.515 · edge bets 45: won 64%, ROI +13% | — |
| SOL | 598 windows · right 74% vs Kalshi 74% · logloss 0.5135 vs 0.5138 · edge bets 32: won 62%, ROI +10% | 1806 windows · right 76% vs Kalshi 76% · logloss 0.497 vs 0.4969 · edge bets 3: won 67%, ROI +27% | — |
| NEAR | 598 windows · right 74% vs Kalshi 74% · logloss 0.5137 vs 0.5143 · edge bets 39: won 59%, ROI +7% | 1803 windows · right 75% vs Kalshi 75% · logloss 0.5005 vs 0.5019 · edge bets 9: won 78%, ROI +32% | — |
| HYPE | 597 windows · right 74% vs Kalshi 74% · logloss 0.5183 vs 0.5178 · edge bets 26: won 62%, ROI +13% | 1802 windows · right 75% vs Kalshi 75% · logloss 0.4995 vs 0.5015 · edge bets 4: won 100%, ROI +70% | — |
| BNB | 598 windows · right 73% vs Kalshi 73% · logloss 0.5194 vs 0.5185 · edge bets 64: won 61%, ROI +12% | 1800 windows · right 76% vs Kalshi 76% · logloss 0.4913 vs 0.4927 · edge bets 37: won 57%, ROI +5% | — |
| ZEC | 597 windows · right 76% vs Kalshi 76% · logloss 0.4877 vs 0.4859 · edge bets 30: won 60%, ROI +1% | 1649 windows · right 75% vs Kalshi 75% · logloss 0.5033 vs 0.504 · edge bets 1: won 0%, ROI -100% | — |

**All weeks:** 5379 windows · right 74% vs Kalshi 74% · logloss 0.5145 vs 0.5136 · edge bets 385: won 55%, ROI -1%

**All months:** 16073 windows · right 76% vs Kalshi 75% · logloss 0.4969 vs 0.4977 · edge bets 117: won 66%, ROI +18%

| Month | Result |
|---|---|
| 2026-09 | 822 windows · right 76% vs Kalshi 76% · logloss 0.4795 vs 0.4813 · edge bets 5: won 60%, ROI +22% |
| 2026-10 | 8744 windows · right 76% vs Kalshi 75% · logloss 0.4947 vs 0.4954 · edge bets 54: won 65%, ROI +17% |
| 2026-11 | 6507 windows · right 75% vs Kalshi 75% · logloss 0.502 vs 0.5029 · edge bets 58: won 67%, ROI +20% |

Strongest signals: `sgap` +0.070, `s_US` -0.041, `dmid5` +0.037, `tleft` -0.034, `sr1` +0.028

## Cheap-spike alerts
Contracts at 20¢ or less, 2-13 min left. Buy at the ask + fee, sell at 2x (at least +10¢) if the bid gets there before the close, otherwise hold to settlement. Alert when expected profit ≥ 3¢ per contract.

| Market | Weeks test | Months test | Proven |
|---|---|---|---|
| DOGE | setups 2,309, target reached normally 22% | setups 8,084, target reached normally 21% | — |
| XRP | setups 2,471, target reached normally 24% | setups 7,963, target reached normally 21% | — |
| ETH | setups 2,239, target reached normally 21% | setups 7,487, target reached normally 22% | — |
| BTC | setups 2,263, target reached normally 21% | setups 7,235, target reached normally 21% | — |
| SOL | setups 2,420, target reached normally 23% | setups 7,718, target reached normally 22% | — |
| NEAR | setups 2,454, target reached normally 25% | setups 7,724, target reached normally 22% | — |
| HYPE | setups 2,250, target reached normally 20% | setups 7,715, target reached normally 23% | — |
| BNB | setups 2,313, target reached normally 22% | setups 7,513, target reached normally 21% | — |
| ZEC | setups 2,441, target reached normally 20% | setups 7,235, target reached normally 21% | — |

**All weeks:** setups 21,160, target reached normally 22%

**All months:** setups 68,674, target reached normally 22%

## Wave alerts (buy near the low, cash out before the close)
Either side at 12-60¢ with 4-13 min left. Buy at the ask + fee, sell when the bid is 12¢ higher, otherwise hold to settlement. Alert when expected profit ≥ 3¢.

| Market | Weeks test | Months test | Proven |
|---|---|---|---|
| DOGE | setups 6,151, target reached normally 58% | setups 16,906, target reached normally 55% | — |
| XRP | setups 5,784, target reached normally 59% | setups 16,970, target reached normally 55% | — |
| ETH | setups 6,040, target reached normally 57% | setups 17,571, target reached normally 56% | — |
| BTC | setups 6,311, target reached normally 57% | setups 18,197, target reached normally 56% | — |
| SOL | setups 5,911, target reached normally 56% | setups 17,170, target reached normally 56% | — |
| NEAR | setups 5,884, target reached normally 59% | setups 17,160, target reached normally 56% | — |
| HYPE | setups 6,061, target reached normally 57% | setups 16,986, target reached normally 56% | — |
| BNB | setups 6,046, target reached normally 59% | setups 17,067, target reached normally 55% | — |
| ZEC | setups 5,787, target reached normally 56% | setups 15,445, target reached normally 56% | — |
