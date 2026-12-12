# Kalshi commodity 15-min model report
Trained 2026-12-11 22:45 ET

Model = Kalshi's own price + what it misses (quote changes, spread, volume, order flow, big-money flow, time left, session, market).
**Weeks** = trained on the older 70% of the last 3 weeks, tested on the newest 30%. **Months** = trained on the 3 weeks, tested on older months it never saw. Edge bets buy at the ask + fee when the model beats it by 4+ pts (≤70¢), held to settlement.
Order-flow coverage: 100% of rows · commodity whale events on file: 50079

| Market | Weeks test | Months test | Proven |
|---|---|---|---|
| GOLD | 402 windows · right 74% vs Kalshi 74% · logloss 0.5263 vs 0.5263 | 4040 windows · right 74% vs Kalshi 74% · logloss 0.5057 vs 0.5059 | — |
| SILVER | 402 windows · right 76% vs Kalshi 76% · logloss 0.4978 vs 0.4973 | 4023 windows · right 74% vs Kalshi 74% · logloss 0.5114 vs 0.5114 | — |
| WTI | 429 windows · right 72% vs Kalshi 72% · logloss 0.5306 vs 0.5295 | 4371 windows · right 75% vs Kalshi 75% · logloss 0.5054 vs 0.5053 | — |
| BRENT | 443 windows · right 73% vs Kalshi 73% · logloss 0.5156 vs 0.5154 | 2194 windows · right 76% vs Kalshi 75% · logloss 0.4951 vs 0.4956 | — |
| COPPER | 402 windows · right 74% vs Kalshi 74% · logloss 0.5027 vs 0.5022 | 4022 windows · right 76% vs Kalshi 76% · logloss 0.4943 vs 0.4942 | — |
| NATGAS | 430 windows · right 74% vs Kalshi 74% · logloss 0.4917 vs 0.4916 | 4370 windows · right 75% vs Kalshi 75% · logloss 0.4988 vs 0.4987 | — |
| PALLADIUM | 402 windows · right 74% vs Kalshi 74% · logloss 0.5198 vs 0.5196 | 3042 windows · right 75% vs Kalshi 75% · logloss 0.502 vs 0.5029 | — |
| PLATINUM | 402 windows · right 77% vs Kalshi 78% · logloss 0.4583 vs 0.4571 | 3397 windows · right 74% vs Kalshi 74% · logloss 0.5088 vs 0.5089 | — |

**All weeks:** 3312 windows · right 74% vs Kalshi 74% · logloss 0.5057 vs 0.5052

**All months:** 29459 windows · right 75% vs Kalshi 75% · logloss 0.503 vs 0.5031

| Month | Result |
|---|---|
| 2026-09 | 6159 windows · right 75% vs Kalshi 75% · logloss 0.5074 vs 0.5071 |
| 2026-10 | 12146 windows · right 75% vs Kalshi 75% · logloss 0.5052 vs 0.5055 |
| 2026-11 | 11154 windows · right 75% vs Kalshi 75% · logloss 0.498 vs 0.4983 |

Strongest signals: `m_PALLADIUM` -0.028, `m_NATGAS` +0.028, `dmid5` +0.027, `tleft` -0.022, `s_ASIA` -0.017

## Cheap-spike alerts
Contracts at 20¢ or less, 2-13 min left. Buy at the ask + fee, sell at 2x (at least +10¢) if the bid gets there before the close, otherwise hold to settlement. Alert when expected profit ≥ 3¢ per contract.

| Market | Weeks test | Months test | Proven |
|---|---|---|---|
| GOLD | setups 1,663, target reached normally 24% | setups 16,443, target reached normally 20% | — |
| SILVER | setups 1,695, target reached normally 23% | setups 16,394, target reached normally 22% | — |
| WTI | setups 1,650, target reached normally 21% | setups 17,914, target reached normally 21% | — |
| BRENT | setups 1,992, target reached normally 17% | setups 9,918, target reached normally 17% | — |
| COPPER | setups 1,869, target reached normally 19% | setups 18,831, target reached normally 16% | — |
| NATGAS | setups 1,963, target reached normally 16% | setups 19,064, target reached normally 16% | — |
| PALLADIUM | setups 1,648, target reached normally 18% | setups 12,864, target reached normally 15% | — |
| PLATINUM | setups 2,024, target reached normally 18% | setups 14,575, target reached normally 17% | — |

**All weeks:** setups 14,504, target reached normally 19%

**All months:** setups 126,003, target reached normally 18%
