# Kalshi crypto 15-min model report
Trained 2026-12-17 11:38 ET

Model = Kalshi's own price + what it misses (quote changes, spread, volume, order flow, big-money flow, time left, session, market).
**Weeks** = trained on the older 70% of the last 3 weeks, tested on the newest 30%. **Months** = trained on the 3 weeks, tested on older months it never saw. Edge bets buy at the ask + fee when the model beats it by 4+ pts (≤70¢), held to settlement.
Order-flow coverage: 0% of rows · commodity whale events on file: 925151

| Market | Weeks test | Months test | Proven |
|---|---|---|---|
| DOGE | 598 windows · right 73% vs Kalshi 73% · logloss 0.5392 vs 0.5386 · edge bets 2: won 0%, ROI -100% | 5044 windows · right 75% vs Kalshi 76% · logloss 0.496 vs 0.494 · edge bets 1: won 0%, ROI -100% | — |
| XRP | 598 windows · right 76% vs Kalshi 75% · logloss 0.4919 vs 0.4934 · edge bets 20: won 55%, ROI +7% | 5045 windows · right 76% vs Kalshi 76% · logloss 0.4962 vs 0.4958 | — |
| ETH | 597 windows · right 76% vs Kalshi 77% · logloss 0.4905 vs 0.4892 · edge bets 75: won 53%, ROI +1% | 5044 windows · right 76% vs Kalshi 76% · logloss 0.4961 vs 0.4959 | — |
| BTC | 597 windows · right 76% vs Kalshi 76% · logloss 0.4897 vs 0.49 · edge bets 10: won 70%, ROI +9% | 5049 windows · right 74% vs Kalshi 74% · logloss 0.511 vs 0.5085 · edge bets 23: won 52%, ROI -8% | — |
| SOL | 598 windows · right 74% vs Kalshi 74% · logloss 0.5156 vs 0.5141 · edge bets 2: won 100%, ROI +72% | 5047 windows · right 75% vs Kalshi 75% · logloss 0.4969 vs 0.4957 · edge bets 1: won 0%, ROI -100% | — |

**All weeks:** 2988 windows · right 75% vs Kalshi 75% · logloss 0.5054 vs 0.5051 · edge bets 109: won 55%, ROI +2%

**All months:** 25229 windows · right 75% vs Kalshi 75% · logloss 0.4993 vs 0.498 · edge bets 25: won 48%, ROI -15%

| Month | Result |
|---|---|
| 2026-09 | 3525 windows · right 77% vs Kalshi 77% · logloss 0.4684 vs 0.4677 · edge bets 3: won 67%, ROI +18% |
| 2026-10 | 9530 windows · right 75% vs Kalshi 75% · logloss 0.4978 vs 0.4969 · edge bets 12: won 50%, ROI -12% |
| 2026-11 | 12174 windows · right 74% vs Kalshi 75% · logloss 0.5096 vs 0.5079 · edge bets 10: won 40%, ROI -30% |

Strongest signals: `s_ASIA` +0.026, `s_US` -0.024, `svz` -0.018, `ext` +0.017, `dmid5` +0.017

## Cheap-spike alerts
Contracts at 20¢ or less, 2-13 min left. Buy at the ask + fee, sell at 2x (at least +10¢) if the bid gets there before the close, otherwise hold to settlement. Alert when expected profit ≥ 3¢ per contract.

| Market | Weeks test | Months test | Proven |
|---|---|---|---|
| DOGE | setups 2,227, target reached normally 25% | setups 21,618, target reached normally 22% | — |
| XRP | setups 2,259, target reached normally 23% | setups 21,774, target reached normally 22% | — |
| ETH | setups 2,349, target reached normally 20% | setups 20,968, target reached normally 22% | — |
| BTC | setups 2,206, target reached normally 20% | setups 20,285, target reached normally 21% | — |
| SOL | setups 2,259, target reached normally 22% | setups 21,309, target reached normally 22% | — |

**All weeks:** setups 11,300, target reached normally 22%

**All months:** setups 105,954, target reached normally 22%

## Wave alerts (buy near the low, cash out before the close)
Either side at 12-60¢ with 4-13 min left. Buy at the ask + fee, sell when the bid is 12¢ higher, otherwise hold to settlement. Alert when expected profit ≥ 3¢.

| Market | Weeks test | Months test | Proven |
|---|---|---|---|
| DOGE | setups 6,179, target reached normally 58% | setups 48,145, target reached normally 56% | — |
| XRP | setups 6,132, target reached normally 57% | setups 47,755, target reached normally 56% | — |
| ETH | setups 5,865, target reached normally 54% | setups 48,809, target reached normally 56% | — |
| BTC | setups 6,206, target reached normally 57% | setups 51,077, target reached normally 56% | — |
| SOL | setups 6,182, target reached normally 59% | setups 48,327, target reached normally 56% | — |
