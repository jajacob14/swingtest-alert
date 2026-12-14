# Kalshi crypto 15-min model report
Trained 2026-12-13 21:04 ET

Model = Kalshi's own price + what it misses (quote changes, spread, volume, order flow, big-money flow, time left, session, market).
**Weeks** = trained on the older 70% of the last 3 weeks, tested on the newest 30%. **Months** = trained on the 3 weeks, tested on older months it never saw. Edge bets buy at the ask + fee when the model beats it by 4+ pts (≤70¢), held to settlement.
Order-flow coverage: 0% of rows · commodity whale events on file: 838123

| Market | Weeks test | Months test | Proven |
|---|---|---|---|
| DOGE | 597 windows · right 72% vs Kalshi 72% · logloss 0.5365 vs 0.5367 | 4822 windows · right 76% vs Kalshi 76% · logloss 0.4889 vs 0.4873 | — |
| XRP | 598 windows · right 69% vs Kalshi 69% · logloss 0.5552 vs 0.5561 · edge bets 18: won 56%, ROI +8% | 4822 windows · right 76% vs Kalshi 76% · logloss 0.4924 vs 0.492 · edge bets 7: won 43%, ROI -16% | — |
| ETH | 598 windows · right 74% vs Kalshi 75% · logloss 0.5115 vs 0.511 · edge bets 11: won 55%, ROI +5% | 4822 windows · right 76% vs Kalshi 76% · logloss 0.4917 vs 0.4914 | — |
| BTC | 597 windows · right 74% vs Kalshi 73% · logloss 0.5206 vs 0.522 · edge bets 1: won 100%, ROI +61% | 4826 windows · right 74% vs Kalshi 74% · logloss 0.5103 vs 0.5072 · edge bets 18: won 44%, ROI -23% | — |
| SOL | 598 windows · right 72% vs Kalshi 72% · logloss 0.5422 vs 0.5402 · edge bets 7: won 71%, ROI +34% | 4824 windows · right 75% vs Kalshi 76% · logloss 0.4946 vs 0.4938 | — |

**All weeks:** 2988 windows · right 72% vs Kalshi 72% · logloss 0.5332 vs 0.5332 · edge bets 37: won 60%, ROI +14%

**All months:** 24116 windows · right 75% vs Kalshi 76% · logloss 0.4956 vs 0.4944 · edge bets 25: won 44%, ROI -22%

| Month | Result |
|---|---|
| 2026-09 | 4102 windows · right 77% vs Kalshi 77% · logloss 0.4707 vs 0.4692 · edge bets 3: won 33%, ROI -36% |
| 2026-10 | 9530 windows · right 75% vs Kalshi 75% · logloss 0.4978 vs 0.4969 · edge bets 11: won 27%, ROI -53% |
| 2026-11 | 10484 windows · right 75% vs Kalshi 75% · logloss 0.5038 vs 0.5023 · edge bets 11: won 64%, ROI +14% |

Strongest signals: `s_US` -0.026, `dmid5` +0.026, `s_ASIA` +0.025, `svz` -0.020, `ext` +0.016

## Cheap-spike alerts
Contracts at 20¢ or less, 2-13 min left. Buy at the ask + fee, sell at 2x (at least +10¢) if the bid gets there before the close, otherwise hold to settlement. Alert when expected profit ≥ 3¢ per contract.

| Market | Weeks test | Months test | Proven |
|---|---|---|---|
| DOGE | setups 2,102, target reached normally 21% | setups 20,857, target reached normally 21% | — |
| XRP | setups 2,043, target reached normally 22% | setups 20,816, target reached normally 22% | — |
| ETH | setups 2,129, target reached normally 22% | setups 20,117, target reached normally 22% | — |
| BTC | setups 2,019, target reached normally 22% | setups 19,454, target reached normally 21% | — |
| SOL | setups 2,166, target reached normally 23% | setups 20,469, target reached normally 21% | — |

**All weeks:** setups 10,459, target reached normally 22%

**All months:** setups 101,713, target reached normally 21%

## Wave alerts (buy near the low, cash out before the close)
Either side at 12-60¢ with 4-13 min left. Buy at the ask + fee, sell when the bid is 12¢ higher, otherwise hold to settlement. Alert when expected profit ≥ 3¢.

| Market | Weeks test | Months test | Proven |
|---|---|---|---|
| DOGE | setups 6,341, target reached normally 58% | setups 45,660, target reached normally 56% | — |
| XRP | setups 6,439, target reached normally 60% | setups 45,705, target reached normally 56% | — |
| ETH | setups 6,194, target reached normally 56% | setups 46,568, target reached normally 56% | — |
| BTC | setups 6,546, target reached normally 58% | setups 48,945, target reached normally 56% | — |
| SOL | setups 6,312, target reached normally 60% | setups 46,069, target reached normally 56% | — |
