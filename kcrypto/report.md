# Kalshi crypto 15-min model report
Trained 2026-12-16 12:36 ET

Model = Kalshi's own price + what it misses (quote changes, spread, volume, order flow, big-money flow, time left, session, market).
**Weeks** = trained on the older 70% of the last 3 weeks, tested on the newest 30%. **Months** = trained on the 3 weeks, tested on older months it never saw. Edge bets buy at the ask + fee when the model beats it by 4+ pts (≤70¢), held to settlement.
Order-flow coverage: 0% of rows · commodity whale events on file: 902631

| Market | Weeks test | Months test | Proven |
|---|---|---|---|
| DOGE | 598 windows · right 73% vs Kalshi 72% · logloss 0.5389 vs 0.5394 · edge bets 4: won 50%, ROI -24% | 4991 windows · right 76% vs Kalshi 76% · logloss 0.495 vs 0.493 · edge bets 1: won 0%, ROI -100% | — |
| XRP | 598 windows · right 73% vs Kalshi 73% · logloss 0.5211 vs 0.5217 · edge bets 3: won 67%, ROI +19% | 4992 windows · right 76% vs Kalshi 76% · logloss 0.4958 vs 0.4956 | — |
| ETH | 596 windows · right 76% vs Kalshi 76% · logloss 0.4914 vs 0.4932 · edge bets 15: won 67%, ROI +20% | 4991 windows · right 76% vs Kalshi 76% · logloss 0.4948 vs 0.4944 · edge bets 1: won 100%, ROI +85% | — |
| BTC | 598 windows · right 77% vs Kalshi 76% · logloss 0.4838 vs 0.4854 · edge bets 8: won 88%, ROI +39% | 4995 windows · right 74% vs Kalshi 74% · logloss 0.5105 vs 0.508 · edge bets 13: won 31%, ROI -45% | — |
| SOL | 598 windows · right 73% vs Kalshi 73% · logloss 0.5375 vs 0.5357 · edge bets 2: won 50%, ROI -21% | 4993 windows · right 75% vs Kalshi 76% · logloss 0.4957 vs 0.4946 · edge bets 1: won 0%, ROI -100% | — |

**All weeks:** 2988 windows · right 74% vs Kalshi 74% · logloss 0.5146 vs 0.5151 · edge bets 32: won 69%, ROI +16%

**All months:** 24962 windows · right 75% vs Kalshi 75% · logloss 0.4984 vs 0.4972 · edge bets 16: won 31%, ROI -44%

| Month | Result |
|---|---|
| 2026-09 | 3678 windows · right 77% vs Kalshi 78% · logloss 0.4678 vs 0.4667 |
| 2026-10 | 9530 windows · right 75% vs Kalshi 75% · logloss 0.4978 vs 0.4969 · edge bets 8: won 12%, ROI -78% |
| 2026-11 | 11754 windows · right 74% vs Kalshi 75% · logloss 0.5088 vs 0.5072 · edge bets 8: won 50%, ROI -9% |

Strongest signals: `s_US` -0.029, `s_ASIA` +0.027, `ext` +0.023, `svz` -0.021, `dmid5` +0.018

## Cheap-spike alerts
Contracts at 20¢ or less, 2-13 min left. Buy at the ask + fee, sell at 2x (at least +10¢) if the bid gets there before the close, otherwise hold to settlement. Alert when expected profit ≥ 3¢ per contract.

| Market | Weeks test | Months test | Proven |
|---|---|---|---|
| DOGE | setups 2,210, target reached normally 25% | setups 21,474, target reached normally 22% | — |
| XRP | setups 2,173, target reached normally 25% | setups 21,537, target reached normally 22% | — |
| ETH | setups 2,293, target reached normally 22% | setups 20,808, target reached normally 22% | — |
| BTC | setups 2,226, target reached normally 21% | setups 20,104, target reached normally 21% | — |
| SOL | setups 2,252, target reached normally 25% | setups 21,113, target reached normally 22% | — |

**All weeks:** setups 11,154, target reached normally 23%

**All months:** setups 105,036, target reached normally 22%

## Wave alerts (buy near the low, cash out before the close)
Either side at 12-60¢ with 4-13 min left. Buy at the ask + fee, sell when the bid is 12¢ higher, otherwise hold to settlement. Alert when expected profit ≥ 3¢.

| Market | Weeks test | Months test | Proven |
|---|---|---|---|
| DOGE | setups 6,178, target reached normally 58% | setups 47,497, target reached normally 56% | — |
| XRP | setups 6,292, target reached normally 59% | setups 47,287, target reached normally 56% | — |
| ETH | setups 5,892, target reached normally 55% | setups 48,188, target reached normally 56% | — |
| BTC | setups 6,201, target reached normally 56% | setups 50,491, target reached normally 56% | — |
| SOL | setups 6,189, target reached normally 59% | setups 47,780, target reached normally 56% | — |
