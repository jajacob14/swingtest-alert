# Kalshi crypto 15-min model report
Trained 2026-12-06 12:07 ET

Model = Kalshi's own price + what it misses (quote changes, spread, volume, order flow, big-money flow, time left, session, market).
**Weeks** = trained on the older 70% of the last 3 weeks, tested on the newest 30%. **Months** = trained on the 3 weeks, tested on older months it never saw. Edge bets buy at the ask + fee when the model beats it by 4+ pts (≤70¢), held to settlement.
Order-flow coverage: 0% of rows · commodity whale events on file: 649585

| Market | Weeks test | Months test | Proven |
|---|---|---|---|
| DOGE | 598 windows · right 72% vs Kalshi 73% · logloss 0.5269 vs 0.5264 | 4355 windows · right 76% vs Kalshi 76% · logloss 0.4864 vs 0.4866 | — |
| XRP | 597 windows · right 71% vs Kalshi 72% · logloss 0.5277 vs 0.5264 · edge bets 2: won 100%, ROI +87% | 4356 windows · right 76% vs Kalshi 76% · logloss 0.4895 vs 0.4898 | — |
| ETH | 598 windows · right 75% vs Kalshi 75% · logloss 0.4951 vs 0.491 · edge bets 6: won 67%, ROI +27% | 4355 windows · right 76% vs Kalshi 76% · logloss 0.4873 vs 0.4873 | — |
| BTC | 598 windows · right 73% vs Kalshi 73% · logloss 0.5191 vs 0.5191 · edge bets 1: won 0%, ROI -100% | 4359 windows · right 74% vs Kalshi 75% · logloss 0.5048 vs 0.5046 | — |
| SOL | 597 windows · right 74% vs Kalshi 74% · logloss 0.5156 vs 0.5153 | 4357 windows · right 76% vs Kalshi 76% · logloss 0.4935 vs 0.4935 | — |

**All weeks:** 2988 windows · right 73% vs Kalshi 73% · logloss 0.5169 vs 0.5157 · edge bets 9: won 67%, ROI +27%

**All months:** 21782 windows · right 76% vs Kalshi 76% · logloss 0.4924 vs 0.4924

| Month | Result |
|---|---|
| 2026-08 | 525 windows · right 77% vs Kalshi 77% · logloss 0.4872 vs 0.486 |
| 2026-09 | 4743 windows · right 77% vs Kalshi 77% · logloss 0.472 vs 0.4719 |
| 2026-10 | 9530 windows · right 75% vs Kalshi 75% · logloss 0.4968 vs 0.4969 |
| 2026-11 | 6984 windows · right 75% vs Kalshi 75% · logloss 0.501 vs 0.5012 |

Strongest signals: `sgap` +0.039, `dmid5` +0.036, `tleft` -0.028, `s_US` -0.027, `s_EU` +0.015

## Cheap-spike alerts
Contracts at 20¢ or less, 2-13 min left. Buy at the ask + fee, sell at 2x (at least +10¢) if the bid gets there before the close, otherwise hold to settlement. Alert when expected profit ≥ 3¢ per contract.

| Market | Weeks test | Months test | Proven |
|---|---|---|---|
| DOGE | setups 2,309, target reached normally 24% | setups 18,929, target reached normally 21% | — |
| XRP | setups 2,271, target reached normally 22% | setups 18,865, target reached normally 21% | — |
| ETH | setups 2,306, target reached normally 22% | setups 18,246, target reached normally 21% | — |
| BTC | setups 2,339, target reached normally 20% | setups 17,598, target reached normally 20% | — |
| SOL | setups 2,233, target reached normally 22% | setups 18,587, target reached normally 21% | — |

**All weeks:** setups 11,458, target reached normally 22%

**All months:** setups 92,225, target reached normally 21%

## Wave alerts (buy near the low, cash out before the close)
Either side at 12-60¢ with 4-13 min left. Buy at the ask + fee, sell when the bid is 12¢ higher, otherwise hold to settlement. Alert when expected profit ≥ 3¢.

| Market | Weeks test | Months test | Proven |
|---|---|---|---|
| DOGE | setups 5,912, target reached normally 57% | setups 41,343, target reached normally 56% | — |
| XRP | setups 5,837, target reached normally 58% | setups 41,658, target reached normally 55% | — |
| ETH | setups 5,826, target reached normally 55% | setups 42,145, target reached normally 55% | — |
| BTC | setups 5,903, target reached normally 57% | setups 44,405, target reached normally 56% | — |
| SOL | setups 5,856, target reached normally 56% | setups 41,618, target reached normally 56% | — |
