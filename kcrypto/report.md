# Kalshi crypto 15-min model report
Trained 2026-12-17 17:57 ET

Model = Kalshi's own price + what it misses (quote changes, spread, volume, order flow, big-money flow, time left, session, market).
**Weeks** = trained on the older 70% of the last 3 weeks, tested on the newest 30%. **Months** = trained on the 3 weeks, tested on older months it never saw. Edge bets buy at the ask + fee when the model beats it by 4+ pts (≤70¢), held to settlement.
Order-flow coverage: 0% of rows · commodity whale events on file: 932983

| Market | Weeks test | Months test | Proven |
|---|---|---|---|
| DOGE | 598 windows · right 73% vs Kalshi 73% · logloss 0.5343 vs 0.5344 · edge bets 5: won 20%, ROI -62% | 5061 windows · right 75% vs Kalshi 76% · logloss 0.4961 vs 0.494 · edge bets 1: won 0%, ROI -100% | — |
| XRP | 598 windows · right 76% vs Kalshi 76% · logloss 0.4858 vs 0.4872 · edge bets 17: won 59%, ROI +16% | 5062 windows · right 76% vs Kalshi 75% · logloss 0.4968 vs 0.4964 | — |
| ETH | 597 windows · right 76% vs Kalshi 76% · logloss 0.4909 vs 0.4899 · edge bets 84: won 54%, ROI +1% | 5061 windows · right 76% vs Kalshi 76% · logloss 0.4955 vs 0.4952 | — |
| BTC | 598 windows · right 76% vs Kalshi 76% · logloss 0.4864 vs 0.4867 · edge bets 9: won 67%, ROI +5% | 5065 windows · right 74% vs Kalshi 74% · logloss 0.5107 vs 0.5083 · edge bets 18: won 50%, ROI -15% | — |
| SOL | 597 windows · right 74% vs Kalshi 74% · logloss 0.5149 vs 0.5133 · edge bets 2: won 100%, ROI +72% | 5063 windows · right 75% vs Kalshi 75% · logloss 0.4972 vs 0.4959 · edge bets 1: won 0%, ROI -100% | — |

**All weeks:** 2988 windows · right 75% vs Kalshi 75% · logloss 0.5025 vs 0.5024 · edge bets 117: won 55%, ROI +2%

**All months:** 25312 windows · right 75% vs Kalshi 75% · logloss 0.4993 vs 0.498 · edge bets 20: won 45%, ROI -23%

| Month | Result |
|---|---|
| 2026-09 | 3483 windows · right 77% vs Kalshi 77% · logloss 0.4677 vs 0.4669 · edge bets 2: won 50%, ROI -26% |
| 2026-10 | 9530 windows · right 75% vs Kalshi 75% · logloss 0.4978 vs 0.4969 · edge bets 10: won 40%, ROI -31% |
| 2026-11 | 12299 windows · right 74% vs Kalshi 75% · logloss 0.5097 vs 0.5079 · edge bets 8: won 50%, ROI -13% |

Strongest signals: `s_ASIA` +0.027, `s_US` -0.026, `ext` +0.019, `dmid5` +0.017, `svz` -0.017

## Cheap-spike alerts
Contracts at 20¢ or less, 2-13 min left. Buy at the ask + fee, sell at 2x (at least +10¢) if the bid gets there before the close, otherwise hold to settlement. Alert when expected profit ≥ 3¢ per contract.

| Market | Weeks test | Months test | Proven |
|---|---|---|---|
| DOGE | setups 2,208, target reached normally 25% | setups 21,687, target reached normally 22% | — |
| XRP | setups 2,237, target reached normally 22% | setups 21,827, target reached normally 22% | — |
| ETH | setups 2,331, target reached normally 21% | setups 21,032, target reached normally 22% | — |
| BTC | setups 2,212, target reached normally 19% | setups 20,340, target reached normally 21% | — |
| SOL | setups 2,246, target reached normally 22% | setups 21,367, target reached normally 22% | — |

**All weeks:** setups 11,234, target reached normally 22%

**All months:** setups 106,253, target reached normally 22%

## Wave alerts (buy near the low, cash out before the close)
Either side at 12-60¢ with 4-13 min left. Buy at the ask + fee, sell when the bid is 12¢ higher, otherwise hold to settlement. Alert when expected profit ≥ 3¢.

| Market | Weeks test | Months test | Proven |
|---|---|---|---|
| DOGE | setups 6,189, target reached normally 58% | setups 48,341, target reached normally 56% | — |
| XRP | setups 6,112, target reached normally 57% | setups 47,949, target reached normally 56% | — |
| ETH | setups 5,895, target reached normally 55% | setups 49,002, target reached normally 56% | — |
| BTC | setups 6,192, target reached normally 56% | setups 51,255, target reached normally 56% | — |
| SOL | setups 6,208, target reached normally 59% | setups 48,509, target reached normally 56% | — |
