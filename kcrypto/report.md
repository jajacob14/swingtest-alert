# Kalshi crypto 15-min model report
Trained 2026-12-10 23:39 ET

Model = Kalshi's own price + what it misses (quote changes, spread, volume, order flow, big-money flow, time left, session, market).
**Weeks** = trained on the older 70% of the last 3 weeks, tested on the newest 30%. **Months** = trained on the 3 weeks, tested on older months it never saw. Edge bets buy at the ask + fee when the model beats it by 4+ pts (≤70¢), held to settlement.
Order-flow coverage: 0% of rows · commodity whale events on file: 766488

| Market | Weeks test | Months test | Proven |
|---|---|---|---|
| DOGE | 596 windows · right 73% vs Kalshi 72% · logloss 0.5315 vs 0.5323 · edge bets 1: won 0%, ROI -100% | 4634 windows · right 76% vs Kalshi 76% · logloss 0.4895 vs 0.4885 | — |
| XRP | 598 windows · right 69% vs Kalshi 69% · logloss 0.5612 vs 0.5611 | 4634 windows · right 76% vs Kalshi 76% · logloss 0.4945 vs 0.4945 | — |
| ETH | 598 windows · right 74% vs Kalshi 75% · logloss 0.5101 vs 0.5098 | 4634 windows · right 76% vs Kalshi 76% · logloss 0.4904 vs 0.4907 | — |
| BTC | 598 windows · right 72% vs Kalshi 72% · logloss 0.5341 vs 0.5319 · edge bets 2: won 50%, ROI -9% | 4638 windows · right 74% vs Kalshi 74% · logloss 0.507 vs 0.5062 | — |
| SOL | 598 windows · right 71% vs Kalshi 71% · logloss 0.5529 vs 0.5519 · edge bets 1: won 100%, ROI +96% | 4636 windows · right 75% vs Kalshi 75% · logloss 0.4963 vs 0.4958 | — |

**All weeks:** 2988 windows · right 72% vs Kalshi 72% · logloss 0.538 vs 0.5375 · edge bets 4: won 50%, ROI -5%

**All months:** 23176 windows · right 75% vs Kalshi 75% · logloss 0.4956 vs 0.4952

| Month | Result |
|---|---|
| 2026-09 | 4552 windows · right 77% vs Kalshi 77% · logloss 0.4725 vs 0.4719 |
| 2026-10 | 9530 windows · right 75% vs Kalshi 75% · logloss 0.4972 vs 0.4969 |
| 2026-11 | 9094 windows · right 75% vs Kalshi 75% · logloss 0.5058 vs 0.5055 |

Strongest signals: `dmid5` +0.029, `s_US` -0.029, `s_ASIA` +0.023, `tleft` -0.022, `ext` +0.020

## Cheap-spike alerts
Contracts at 20¢ or less, 2-13 min left. Buy at the ask + fee, sell at 2x (at least +10¢) if the bid gets there before the close, otherwise hold to settlement. Alert when expected profit ≥ 3¢ per contract.

| Market | Weeks test | Months test | Proven |
|---|---|---|---|
| DOGE | setups 2,215, target reached normally 21% | setups 20,125, target reached normally 21% | — |
| XRP | setups 2,108, target reached normally 23% | setups 20,015, target reached normally 22% | — |
| ETH | setups 2,156, target reached normally 22% | setups 19,408, target reached normally 22% | — |
| BTC | setups 2,139, target reached normally 22% | setups 18,749, target reached normally 21% | — |
| SOL | setups 2,166, target reached normally 23% | setups 19,782, target reached normally 22% | — |

**All weeks:** setups 10,784, target reached normally 22%

**All months:** setups 98,079, target reached normally 21%

## Wave alerts (buy near the low, cash out before the close)
Either side at 12-60¢ with 4-13 min left. Buy at the ask + fee, sell when the bid is 12¢ higher, otherwise hold to settlement. Alert when expected profit ≥ 3¢.

| Market | Weeks test | Months test | Proven |
|---|---|---|---|
| DOGE | setups 6,159, target reached normally 58% | setups 43,861, target reached normally 56% | — |
| XRP | setups 6,226, target reached normally 60% | setups 44,038, target reached normally 56% | — |
| ETH | setups 6,010, target reached normally 56% | setups 44,645, target reached normally 55% | — |
| BTC | setups 6,235, target reached normally 57% | setups 47,033, target reached normally 56% | — |
| SOL | setups 6,160, target reached normally 58% | setups 44,217, target reached normally 56% | — |
