# Kalshi crypto 15-min model report
Trained 2026-12-18 22:05 ET

Model = Kalshi's own price + what it misses (quote changes, spread, volume, order flow, big-money flow, time left, session, market).
**Weeks** = trained on the older 70% of the last 3 weeks, tested on the newest 30%. **Months** = trained on the 3 weeks, tested on older months it never saw. Edge bets buy at the ask + fee when the model beats it by 4+ pts (≤70¢), held to settlement.
Order-flow coverage: 0% of rows · commodity whale events on file: 963621

| Market | Weeks test | Months test | Proven |
|---|---|---|---|
| DOGE | 598 windows · right 74% vs Kalshi 74% · logloss 0.5306 vs 0.5306 · edge bets 18: won 33%, ROI -38% | 5136 windows · right 75% vs Kalshi 76% · logloss 0.4955 vs 0.4934 · edge bets 3: won 33%, ROI -36% | — |
| XRP | 597 windows · right 77% vs Kalshi 77% · logloss 0.4734 vs 0.4736 · edge bets 14: won 50%, ROI -5% | 5137 windows · right 75% vs Kalshi 75% · logloss 0.4975 vs 0.4971 · edge bets 5: won 60%, ROI +10% | — |
| ETH | 597 windows · right 75% vs Kalshi 76% · logloss 0.4994 vs 0.4976 · edge bets 90: won 50%, ROI -6% | 5136 windows · right 75% vs Kalshi 76% · logloss 0.4963 vs 0.496 · edge bets 5: won 60%, ROI +9% | — |
| BTC | 598 windows · right 75% vs Kalshi 75% · logloss 0.5044 vs 0.503 · edge bets 13: won 69%, ROI +11% | 5141 windows · right 74% vs Kalshi 74% · logloss 0.5114 vs 0.5093 · edge bets 8: won 25%, ROI -58% | — |
| SOL | 598 windows · right 75% vs Kalshi 75% · logloss 0.5012 vs 0.5004 · edge bets 6: won 67%, ROI +17% | 5139 windows · right 75% vs Kalshi 75% · logloss 0.4973 vs 0.4959 · edge bets 7: won 43%, ROI -18% | — |

**All weeks:** 2988 windows · right 75% vs Kalshi 75% · logloss 0.5019 vs 0.5011 · edge bets 141: won 50%, ROI -7%

**All months:** 25689 windows · right 75% vs Kalshi 75% · logloss 0.4997 vs 0.4984 · edge bets 28: won 43%, ROI -22%

| Month | Result |
|---|---|
| 2026-09 | 3295 windows · right 78% vs Kalshi 78% · logloss 0.4667 vs 0.4663 · edge bets 10: won 60%, ROI +9% |
| 2026-10 | 9530 windows · right 75% vs Kalshi 75% · logloss 0.4977 vs 0.4969 · edge bets 5: won 40%, ROI -30% |
| 2026-11 | 12864 windows · right 74% vs Kalshi 75% · logloss 0.5097 vs 0.508 · edge bets 13: won 31%, ROI -44% |

Strongest signals: `s_ASIA` +0.026, `ext` +0.023, `s_US` -0.020, `dmid5` +0.019, `svz` -0.015

## Cheap-spike alerts
Contracts at 20¢ or less, 2-13 min left. Buy at the ask + fee, sell at 2x (at least +10¢) if the bid gets there before the close, otherwise hold to settlement. Alert when expected profit ≥ 3¢ per contract.

| Market | Weeks test | Months test | Proven |
|---|---|---|---|
| DOGE | setups 2,241, target reached normally 24% | setups 21,943, target reached normally 22% | — |
| XRP | setups 2,303, target reached normally 22% | setups 22,078, target reached normally 22% | — |
| ETH | setups 2,340, target reached normally 21% | setups 21,279, target reached normally 22% | — |
| BTC | setups 2,236, target reached normally 20% | setups 20,619, target reached normally 21% | — |
| SOL | setups 2,214, target reached normally 20% | setups 21,637, target reached normally 22% | — |

**All weeks:** setups 11,334, target reached normally 21%

**All months:** setups 107,556, target reached normally 22%

## Wave alerts (buy near the low, cash out before the close)
Either side at 12-60¢ with 4-13 min left. Buy at the ask + fee, sell when the bid is 12¢ higher, otherwise hold to settlement. Alert when expected profit ≥ 3¢.

| Market | Weeks test | Months test | Proven |
|---|---|---|---|
| DOGE | setups 6,107, target reached normally 57% | setups 49,093, target reached normally 56% | — |
| XRP | setups 6,011, target reached normally 55% | setups 48,671, target reached normally 56% | — |
| ETH | setups 5,833, target reached normally 55% | setups 49,795, target reached normally 56% | — |
| BTC | setups 6,124, target reached normally 56% | setups 52,077, target reached normally 56% | — |
| SOL | setups 6,150, target reached normally 57% | setups 49,274, target reached normally 56% | — |
