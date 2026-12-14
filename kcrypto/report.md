# Kalshi crypto 15-min model report
Trained 2026-12-14 03:19 ET

Model = Kalshi's own price + what it misses (quote changes, spread, volume, order flow, big-money flow, time left, session, market).
**Weeks** = trained on the older 70% of the last 3 weeks, tested on the newest 30%. **Months** = trained on the 3 weeks, tested on older months it never saw. Edge bets buy at the ask + fee when the model beats it by 4+ pts (≤70¢), held to settlement.
Order-flow coverage: 0% of rows · commodity whale events on file: 844418

| Market | Weeks test | Months test | Proven |
|---|---|---|---|
| DOGE | 597 windows · right 72% vs Kalshi 72% · logloss 0.5332 vs 0.534 · edge bets 1: won 0%, ROI -100% | 4838 windows · right 76% vs Kalshi 76% · logloss 0.4895 vs 0.4879 | — |
| XRP | 598 windows · right 70% vs Kalshi 69% · logloss 0.5532 vs 0.5545 · edge bets 9: won 56%, ROI +7% | 4839 windows · right 76% vs Kalshi 76% · logloss 0.4934 vs 0.493 · edge bets 5: won 60%, ROI +17% | — |
| ETH | 597 windows · right 75% vs Kalshi 75% · logloss 0.51 vs 0.51 · edge bets 3: won 67%, ROI +19% | 4838 windows · right 76% vs Kalshi 76% · logloss 0.4914 vs 0.491 | — |
| BTC | 598 windows · right 74% vs Kalshi 74% · logloss 0.5146 vs 0.5158 · edge bets 2: won 50%, ROI -14% | 4843 windows · right 74% vs Kalshi 74% · logloss 0.5102 vs 0.507 · edge bets 27: won 48%, ROI -17% | — |
| SOL | 598 windows · right 72% vs Kalshi 72% · logloss 0.5379 vs 0.5363 · edge bets 5: won 60%, ROI +12% | 4841 windows · right 75% vs Kalshi 75% · logloss 0.495 vs 0.4941 | — |

**All weeks:** 2988 windows · right 73% vs Kalshi 73% · logloss 0.5298 vs 0.5301 · edge bets 20: won 55%, ROI +2%

**All months:** 24199 windows · right 75% vs Kalshi 75% · logloss 0.496 vs 0.4947 · edge bets 32: won 50%, ROI -12%

| Month | Result |
|---|---|
| 2026-09 | 4060 windows · right 77% vs Kalshi 77% · logloss 0.4692 vs 0.4675 · edge bets 4: won 25%, ROI -51% |
| 2026-10 | 9530 windows · right 75% vs Kalshi 75% · logloss 0.4978 vs 0.4969 · edge bets 14: won 50%, ROI -14% |
| 2026-11 | 10609 windows · right 75% vs Kalshi 75% · logloss 0.5049 vs 0.5033 · edge bets 14: won 57%, ROI -1% |

Strongest signals: `s_US` -0.027, `s_ASIA` +0.026, `dmid5` +0.023, `svz` -0.020, `ext` +0.014

## Cheap-spike alerts
Contracts at 20¢ or less, 2-13 min left. Buy at the ask + fee, sell at 2x (at least +10¢) if the bid gets there before the close, otherwise hold to settlement. Alert when expected profit ≥ 3¢ per contract.

| Market | Weeks test | Months test | Proven |
|---|---|---|---|
| DOGE | setups 2,093, target reached normally 21% | setups 20,900, target reached normally 21% | — |
| XRP | setups 2,073, target reached normally 22% | setups 20,878, target reached normally 22% | — |
| ETH | setups 2,130, target reached normally 22% | setups 20,175, target reached normally 22% | — |
| BTC | setups 2,036, target reached normally 21% | setups 19,514, target reached normally 21% | — |
| SOL | setups 2,160, target reached normally 23% | setups 20,525, target reached normally 22% | — |

**All weeks:** setups 10,492, target reached normally 22%

**All months:** setups 101,992, target reached normally 22%

## Wave alerts (buy near the low, cash out before the close)
Either side at 12-60¢ with 4-13 min left. Buy at the ask + fee, sell when the bid is 12¢ higher, otherwise hold to settlement. Alert when expected profit ≥ 3¢.

| Market | Weeks test | Months test | Proven |
|---|---|---|---|
| DOGE | setups 6,329, target reached normally 58% | setups 45,837, target reached normally 56% | — |
| XRP | setups 6,414, target reached normally 60% | setups 45,848, target reached normally 56% | — |
| ETH | setups 6,144, target reached normally 56% | setups 46,734, target reached normally 56% | — |
| BTC | setups 6,505, target reached normally 57% | setups 49,107, target reached normally 56% | — |
| SOL | setups 6,260, target reached normally 59% | setups 46,226, target reached normally 56% | — |
