# Kalshi crypto 15-min model report
Trained 2026-12-10 00:38 ET

Model = Kalshi's own price + what it misses (quote changes, spread, volume, order flow, big-money flow, time left, session, market).
**Weeks** = trained on the older 70% of the last 3 weeks, tested on the newest 30%. **Months** = trained on the 3 weeks, tested on older months it never saw. Edge bets buy at the ask + fee when the model beats it by 4+ pts (≤70¢), held to settlement.
Order-flow coverage: 0% of rows · commodity whale events on file: 400927

| Market | Weeks test | Months test | Proven |
|---|---|---|---|
| DOGE | 598 windows · right 73% vs Kalshi 73% · logloss 0.5215 vs 0.5211 · edge bets 3: won 33%, ROI -38% | 2660 windows · right 76% vs Kalshi 76% · logloss 0.4923 vs 0.4917 | — |
| XRP | 597 windows · right 71% vs Kalshi 71% · logloss 0.5385 vs 0.5378 · edge bets 4: won 100%, ROI +84% | 2661 windows · right 76% vs Kalshi 76% · logloss 0.4958 vs 0.4959 | — |
| ETH | 597 windows · right 76% vs Kalshi 76% · logloss 0.4924 vs 0.4905 · edge bets 5: won 60%, ROI +11% | 2664 windows · right 75% vs Kalshi 76% · logloss 0.4972 vs 0.4971 | — |
| BTC | 598 windows · right 73% vs Kalshi 73% · logloss 0.5204 vs 0.521 · edge bets 5: won 80%, ROI +38% | 2664 windows · right 74% vs Kalshi 74% · logloss 0.5108 vs 0.5111 | — |
| SOL | 598 windows · right 73% vs Kalshi 73% · logloss 0.5298 vs 0.5294 · edge bets 2: won 0%, ROI -100% | 2665 windows · right 75% vs Kalshi 75% · logloss 0.4982 vs 0.4983 | — |
| NEAR | 597 windows · right 74% vs Kalshi 74% · logloss 0.5047 vs 0.5038 · edge bets 3: won 33%, ROI -40% | 2662 windows · right 75% vs Kalshi 75% · logloss 0.4999 vs 0.5006 | — |
| HYPE | 598 windows · right 74% vs Kalshi 74% · logloss 0.5137 vs 0.5107 · edge bets 2: won 0%, ROI -100% | 2661 windows · right 75% vs Kalshi 75% · logloss 0.5094 vs 0.5092 | — |
| BNB | 598 windows · right 75% vs Kalshi 76% · logloss 0.5018 vs 0.499 · edge bets 4: won 50%, ROI -9% | 2659 windows · right 75% vs Kalshi 75% · logloss 0.5003 vs 0.5002 | — |
| ZEC | 598 windows · right 74% vs Kalshi 74% · logloss 0.51 vs 0.5084 · edge bets 3: won 0%, ROI -100% | 2508 windows · right 74% vs Kalshi 74% · logloss 0.5113 vs 0.5116 | — |

**All weeks:** 5379 windows · right 74% vs Kalshi 74% · logloss 0.5148 vs 0.5136 · edge bets 31: won 48%, ROI -11%

**All months:** 23804 windows · right 75% vs Kalshi 75% · logloss 0.5016 vs 0.5017

| Month | Result |
|---|---|
| 2026-09 | 822 windows · right 76% vs Kalshi 76% · logloss 0.4801 vs 0.4813 |
| 2026-10 | 8744 windows · right 76% vs Kalshi 75% · logloss 0.4952 vs 0.4954 |
| 2026-11 | 14238 windows · right 75% vs Kalshi 75% · logloss 0.5069 vs 0.5068 |

Strongest signals: `tleft` -0.037, `s_US` -0.020, `s_ASIA` +0.018, `sgap` +0.018, `dmid5` +0.017

## Cheap-spike alerts
Contracts at 20¢ or less, 2-13 min left. Buy at the ask + fee, sell at 2x (at least +10¢) if the bid gets there before the close, otherwise hold to settlement. Alert when expected profit ≥ 3¢ per contract.

| Market | Weeks test | Months test | Proven |
|---|---|---|---|
| DOGE | setups 2,220, target reached normally 20% | setups 11,797, target reached normally 22% | — |
| XRP | setups 2,120, target reached normally 21% | setups 11,634, target reached normally 22% | — |
| ETH | setups 2,191, target reached normally 20% | setups 11,032, target reached normally 24% | — |
| BTC | setups 2,149, target reached normally 20% | setups 10,816, target reached normally 22% | — |
| SOL | setups 2,147, target reached normally 21% | setups 11,381, target reached normally 22% | — |
| NEAR | setups 2,324, target reached normally 21% | setups 11,407, target reached normally 22% | — |
| HYPE | setups 2,177, target reached normally 19% | setups 11,279, target reached normally 24% | — |
| BNB | setups 2,194, target reached normally 21% | setups 11,077, target reached normally 21% | — |
| ZEC | setups 2,407, target reached normally 19% | setups 10,815, target reached normally 22% | — |

**All weeks:** setups 19,929, target reached normally 20%

**All months:** setups 101,238, target reached normally 22%

## Wave alerts (buy near the low, cash out before the close)
Either side at 12-60¢ with 4-13 min left. Buy at the ask + fee, sell when the bid is 12¢ higher, otherwise hold to settlement. Alert when expected profit ≥ 3¢.

| Market | Weeks test | Months test | Proven |
|---|---|---|---|
| DOGE | setups 6,091, target reached normally 58% | setups 24,862, target reached normally 55% | — |
| XRP | setups 6,060, target reached normally 58% | setups 24,896, target reached normally 55% | — |
| ETH | setups 5,927, target reached normally 55% | setups 25,614, target reached normally 56% | — |
| BTC | setups 6,160, target reached normally 56% | setups 26,479, target reached normally 56% | — |
| SOL | setups 6,074, target reached normally 57% | setups 25,316, target reached normally 56% | — |
| NEAR | setups 5,958, target reached normally 57% | setups 25,187, target reached normally 56% | — |
| HYPE | setups 6,057, target reached normally 55% | setups 25,123, target reached normally 56% | — |
| BNB | setups 5,916, target reached normally 56% | setups 25,194, target reached normally 55% | — |
| ZEC | setups 5,760, target reached normally 56% | setups 23,644, target reached normally 56% | — |
