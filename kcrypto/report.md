# Kalshi crypto 15-min model report
Trained 2026-12-05 13:05 ET

Model = Kalshi's own price + what it misses (quote changes, spread, volume, order flow, big-money flow, time left, session, market).
**Weeks** = trained on the older 70% of the last 3 weeks, tested on the newest 30%. **Months** = trained on the 3 weeks, tested on older months it never saw. Edge bets buy at the ask + fee when the model beats it by 4+ pts (≤70¢), held to settlement.
Order-flow coverage: 0% of rows · commodity whale events on file: 622782

| Market | Weeks test | Months test | Proven |
|---|---|---|---|
| DOGE | 598 windows · right 72% vs Kalshi 72% · logloss 0.5296 vs 0.5292 | 4294 windows · right 76% vs Kalshi 76% · logloss 0.485 vs 0.4853 | — |
| XRP | 598 windows · right 73% vs Kalshi 73% · logloss 0.5108 vs 0.5092 · edge bets 1: won 100%, ROI +85% | 4293 windows · right 76% vs Kalshi 76% · logloss 0.4905 vs 0.4908 | — |
| ETH | 598 windows · right 74% vs Kalshi 75% · logloss 0.4961 vs 0.4924 · edge bets 10: won 30%, ROI -41% | 4294 windows · right 76% vs Kalshi 76% · logloss 0.4854 vs 0.4852 · edge bets 1: won 100%, ROI +45% | — |
| BTC | 598 windows · right 73% vs Kalshi 73% · logloss 0.5122 vs 0.512 · edge bets 1: won 0%, ROI -100% | 4298 windows · right 74% vs Kalshi 74% · logloss 0.5056 vs 0.5053 | — |
| SOL | 596 windows · right 74% vs Kalshi 74% · logloss 0.5124 vs 0.5118 · edge bets 2: won 100%, ROI +85% | 4296 windows · right 76% vs Kalshi 76% · logloss 0.4933 vs 0.4931 | — |

**All weeks:** 2988 windows · right 73% vs Kalshi 74% · logloss 0.5123 vs 0.511 · edge bets 14: won 43%, ROI -17%

**All months:** 21475 windows · right 76% vs Kalshi 76% · logloss 0.492 vs 0.492 · edge bets 1: won 100%, ROI +45%

| Month | Result |
|---|---|
| 2026-08 | 678 windows · right 77% vs Kalshi 77% · logloss 0.4792 vs 0.4781 |
| 2026-09 | 4743 windows · right 77% vs Kalshi 77% · logloss 0.472 vs 0.4719 |
| 2026-10 | 9530 windows · right 75% vs Kalshi 75% · logloss 0.4969 vs 0.4969 · edge bets 1: won 100%, ROI +45% |
| 2026-11 | 6524 windows · right 75% vs Kalshi 75% · logloss 0.5013 vs 0.5015 |

Strongest signals: `sgap` +0.041, `dmid5` +0.037, `tleft` -0.031, `s_US` -0.025, `kvol` -0.024

## Cheap-spike alerts
Contracts at 20¢ or less, 2-13 min left. Buy at the ask + fee, sell at 2x (at least +10¢) if the bid gets there before the close, otherwise hold to settlement. Alert when expected profit ≥ 3¢ per contract.

| Market | Weeks test | Months test | Proven |
|---|---|---|---|
| DOGE | setups 2,311, target reached normally 22% | setups 18,648, target reached normally 21% | — |
| XRP | setups 2,284, target reached normally 21% | setups 18,599, target reached normally 21% | — |
| ETH | setups 2,254, target reached normally 22% | setups 17,991, target reached normally 21% | — |
| BTC | setups 2,320, target reached normally 20% | setups 17,344, target reached normally 20% | — |
| SOL | setups 2,261, target reached normally 22% | setups 18,318, target reached normally 21% | — |

**All weeks:** setups 11,430, target reached normally 21%

**All months:** setups 90,900, target reached normally 21%

## Wave alerts (buy near the low, cash out before the close)
Either side at 12-60¢ with 4-13 min left. Buy at the ask + fee, sell when the bid is 12¢ higher, otherwise hold to settlement. Alert when expected profit ≥ 3¢.

| Market | Weeks test | Months test | Proven |
|---|---|---|---|
| DOGE | setups 5,925, target reached normally 57% | setups 40,753, target reached normally 56% | — |
| XRP | setups 5,822, target reached normally 56% | setups 41,062, target reached normally 56% | — |
| ETH | setups 5,862, target reached normally 56% | setups 41,553, target reached normally 55% | — |
| BTC | setups 5,953, target reached normally 57% | setups 43,814, target reached normally 56% | — |
| SOL | setups 5,878, target reached normally 56% | setups 41,009, target reached normally 56% | — |
