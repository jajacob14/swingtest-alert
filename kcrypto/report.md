# Kalshi crypto 15-min model report
Trained 2026-12-17 00:07 ET

Model = Kalshi's own price + what it misses (quote changes, spread, volume, order flow, big-money flow, time left, session, market).
**Weeks** = trained on the older 70% of the last 3 weeks, tested on the newest 30%. **Months** = trained on the 3 weeks, tested on older months it never saw. Edge bets buy at the ask + fee when the model beats it by 4+ pts (≤70¢), held to settlement.
Order-flow coverage: 0% of rows · commodity whale events on file: 916188

| Market | Weeks test | Months test | Proven |
|---|---|---|---|
| DOGE | 598 windows · right 73% vs Kalshi 73% · logloss 0.5334 vs 0.5334 · edge bets 5: won 60%, ROI -9% | 5022 windows · right 75% vs Kalshi 76% · logloss 0.4958 vs 0.494 · edge bets 1: won 0%, ROI -100% | — |
| XRP | 597 windows · right 75% vs Kalshi 75% · logloss 0.4993 vs 0.4996 · edge bets 4: won 50%, ROI -14% | 5022 windows · right 76% vs Kalshi 76% · logloss 0.4959 vs 0.4956 | — |
| ETH | 597 windows · right 76% vs Kalshi 76% · logloss 0.494 vs 0.4935 · edge bets 27: won 48%, ROI -10% | 5022 windows · right 76% vs Kalshi 76% · logloss 0.4958 vs 0.4956 | — |
| BTC | 598 windows · right 77% vs Kalshi 76% · logloss 0.4841 vs 0.4853 · edge bets 14: won 79%, ROI +24% | 5026 windows · right 74% vs Kalshi 74% · logloss 0.5106 vs 0.5083 · edge bets 36: won 50%, ROI -13% | — |
| SOL | 598 windows · right 73% vs Kalshi 73% · logloss 0.5253 vs 0.523 · edge bets 1: won 100%, ROI +49% | 5024 windows · right 75% vs Kalshi 75% · logloss 0.4966 vs 0.4956 · edge bets 1: won 0%, ROI -100% | — |

**All weeks:** 2988 windows · right 75% vs Kalshi 75% · logloss 0.5072 vs 0.507 · edge bets 51: won 59%, ROI +2%

**All months:** 25116 windows · right 75% vs Kalshi 75% · logloss 0.499 vs 0.4979 · edge bets 38: won 47%, ROI -17%

| Month | Result |
|---|---|
| 2026-09 | 3602 windows · right 77% vs Kalshi 77% · logloss 0.4681 vs 0.4674 · edge bets 4: won 75%, ROI +30% |
| 2026-10 | 9530 windows · right 75% vs Kalshi 75% · logloss 0.4978 vs 0.4969 · edge bets 18: won 56%, ROI -1% |
| 2026-11 | 11984 windows · right 74% vs Kalshi 75% · logloss 0.5096 vs 0.5081 · edge bets 16: won 31%, ROI -47% |

Strongest signals: `s_US` -0.026, `s_ASIA` +0.025, `ext` +0.020, `svz` -0.019, `dmid5` +0.016

## Cheap-spike alerts
Contracts at 20¢ or less, 2-13 min left. Buy at the ask + fee, sell at 2x (at least +10¢) if the bid gets there before the close, otherwise hold to settlement. Alert when expected profit ≥ 3¢ per contract.

| Market | Weeks test | Months test | Proven |
|---|---|---|---|
| DOGE | setups 2,237, target reached normally 25% | setups 21,548, target reached normally 22% | — |
| XRP | setups 2,231, target reached normally 23% | setups 21,680, target reached normally 22% | — |
| ETH | setups 2,330, target reached normally 21% | setups 20,901, target reached normally 22% | — |
| BTC | setups 2,222, target reached normally 20% | setups 20,211, target reached normally 21% | — |
| SOL | setups 2,253, target reached normally 23% | setups 21,217, target reached normally 22% | — |

**All weeks:** setups 11,273, target reached normally 22%

**All months:** setups 105,557, target reached normally 22%

## Wave alerts (buy near the low, cash out before the close)
Either side at 12-60¢ with 4-13 min left. Buy at the ask + fee, sell when the bid is 12¢ higher, otherwise hold to settlement. Alert when expected profit ≥ 3¢.

| Market | Weeks test | Months test | Proven |
|---|---|---|---|
| DOGE | setups 6,154, target reached normally 58% | setups 47,898, target reached normally 56% | — |
| XRP | setups 6,180, target reached normally 57% | setups 47,532, target reached normally 56% | — |
| ETH | setups 5,862, target reached normally 55% | setups 48,559, target reached normally 56% | — |
| BTC | setups 6,173, target reached normally 56% | setups 50,818, target reached normally 56% | — |
| SOL | setups 6,148, target reached normally 59% | setups 48,113, target reached normally 56% | — |
