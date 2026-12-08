# Kalshi crypto 15-min model report
Trained 2026-12-07 19:06 ET

Model = Kalshi's own price + what it misses (quote changes, spread, volume, order flow, big-money flow, time left, session, market).
**Weeks** = trained on the older 70% of the last 3 weeks, tested on the newest 30%. **Months** = trained on the 3 weeks, tested on older months it never saw. Edge bets buy at the ask + fee when the model beats it by 4+ pts (≤70¢), held to settlement.
Order-flow coverage: 0% of rows · commodity whale events on file: 683937

| Market | Weeks test | Months test | Proven |
|---|---|---|---|
| DOGE | 598 windows · right 73% vs Kalshi 73% · logloss 0.5271 vs 0.526 · edge bets 2: won 50%, ROI -13% | 4438 windows · right 76% vs Kalshi 76% · logloss 0.4883 vs 0.4878 | — |
| XRP | 598 windows · right 73% vs Kalshi 73% · logloss 0.5136 vs 0.5114 · edge bets 3: won 67%, ROI +24% | 4438 windows · right 76% vs Kalshi 76% · logloss 0.4905 vs 0.4905 | — |
| ETH | 598 windows · right 76% vs Kalshi 76% · logloss 0.4895 vs 0.4851 · edge bets 10: won 50%, ROI -8% | 4438 windows · right 76% vs Kalshi 76% · logloss 0.4885 vs 0.4884 | — |
| BTC | 597 windows · right 74% vs Kalshi 74% · logloss 0.5084 vs 0.5079 · edge bets 2: won 50%, ROI -17% | 4442 windows · right 75% vs Kalshi 75% · logloss 0.505 vs 0.5043 | — |
| SOL | 597 windows · right 74% vs Kalshi 74% · logloss 0.5105 vs 0.5114 | 4440 windows · right 76% vs Kalshi 76% · logloss 0.4935 vs 0.4934 | — |

**All weeks:** 2988 windows · right 74% vs Kalshi 74% · logloss 0.5099 vs 0.5084 · edge bets 17: won 53%, ROI -4%

**All months:** 22196 windows · right 76% vs Kalshi 76% · logloss 0.4932 vs 0.4929

| Month | Result |
|---|---|
| 2026-08 | 319 windows · right 78% vs Kalshi 78% · logloss 0.4712 vs 0.468 |
| 2026-09 | 4743 windows · right 77% vs Kalshi 77% · logloss 0.4723 vs 0.4719 |
| 2026-10 | 9530 windows · right 75% vs Kalshi 75% · logloss 0.497 vs 0.4969 |
| 2026-11 | 7604 windows · right 75% vs Kalshi 75% · logloss 0.503 vs 0.5026 |

Strongest signals: `dmid5` +0.032, `sgap` +0.031, `tleft` -0.026, `s_US` -0.026, `s_ASIA` +0.019

## Cheap-spike alerts
Contracts at 20¢ or less, 2-13 min left. Buy at the ask + fee, sell at 2x (at least +10¢) if the bid gets there before the close, otherwise hold to settlement. Alert when expected profit ≥ 3¢ per contract.

| Market | Weeks test | Months test | Proven |
|---|---|---|---|
| DOGE | setups 2,310, target reached normally 23% | setups 19,324, target reached normally 21% | — |
| XRP | setups 2,203, target reached normally 22% | setups 19,242, target reached normally 21% | — |
| ETH | setups 2,278, target reached normally 21% | setups 18,570, target reached normally 22% | — |
| BTC | setups 2,294, target reached normally 20% | setups 17,939, target reached normally 20% | — |
| SOL | setups 2,235, target reached normally 22% | setups 18,958, target reached normally 21% | — |

**All weeks:** setups 11,320, target reached normally 21%

**All months:** setups 94,033, target reached normally 21%

## Wave alerts (buy near the low, cash out before the close)
Either side at 12-60¢ with 4-13 min left. Buy at the ask + fee, sell when the bid is 12¢ higher, otherwise hold to settlement. Alert when expected profit ≥ 3¢.

| Market | Weeks test | Months test | Proven |
|---|---|---|---|
| DOGE | setups 5,969, target reached normally 58% | setups 42,012, target reached normally 56% | — |
| XRP | setups 5,878, target reached normally 57% | setups 42,311, target reached normally 55% | — |
| ETH | setups 5,891, target reached normally 55% | setups 42,883, target reached normally 55% | — |
| BTC | setups 5,975, target reached normally 56% | setups 45,180, target reached normally 56% | — |
| SOL | setups 5,931, target reached normally 56% | setups 42,349, target reached normally 56% | — |
