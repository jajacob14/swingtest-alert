# Kalshi commodity 15-min model report
Trained 2026-12-12 10:12 ET

Model = Kalshi's own price + what it misses (quote changes, spread, volume, order flow, big-money flow, time left, session, market).
**Weeks** = trained on the older 70% of the last 3 weeks, tested on the newest 30%. **Months** = trained on the 3 weeks, tested on older months it never saw. Edge bets buy at the ask + fee when the model beats it by 4+ pts (≤70¢), held to settlement.
Order-flow coverage: 100% of rows · commodity whale events on file: 50162

| Market | Weeks test | Months test | Proven |
|---|---|---|---|
| GOLD | 400 windows · right 74% vs Kalshi 74% · logloss 0.5261 vs 0.5262 | 4040 windows · right 74% vs Kalshi 74% · logloss 0.5058 vs 0.5059 | — |
| SILVER | 400 windows · right 76% vs Kalshi 76% · logloss 0.4984 vs 0.4979 | 4023 windows · right 74% vs Kalshi 74% · logloss 0.5114 vs 0.5114 | — |
| WTI | 433 windows · right 72% vs Kalshi 72% · logloss 0.5309 vs 0.5299 | 4354 windows · right 75% vs Kalshi 75% · logloss 0.5044 vs 0.5044 | — |
| BRENT | 448 windows · right 74% vs Kalshi 74% · logloss 0.5111 vs 0.5108 | 2199 windows · right 76% vs Kalshi 75% · logloss 0.4954 vs 0.4958 | — |
| COPPER | 400 windows · right 74% vs Kalshi 74% · logloss 0.5042 vs 0.5037 | 4022 windows · right 76% vs Kalshi 76% · logloss 0.4943 vs 0.4942 | — |
| NATGAS | 432 windows · right 74% vs Kalshi 74% · logloss 0.4915 vs 0.4912 | 4354 windows · right 75% vs Kalshi 75% · logloss 0.4987 vs 0.4985 | — |
| PALLADIUM | 400 windows · right 74% vs Kalshi 74% · logloss 0.5213 vs 0.5212 | 3042 windows · right 75% vs Kalshi 75% · logloss 0.502 vs 0.5029 | — |
| PLATINUM | 400 windows · right 77% vs Kalshi 78% · logloss 0.4595 vs 0.4585 | 3397 windows · right 74% vs Kalshi 74% · logloss 0.5088 vs 0.5089 | — |

**All weeks:** 3313 windows · right 74% vs Kalshi 74% · logloss 0.5057 vs 0.5053

**All months:** 29431 windows · right 75% vs Kalshi 75% · logloss 0.5029 vs 0.503

| Month | Result |
|---|---|
| 2026-09 | 6116 windows · right 75% vs Kalshi 75% · logloss 0.5067 vs 0.5064 |
| 2026-10 | 12146 windows · right 75% vs Kalshi 75% · logloss 0.5052 vs 0.5055 |
| 2026-11 | 11169 windows · right 75% vs Kalshi 75% · logloss 0.498 vs 0.4983 |

Strongest signals: `m_PALLADIUM` -0.028, `dmid5` +0.027, `m_NATGAS` +0.026, `tleft` -0.021, `s_ASIA` -0.017

## Cheap-spike alerts
Contracts at 20¢ or less, 2-13 min left. Buy at the ask + fee, sell at 2x (at least +10¢) if the bid gets there before the close, otherwise hold to settlement. Alert when expected profit ≥ 3¢ per contract.

| Market | Weeks test | Months test | Proven |
|---|---|---|---|
| GOLD | setups 1,657, target reached normally 24% | setups 16,443, target reached normally 20% | — |
| SILVER | setups 1,685, target reached normally 23% | setups 16,394, target reached normally 22% | — |
| WTI | setups 1,653, target reached normally 21% | setups 17,829, target reached normally 20% | — |
| BRENT | setups 2,004, target reached normally 16% | setups 9,929, target reached normally 16% | — |
| COPPER | setups 1,862, target reached normally 19% | setups 18,831, target reached normally 16% | — |
| NATGAS | setups 1,972, target reached normally 16% | setups 18,973, target reached normally 16% | — |
| PALLADIUM | setups 1,632, target reached normally 18% | setups 12,864, target reached normally 15% | — |
| PLATINUM | setups 2,009, target reached normally 18% | setups 14,575, target reached normally 17% | — |

**All weeks:** setups 14,474, target reached normally 19%

**All months:** setups 125,838, target reached normally 18%
