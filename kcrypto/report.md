# Kalshi crypto 15-min model report
Trained 2026-12-10 12:08 ET

Model = Kalshi's own price + what it misses (quote changes, spread, volume, order flow, big-money flow, time left, session, market).
**Weeks** = trained on the older 70% of the last 3 weeks, tested on the newest 30%. **Months** = trained on the 3 weeks, tested on older months it never saw. Edge bets buy at the ask + fee when the model beats it by 4+ pts (≤70¢), held to settlement.
Order-flow coverage: 0% of rows · commodity whale events on file: 753134

| Market | Weeks test | Months test | Proven |
|---|---|---|---|
| DOGE | 597 windows · right 73% vs Kalshi 73% · logloss 0.523 vs 0.5234 · edge bets 1: won 0%, ROI -100% | 4603 windows · right 76% vs Kalshi 76% · logloss 0.4897 vs 0.489 | — |
| XRP | 598 windows · right 70% vs Kalshi 70% · logloss 0.5434 vs 0.5435 | 4604 windows · right 76% vs Kalshi 76% · logloss 0.4937 vs 0.4937 | — |
| ETH | 598 windows · right 76% vs Kalshi 76% · logloss 0.4949 vs 0.4941 | 4603 windows · right 76% vs Kalshi 76% · logloss 0.489 vs 0.4892 | — |
| BTC | 597 windows · right 72% vs Kalshi 72% · logloss 0.5337 vs 0.531 · edge bets 4: won 50%, ROI -2% | 4607 windows · right 74% vs Kalshi 74% · logloss 0.5061 vs 0.5054 | — |
| SOL | 598 windows · right 72% vs Kalshi 72% · logloss 0.5363 vs 0.5359 | 4605 windows · right 75% vs Kalshi 75% · logloss 0.4959 vs 0.4956 | — |

**All weeks:** 2988 windows · right 73% vs Kalshi 73% · logloss 0.5263 vs 0.5256 · edge bets 5: won 40%, ROI -21%

**All months:** 23022 windows · right 76% vs Kalshi 76% · logloss 0.4949 vs 0.4947

| Month | Result |
|---|---|
| 2026-09 | 4628 windows · right 77% vs Kalshi 77% · logloss 0.4724 vs 0.472 |
| 2026-10 | 9530 windows · right 75% vs Kalshi 75% · logloss 0.4971 vs 0.4969 |
| 2026-11 | 8864 windows · right 75% vs Kalshi 75% · logloss 0.5047 vs 0.5045 |

Strongest signals: `dmid5` +0.032, `s_US` -0.025, `tleft` -0.021, `ext` +0.021, `s_ASIA` +0.020

## Cheap-spike alerts
Contracts at 20¢ or less, 2-13 min left. Buy at the ask + fee, sell at 2x (at least +10¢) if the bid gets there before the close, otherwise hold to settlement. Alert when expected profit ≥ 3¢ per contract.

| Market | Weeks test | Months test | Proven |
|---|---|---|---|
| DOGE | setups 2,240, target reached normally 20% | setups 19,964, target reached normally 21% | — |
| XRP | setups 2,134, target reached normally 22% | setups 19,878, target reached normally 22% | — |
| ETH | setups 2,174, target reached normally 21% | setups 19,258, target reached normally 22% | — |
| BTC | setups 2,144, target reached normally 22% | setups 18,594, target reached normally 21% | — |
| SOL | setups 2,173, target reached normally 22% | setups 19,638, target reached normally 22% | — |

**All weeks:** setups 10,865, target reached normally 21%

**All months:** setups 97,332, target reached normally 21%

## Wave alerts (buy near the low, cash out before the close)
Either side at 12-60¢ with 4-13 min left. Buy at the ask + fee, sell when the bid is 12¢ higher, otherwise hold to settlement. Alert when expected profit ≥ 3¢.

| Market | Weeks test | Months test | Proven |
|---|---|---|---|
| DOGE | setups 6,141, target reached normally 57% | setups 43,576, target reached normally 56% | — |
| XRP | setups 6,108, target reached normally 58% | setups 43,776, target reached normally 56% | — |
| ETH | setups 5,991, target reached normally 55% | setups 44,365, target reached normally 55% | — |
| BTC | setups 6,236, target reached normally 57% | setups 46,784, target reached normally 56% | — |
| SOL | setups 6,155, target reached normally 58% | setups 43,937, target reached normally 56% | — |
