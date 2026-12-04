# Kalshi crypto 15-min model report
Trained 2026-12-04 07:49 ET

Model = Kalshi's own price + what it misses (quote changes, spread, volume, order flow, big-money flow, time left, session, market).
**Weeks** = trained on the older 70% of the last 3 weeks, tested on the newest 30%. **Months** = trained on the 3 weeks, tested on older months it never saw. Edge bets buy at the ask + fee when the model beats it by 4+ pts (≤70¢), held to settlement.
Order-flow coverage: 0% of rows · commodity whale events on file: 590368

| Market | Weeks test | Months test | Proven |
|---|---|---|---|
| DOGE | 598 windows · right 72% vs Kalshi 72% · logloss 0.5372 vs 0.5367 · edge bets 1: won 100%, ROI +89% | 4213 windows · right 76% vs Kalshi 76% · logloss 0.4848 vs 0.4849 · edge bets 1: won 0%, ROI -100% | — |
| XRP | 598 windows · right 72% vs Kalshi 72% · logloss 0.5222 vs 0.5201 · edge bets 3: won 67%, ROI +39% | 4212 windows · right 76% vs Kalshi 76% · logloss 0.4903 vs 0.4906 | — |
| ETH | 598 windows · right 75% vs Kalshi 75% · logloss 0.4964 vs 0.4945 · edge bets 7: won 14%, ROI -71% | 4213 windows · right 76% vs Kalshi 76% · logloss 0.4881 vs 0.4869 · edge bets 13: won 38%, ROI -35% | — |
| BTC | 598 windows · right 72% vs Kalshi 72% · logloss 0.5223 vs 0.5215 · edge bets 5: won 60%, ROI +3% | 4217 windows · right 74% vs Kalshi 74% · logloss 0.5059 vs 0.5052 · edge bets 2: won 100%, ROI +53% | — |
| SOL | 596 windows · right 75% vs Kalshi 75% · logloss 0.5102 vs 0.5093 · edge bets 3: won 100%, ROI +70% | 4215 windows · right 76% vs Kalshi 76% · logloss 0.4929 vs 0.4923 | — |

**All weeks:** 2988 windows · right 73% vs Kalshi 73% · logloss 0.5178 vs 0.5165 · edge bets 19: won 53%, ROI -2%

**All months:** 21070 windows · right 76% vs Kalshi 76% · logloss 0.4925 vs 0.492 · edge bets 16: won 44%, ROI -27%

| Month | Result |
|---|---|
| 2026-08 | 858 windows · right 77% vs Kalshi 77% · logloss 0.4784 vs 0.4766 |
| 2026-09 | 4743 windows · right 77% vs Kalshi 77% · logloss 0.4722 vs 0.4719 · edge bets 4: won 0%, ROI -100% |
| 2026-10 | 9530 windows · right 75% vs Kalshi 75% · logloss 0.4973 vs 0.4969 · edge bets 10: won 60%, ROI +3% |
| 2026-11 | 5939 windows · right 75% vs Kalshi 75% · logloss 0.5036 vs 0.5031 · edge bets 2: won 50%, ROI -23% |

Strongest signals: `sgap` +0.041, `tleft` -0.031, `dmid5` +0.030, `kvol` -0.026, `vcum` -0.020

## Cheap-spike alerts
Contracts at 20¢ or less, 2-13 min left. Buy at the ask + fee, sell at 2x (at least +10¢) if the bid gets there before the close, otherwise hold to settlement. Alert when expected profit ≥ 3¢ per contract.

| Market | Weeks test | Months test | Proven |
|---|---|---|---|
| DOGE | setups 2,294, target reached normally 24% | setups 18,309, target reached normally 21% | — |
| XRP | setups 2,296, target reached normally 22% | setups 18,266, target reached normally 21% | — |
| ETH | setups 2,252, target reached normally 22% | setups 17,658, target reached normally 21% | — |
| BTC | setups 2,297, target reached normally 22% | setups 17,010, target reached normally 20% | — |
| SOL | setups 2,300, target reached normally 23% | setups 18,007, target reached normally 21% | — |

**All weeks:** setups 11,439, target reached normally 22%

**All months:** setups 89,250, target reached normally 21%

## Wave alerts (buy near the low, cash out before the close)
Either side at 12-60¢ with 4-13 min left. Buy at the ask + fee, sell when the bid is 12¢ higher, otherwise hold to settlement. Alert when expected profit ≥ 3¢.

| Market | Weeks test | Months test | Proven |
|---|---|---|---|
| DOGE | setups 6,004, target reached normally 58% | setups 40,021, target reached normally 56% | — |
| XRP | setups 5,901, target reached normally 58% | setups 40,287, target reached normally 56% | — |
| ETH | setups 5,946, target reached normally 56% | setups 40,825, target reached normally 55% | — |
| BTC | setups 6,173, target reached normally 58% | setups 43,064, target reached normally 56% | — |
| SOL | setups 5,895, target reached normally 56% | setups 40,197, target reached normally 56% | — |
