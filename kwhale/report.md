# Kalshi commodity 15-min model report
Trained 2026-11-30 07:37 ET

Model = Kalshi's own price + what it misses (quote changes, spread, volume, order flow, big-money flow, time left, session, market).
**Weeks** = trained on the older 70% of the last 3 weeks, tested on the newest 30%. **Months** = trained on the 3 weeks, tested on older months it never saw. Edge bets buy at the ask + fee when the model beats it by 4+ pts (≤70¢), held to settlement.
Order-flow coverage: 100% of rows · commodity whale events on file: 32854

| Market | Weeks test | Months test | Proven |
|---|---|---|---|
| GOLD | 390 windows · right 76% vs Kalshi 76% · logloss 0.4789 vs 0.4779 | 3646 windows · right 74% vs Kalshi 74% · logloss 0.5071 vs 0.506 | — |
| SILVER | 390 windows · right 76% vs Kalshi 76% · logloss 0.4847 vs 0.4852 | 3630 windows · right 74% vs Kalshi 74% · logloss 0.5113 vs 0.5115 | — |
| WTI | 458 windows · right 72% vs Kalshi 72% · logloss 0.5387 vs 0.5372 | 3883 windows · right 75% vs Kalshi 75% · logloss 0.5063 vs 0.5063 | — |
| BRENT | 458 windows · right 73% vs Kalshi 73% · logloss 0.529 vs 0.5291 · edge bets 2: won 50%, ROI +5% | 1261 windows · right 76% vs Kalshi 76% · logloss 0.4972 vs 0.4967 · edge bets 2: won 50%, ROI -4% | — |
| COPPER | 390 windows · right 73% vs Kalshi 73% · logloss 0.5096 vs 0.5104 | 3422 windows · right 76% vs Kalshi 76% · logloss 0.4922 vs 0.4917 | — |
| NATGAS | 457 windows · right 76% vs Kalshi 75% · logloss 0.5011 vs 0.5028 · edge bets 5: won 100%, ROI +96% | 3680 windows · right 75% vs Kalshi 75% · logloss 0.4982 vs 0.4969 · edge bets 20: won 40%, ROI -24% | — |
| PALLADIUM | 390 windows · right 75% vs Kalshi 75% · logloss 0.5251 vs 0.5255 | 2201 windows · right 75% vs Kalshi 75% · logloss 0.5004 vs 0.5002 | — |
| PLATINUM | 390 windows · right 75% vs Kalshi 75% · logloss 0.5042 vs 0.5042 | 2556 windows · right 75% vs Kalshi 75% · logloss 0.5059 vs 0.5061 | — |

**All weeks:** 3323 windows · right 74% vs Kalshi 74% · logloss 0.5098 vs 0.5099 · edge bets 7: won 86%, ROI +71%

**All months:** 24279 windows · right 75% vs Kalshi 75% · logloss 0.5029 vs 0.5025 · edge bets 22: won 41%, ROI -22%

| Month | Result |
|---|---|
| 2026-08 | 1249 windows · right 75% vs Kalshi 75% · logloss 0.5026 vs 0.502 |
| 2026-09 | 6734 windows · right 74% vs Kalshi 74% · logloss 0.5087 vs 0.5083 · edge bets 8: won 25%, ROI -53% |
| 2026-10 | 12146 windows · right 75% vs Kalshi 75% · logloss 0.5058 vs 0.5055 · edge bets 14: won 50%, ROI -4% |
| 2026-11 | 4150 windows · right 76% vs Kalshi 76% · logloss 0.4842 vs 0.4836 |

Strongest signals: `s_ASIA` -0.028, `m_NATGAS` +0.027, `tleft` -0.026, `m_BRENT` +0.024, `dmid5` +0.024

## Cheap-spike alerts
Contracts at 20¢ or less, 2-13 min left. Buy at the ask + fee, sell at 2x (at least +10¢) if the bid gets there before the close, otherwise hold to settlement. Alert when expected profit ≥ 3¢ per contract.

| Market | Weeks test | Months test | Proven |
|---|---|---|---|
| GOLD | setups 1,674, target reached normally 20% | setups 14,700, target reached normally 20% | — |
| SILVER | setups 1,666, target reached normally 23% | setups 14,729, target reached normally 22% | — |
| WTI | setups 1,707, target reached normally 22% | setups 15,892, target reached normally 21% | — |
| BRENT | setups 2,059, target reached normally 20% | setups 5,505, target reached normally 15% | — |
| COPPER | setups 1,852, target reached normally 20% | setups 15,650, target reached normally 15% | — |
| NATGAS | setups 1,925, target reached normally 19% | setups 16,428, target reached normally 16% | — |
| PALLADIUM | setups 1,810, target reached normally 20% | setups 8,989, target reached normally 14% | — |
| PLATINUM | setups 1,827, target reached normally 20% | setups 10,558, target reached normally 16% | — |

**All weeks:** setups 14,520, target reached normally 20%

**All months:** setups 102,451, target reached normally 18%
