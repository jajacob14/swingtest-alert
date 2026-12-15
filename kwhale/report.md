# Kalshi commodity 15-min model report
Trained 2026-12-15 13:59 ET

Model = Kalshi's own price + what it misses (quote changes, spread, volume, order flow, big-money flow, time left, session, market).
**Weeks** = trained on the older 70% of the last 3 weeks, tested on the newest 30%. **Months** = trained on the 3 weeks, tested on older months it never saw. Edge bets buy at the ask + fee when the model beats it by 4+ pts (≤70¢), held to settlement.
Order-flow coverage: 100% of rows · commodity whale events on file: 53544

| Market | Weeks test | Months test | Proven |
|---|---|---|---|
| GOLD | 403 windows · right 73% vs Kalshi 73% · logloss 0.5425 vs 0.5449 | 4105 windows · right 74% vs Kalshi 75% · logloss 0.5035 vs 0.503 | — |
| SILVER | 402 windows · right 75% vs Kalshi 75% · logloss 0.5043 vs 0.5039 | 4089 windows · right 74% vs Kalshi 74% · logloss 0.5103 vs 0.5099 | — |
| WTI | 426 windows · right 75% vs Kalshi 75% · logloss 0.5101 vs 0.5091 | 4448 windows · right 75% vs Kalshi 75% · logloss 0.5047 vs 0.5041 | — |
| BRENT | 446 windows · right 75% vs Kalshi 75% · logloss 0.497 vs 0.496 | 2374 windows · right 76% vs Kalshi 76% · logloss 0.4955 vs 0.4953 | — |
| COPPER | 402 windows · right 74% vs Kalshi 74% · logloss 0.5155 vs 0.5163 | 4087 windows · right 76% vs Kalshi 76% · logloss 0.4957 vs 0.4953 | — |
| NATGAS | 425 windows · right 74% vs Kalshi 74% · logloss 0.5115 vs 0.5088 | 4447 windows · right 75% vs Kalshi 75% · logloss 0.4992 vs 0.4989 | — |
| PALLADIUM | 403 windows · right 76% vs Kalshi 76% · logloss 0.4907 vs 0.4914 | 3211 windows · right 75% vs Kalshi 75% · logloss 0.5046 vs 0.5054 | — |
| PLATINUM | 402 windows · right 76% vs Kalshi 76% · logloss 0.4828 vs 0.4816 | 3566 windows · right 74% vs Kalshi 74% · logloss 0.5092 vs 0.509 | — |

**All weeks:** 3309 windows · right 75% vs Kalshi 75% · logloss 0.5068 vs 0.5065

**All months:** 30327 windows · right 75% vs Kalshi 75% · logloss 0.503 vs 0.5028

| Month | Result |
|---|---|
| 2026-09 | 5642 windows · right 75% vs Kalshi 75% · logloss 0.5056 vs 0.5048 |
| 2026-10 | 12146 windows · right 75% vs Kalshi 75% · logloss 0.5056 vs 0.5055 |
| 2026-11 | 12539 windows · right 75% vs Kalshi 75% · logloss 0.4993 vs 0.4991 |

Strongest signals: `dmid5` +0.027, `m_NATGAS` +0.027, `m_PALLADIUM` -0.026, `m_BRENT` +0.020, `s_EU` +0.015

## Cheap-spike alerts
Contracts at 20¢ or less, 2-13 min left. Buy at the ask + fee, sell at 2x (at least +10¢) if the bid gets there before the close, otherwise hold to settlement. Alert when expected profit ≥ 3¢ per contract.

| Market | Weeks test | Months test | Proven |
|---|---|---|---|
| GOLD | setups 1,662, target reached normally 26% | setups 16,765, target reached normally 20% | — |
| SILVER | setups 1,769, target reached normally 22% | setups 16,783, target reached normally 22% | — |
| WTI | setups 1,669, target reached normally 21% | setups 18,230, target reached normally 21% | — |
| BRENT | setups 1,928, target reached normally 14% | setups 10,772, target reached normally 16% | — |
| COPPER | setups 1,886, target reached normally 21% | setups 19,260, target reached normally 16% | — |
| NATGAS | setups 1,857, target reached normally 17% | setups 19,403, target reached normally 16% | — |
| PALLADIUM | setups 1,730, target reached normally 18% | setups 13,543, target reached normally 15% | — |
| PLATINUM | setups 1,990, target reached normally 19% | setups 15,350, target reached normally 17% | — |

**All weeks:** setups 14,491, target reached normally 20%

**All months:** setups 130,106, target reached normally 18%
