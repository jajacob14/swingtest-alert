# Kalshi commodity 15-min model report
Trained 2026-12-10 12:12 ET

Model = Kalshi's own price + what it misses (quote changes, spread, volume, order flow, big-money flow, time left, session, market).
**Weeks** = trained on the older 70% of the last 3 weeks, tested on the newest 30%. **Months** = trained on the 3 weeks, tested on older months it never saw. Edge bets buy at the ask + fee when the model beats it by 4+ pts (≤70¢), held to settlement.
Order-flow coverage: 100% of rows · commodity whale events on file: 47610

| Market | Weeks test | Months test | Proven |
|---|---|---|---|
| GOLD | 399 windows · right 74% vs Kalshi 74% · logloss 0.5284 vs 0.5288 | 4005 windows · right 74% vs Kalshi 74% · logloss 0.5063 vs 0.5063 | — |
| SILVER | 399 windows · right 76% vs Kalshi 76% · logloss 0.4939 vs 0.4937 | 3989 windows · right 74% vs Kalshi 74% · logloss 0.5127 vs 0.5123 | — |
| WTI | 439 windows · right 74% vs Kalshi 74% · logloss 0.5115 vs 0.5107 | 4308 windows · right 75% vs Kalshi 75% · logloss 0.5043 vs 0.5039 | — |
| BRENT | 444 windows · right 74% vs Kalshi 74% · logloss 0.5097 vs 0.5107 | 2055 windows · right 76% vs Kalshi 76% · logloss 0.4958 vs 0.4957 | — |
| COPPER | 399 windows · right 76% vs Kalshi 76% · logloss 0.487 vs 0.488 | 3987 windows · right 76% vs Kalshi 76% · logloss 0.4938 vs 0.493 | — |
| NATGAS | 439 windows · right 75% vs Kalshi 75% · logloss 0.4826 vs 0.4816 | 4308 windows · right 75% vs Kalshi 75% · logloss 0.5015 vs 0.5009 | — |
| PALLADIUM | 400 windows · right 74% vs Kalshi 74% · logloss 0.5209 vs 0.5213 | 2931 windows · right 75% vs Kalshi 75% · logloss 0.5015 vs 0.5016 | — |
| PLATINUM | 399 windows · right 78% vs Kalshi 78% · logloss 0.4599 vs 0.4601 | 3286 windows · right 74% vs Kalshi 74% · logloss 0.5085 vs 0.5084 | — |

**All weeks:** 3318 windows · right 75% vs Kalshi 75% · logloss 0.4994 vs 0.4995

**All months:** 28869 windows · right 75% vs Kalshi 75% · logloss 0.5034 vs 0.5031

| Month | Result |
|---|---|
| 2026-09 | 6541 windows · right 75% vs Kalshi 74% · logloss 0.5087 vs 0.5081 |
| 2026-10 | 12146 windows · right 75% vs Kalshi 75% · logloss 0.5056 vs 0.5055 |
| 2026-11 | 10182 windows · right 75% vs Kalshi 75% · logloss 0.4972 vs 0.4969 |

Strongest signals: `m_PALLADIUM` -0.027, `dmid5` +0.026, `m_NATGAS` +0.026, `tleft` -0.024, `m_BRENT` +0.018

## Cheap-spike alerts
Contracts at 20¢ or less, 2-13 min left. Buy at the ask + fee, sell at 2x (at least +10¢) if the bid gets there before the close, otherwise hold to settlement. Alert when expected profit ≥ 3¢ per contract.

| Market | Weeks test | Months test | Proven |
|---|---|---|---|
| GOLD | setups 1,647, target reached normally 24% | setups 16,267, target reached normally 21% | — |
| SILVER | setups 1,672, target reached normally 24% | setups 16,192, target reached normally 21% | — |
| WTI | setups 1,680, target reached normally 19% | setups 17,672, target reached normally 20% | — |
| BRENT | setups 2,032, target reached normally 16% | setups 9,238, target reached normally 16% | — |
| COPPER | setups 1,859, target reached normally 19% | setups 18,598, target reached normally 15% | — |
| NATGAS | setups 1,979, target reached normally 15% | setups 18,845, target reached normally 16% | — |
| PALLADIUM | setups 1,672, target reached normally 19% | setups 12,368, target reached normally 15% | — |
| PLATINUM | setups 1,979, target reached normally 18% | setups 13,988, target reached normally 17% | — |

**All weeks:** setups 14,520, target reached normally 19%

**All months:** setups 123,168, target reached normally 18%
