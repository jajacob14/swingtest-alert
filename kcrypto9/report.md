# Kalshi crypto 15-min model report
Trained 2026-11-29 13:22 ET

Model = Kalshi's own price + what it misses (quote changes, spread, volume, order flow, big-money flow, time left, session, market).
**Weeks** = trained on the older 70% of the last 3 weeks, tested on the newest 30%. **Months** = trained on the 3 weeks, tested on older months it never saw. Edge bets buy at the ask + fee when the model beats it by 4+ pts (≤70¢), held to settlement.
Order-flow coverage: 0% of rows · commodity whale events on file: 124332

| Market | Weeks test | Months test | Proven |
|---|---|---|---|
| DOGE | 598 windows · right 73% vs Kalshi 73% · logloss 0.5315 vs 0.5325 · edge bets 39: won 33%, ROI -40% | 1663 windows · right 76% vs Kalshi 76% · logloss 0.479 vs 0.481 · edge bets 4: won 75%, ROI +29% | — |
| XRP | 598 windows · right 73% vs Kalshi 73% · logloss 0.5232 vs 0.5221 · edge bets 26: won 46%, ROI -14% | 1664 windows · right 76% vs Kalshi 76% · logloss 0.4909 vs 0.4911 | — |
| ETH | 597 windows · right 74% vs Kalshi 74% · logloss 0.5221 vs 0.5204 · edge bets 32: won 47%, ROI -11% | 1668 windows · right 76% vs Kalshi 76% · logloss 0.4937 vs 0.4926 · edge bets 1: won 100%, ROI +70% | — |
| BTC | 597 windows · right 73% vs Kalshi 74% · logloss 0.5268 vs 0.5231 · edge bets 46: won 46%, ROI -17% | 1667 windows · right 74% vs Kalshi 74% · logloss 0.5207 vs 0.5222 · edge bets 22: won 77%, ROI +30% | — |
| SOL | 598 windows · right 75% vs Kalshi 75% · logloss 0.5022 vs 0.5027 · edge bets 21: won 57%, ROI +4% | 1668 windows · right 76% vs Kalshi 76% · logloss 0.4928 vs 0.4927 | — |
| NEAR | 598 windows · right 76% vs Kalshi 76% · logloss 0.4925 vs 0.4923 · edge bets 24: won 58%, ROI +6% | 1665 windows · right 75% vs Kalshi 75% · logloss 0.5011 vs 0.5027 · edge bets 4: won 100%, ROI +71% | — |
| HYPE | 598 windows · right 74% vs Kalshi 74% · logloss 0.5133 vs 0.5137 · edge bets 20: won 55%, ROI +4% | 1665 windows · right 75% vs Kalshi 75% · logloss 0.5015 vs 0.5033 · edge bets 4: won 75%, ROI +28% | — |
| BNB | 597 windows · right 74% vs Kalshi 74% · logloss 0.5186 vs 0.5178 · edge bets 46: won 65%, ROI +17% | 1662 windows · right 76% vs Kalshi 75% · logloss 0.4909 vs 0.4928 · edge bets 23: won 70%, ROI +27% | — |
| ZEC | 597 windows · right 76% vs Kalshi 76% · logloss 0.4949 vs 0.4929 · edge bets 22: won 64%, ROI +12% | 1511 windows · right 76% vs Kalshi 75% · logloss 0.4973 vs 0.4983 | — |

**All weeks:** 5378 windows · right 74% vs Kalshi 74% · logloss 0.514 vs 0.5131 · edge bets 276: won 51%, ROI -6%

**All months:** 14833 windows · right 75% vs Kalshi 75% · logloss 0.4965 vs 0.4975 · edge bets 58: won 76%, ROI +32%

| Month | Result |
|---|---|
| 2026-09 | 822 windows · right 76% vs Kalshi 76% · logloss 0.4799 vs 0.4813 · edge bets 1: won 100%, ROI +70% |
| 2026-10 | 8744 windows · right 76% vs Kalshi 75% · logloss 0.4947 vs 0.4954 · edge bets 25: won 76%, ROI +33% |
| 2026-11 | 5267 windows · right 75% vs Kalshi 75% · logloss 0.5021 vs 0.5035 · edge bets 32: won 75%, ROI +31% |

Strongest signals: `sgap` +0.065, `tleft` -0.032, `sr1` +0.031, `dmid5` +0.029, `s_US` -0.027

## Cheap-spike alerts
Contracts at 20¢ or less, 2-13 min left. Buy at the ask + fee, sell at 2x (at least +10¢) if the bid gets there before the close, otherwise hold to settlement. Alert when expected profit ≥ 3¢ per contract.

| Market | Weeks test | Months test | Proven |
|---|---|---|---|
| DOGE | setups 2,285, target reached normally 25% | setups 7,434, target reached normally 21% | — |
| XRP | setups 2,472, target reached normally 25% | setups 7,338, target reached normally 21% | — |
| ETH | setups 2,290, target reached normally 22% | setups 6,877, target reached normally 22% | — |
| BTC | setups 2,260, target reached normally 22% | setups 6,600, target reached normally 21% | — |
| SOL | setups 2,460, target reached normally 22% | setups 7,095, target reached normally 22% | — |
| NEAR | setups 2,459, target reached normally 24% | setups 7,105, target reached normally 22% | — |
| HYPE | setups 2,260, target reached normally 20% | setups 7,100, target reached normally 23% | — |
| BNB | setups 2,325, target reached normally 23% | setups 6,929, target reached normally 21% | — |
| ZEC | setups 2,449, target reached normally 20% | setups 6,655, target reached normally 21% | — |

**All weeks:** setups 21,260, target reached normally 23%

**All months:** setups 63,133, target reached normally 22%

## Wave alerts (buy near the low, cash out before the close)
Either side at 12-60¢ with 4-13 min left. Buy at the ask + fee, sell when the bid is 12¢ higher, otherwise hold to settlement. Alert when expected profit ≥ 3¢.

| Market | Weeks test | Months test | Proven |
|---|---|---|---|
| DOGE | setups 6,225, target reached normally 58% | setups 15,653, target reached normally 55% | — |
| XRP | setups 5,880, target reached normally 59% | setups 15,809, target reached normally 56% | — |
| ETH | setups 6,084, target reached normally 56% | setups 16,301, target reached normally 56% | — |
| BTC | setups 6,290, target reached normally 57% | setups 16,995, target reached normally 57% | — |
| SOL | setups 5,970, target reached normally 55% | setups 15,947, target reached normally 56% | — |
| NEAR | setups 5,877, target reached normally 57% | setups 15,892, target reached normally 56% | — |
| HYPE | setups 6,097, target reached normally 57% | setups 15,737, target reached normally 56% | — |
| BNB | setups 6,026, target reached normally 58% | setups 15,829, target reached normally 55% | — |
| ZEC | setups 5,772, target reached normally 56% | setups 14,118, target reached normally 55% | — |
