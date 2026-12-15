# Kalshi crypto 15-min model report
Trained 2026-12-15 13:54 ET

Model = Kalshi's own price + what it misses (quote changes, spread, volume, order flow, big-money flow, time left, session, market).
**Weeks** = trained on the older 70% of the last 3 weeks, tested on the newest 30%. **Months** = trained on the 3 weeks, tested on older months it never saw. Edge bets buy at the ask + fee when the model beats it by 4+ pts (≤70¢), held to settlement.
Order-flow coverage: 0% of rows · commodity whale events on file: 540892

| Market | Weeks test | Months test | Proven |
|---|---|---|---|
| DOGE | 598 windows · right 72% vs Kalshi 72% · logloss 0.5446 vs 0.5431 · edge bets 7: won 43%, ROI -30% | 3185 windows · right 76% vs Kalshi 76% · logloss 0.4946 vs 0.4933 | — |
| XRP | 597 windows · right 72% vs Kalshi 72% · logloss 0.5266 vs 0.5255 · edge bets 3: won 33%, ROI -46% | 3186 windows · right 76% vs Kalshi 76% · logloss 0.4982 vs 0.4981 | — |
| ETH | 597 windows · right 76% vs Kalshi 76% · logloss 0.4937 vs 0.4946 · edge bets 1: won 0%, ROI -100% | 3189 windows · right 75% vs Kalshi 75% · logloss 0.501 vs 0.5006 | — |
| BTC | 598 windows · right 76% vs Kalshi 75% · logloss 0.5049 vs 0.5041 · edge bets 5: won 100%, ROI +70% | 3189 windows · right 74% vs Kalshi 74% · logloss 0.5135 vs 0.5113 · edge bets 8: won 38%, ROI -27% | — |
| SOL | 598 windows · right 72% vs Kalshi 73% · logloss 0.5381 vs 0.5361 | 3190 windows · right 75% vs Kalshi 75% · logloss 0.4978 vs 0.4975 | — |
| NEAR | 598 windows · right 72% vs Kalshi 72% · logloss 0.5285 vs 0.5274 · edge bets 1: won 100%, ROI +96% | 3187 windows · right 75% vs Kalshi 75% · logloss 0.499 vs 0.4989 | — |
| HYPE | 597 windows · right 74% vs Kalshi 75% · logloss 0.5047 vs 0.5012 · edge bets 4: won 100%, ROI +91% | 3186 windows · right 74% vs Kalshi 74% · logloss 0.5127 vs 0.5119 | — |
| BNB | 598 windows · right 75% vs Kalshi 75% · logloss 0.5043 vs 0.5028 · edge bets 2: won 50%, ROI -7% | 3184 windows · right 75% vs Kalshi 75% · logloss 0.4988 vs 0.498 · edge bets 2: won 100%, ROI +84% | — |
| ZEC | 598 windows · right 77% vs Kalshi 77% · logloss 0.4742 vs 0.4756 | 3033 windows · right 74% vs Kalshi 74% · logloss 0.5093 vs 0.5093 | — |

**All weeks:** 5379 windows · right 74% vs Kalshi 74% · logloss 0.5134 vs 0.5124 · edge bets 23: won 65%, ROI +13%

**All months:** 28529 windows · right 75% vs Kalshi 75% · logloss 0.5028 vs 0.5021 · edge bets 10: won 50%, ROI -4%

| Month | Result |
|---|---|
| 2026-09 | 822 windows · right 76% vs Kalshi 76% · logloss 0.4804 vs 0.4813 |
| 2026-10 | 8744 windows · right 76% vs Kalshi 75% · logloss 0.4959 vs 0.4954 · edge bets 4: won 50%, ROI -8% |
| 2026-11 | 18963 windows · right 75% vs Kalshi 75% · logloss 0.5069 vs 0.5061 · edge bets 6: won 50%, ROI -0% |

Strongest signals: `svz` -0.026, `s_US` -0.025, `tleft` -0.023, `s_ASIA` +0.022, `sok` -0.012

## Cheap-spike alerts
Contracts at 20¢ or less, 2-13 min left. Buy at the ask + fee, sell at 2x (at least +10¢) if the bid gets there before the close, otherwise hold to settlement. Alert when expected profit ≥ 3¢ per contract.

| Market | Weeks test | Months test | Proven |
|---|---|---|---|
| DOGE | setups 2,176, target reached normally 24% | setups 13,891, target reached normally 22% | — |
| XRP | setups 2,200, target reached normally 24% | setups 13,837, target reached normally 22% | — |
| ETH | setups 2,240, target reached normally 22% | setups 13,139, target reached normally 24% | — |
| BTC | setups 2,146, target reached normally 22% | setups 12,918, target reached normally 22% | — |
| SOL | setups 2,248, target reached normally 25% | setups 13,510, target reached normally 22% | — |
| NEAR | setups 2,122, target reached normally 22% | setups 13,610, target reached normally 22% | — |
| HYPE | setups 2,341, target reached normally 22% | setups 13,385, target reached normally 24% | — |
| BNB | setups 2,307, target reached normally 24% | setups 13,254, target reached normally 21% | — |
| ZEC | setups 2,407, target reached normally 21% | setups 12,856, target reached normally 22% | — |

**All weeks:** setups 20,187, target reached normally 23%

**All months:** setups 120,400, target reached normally 22%

## Wave alerts (buy near the low, cash out before the close)
Either side at 12-60¢ with 4-13 min left. Buy at the ask + fee, sell when the bid is 12¢ higher, otherwise hold to settlement. Alert when expected profit ≥ 3¢.

| Market | Weeks test | Months test | Proven |
|---|---|---|---|
| DOGE | setups 6,234, target reached normally 58% | setups 30,063, target reached normally 56% | — |
| XRP | setups 6,308, target reached normally 59% | setups 29,913, target reached normally 55% | — |
| ETH | setups 5,974, target reached normally 55% | setups 30,903, target reached normally 56% | — |
| BTC | setups 6,310, target reached normally 57% | setups 31,705, target reached normally 57% | — |
| SOL | setups 6,206, target reached normally 59% | setups 30,534, target reached normally 56% | — |
| NEAR | setups 6,179, target reached normally 58% | setups 30,285, target reached normally 56% | — |
| HYPE | setups 6,004, target reached normally 56% | setups 30,283, target reached normally 57% | — |
| BNB | setups 5,975, target reached normally 56% | setups 30,200, target reached normally 55% | — |
| ZEC | setups 5,764, target reached normally 55% | setups 28,886, target reached normally 56% | — |
