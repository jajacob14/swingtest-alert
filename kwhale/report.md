# Kalshi commodity 15-min model report
Trained 2026-12-15 02:27 ET

Model = Kalshi's own price + what it misses (quote changes, spread, volume, order flow, big-money flow, time left, session, market).
**Weeks** = trained on the older 70% of the last 3 weeks, tested on the newest 30%. **Months** = trained on the 3 weeks, tested on older months it never saw. Edge bets buy at the ask + fee when the model beats it by 4+ pts (≤70¢), held to settlement.
Order-flow coverage: 100% of rows · commodity whale events on file: 52617

| Market | Weeks test | Months test | Proven |
|---|---|---|---|
| GOLD | 400 windows · right 74% vs Kalshi 74% · logloss 0.5228 vs 0.524 | 4059 windows · right 75% vs Kalshi 75% · logloss 0.5035 vs 0.5032 | — |
| SILVER | 400 windows · right 76% vs Kalshi 76% · logloss 0.4876 vs 0.4869 | 4043 windows · right 74% vs Kalshi 74% · logloss 0.5094 vs 0.5093 | — |
| WTI | 428 windows · right 74% vs Kalshi 75% · logloss 0.5119 vs 0.5106 | 4402 windows · right 75% vs Kalshi 75% · logloss 0.5044 vs 0.504 | — |
| BRENT | 450 windows · right 76% vs Kalshi 75% · logloss 0.4928 vs 0.4926 | 2328 windows · right 76% vs Kalshi 76% · logloss 0.4951 vs 0.4952 | — |
| COPPER | 401 windows · right 73% vs Kalshi 74% · logloss 0.5131 vs 0.5129 | 4041 windows · right 76% vs Kalshi 76% · logloss 0.4952 vs 0.4949 | — |
| NATGAS | 428 windows · right 75% vs Kalshi 75% · logloss 0.5049 vs 0.4995 | 4401 windows · right 75% vs Kalshi 75% · logloss 0.4995 vs 0.499 | — |
| PALLADIUM | 400 windows · right 75% vs Kalshi 75% · logloss 0.5032 vs 0.5035 | 3165 windows · right 75% vs Kalshi 75% · logloss 0.5027 vs 0.5036 | — |
| PLATINUM | 401 windows · right 76% vs Kalshi 76% · logloss 0.476 vs 0.475 | 3520 windows · right 74% vs Kalshi 75% · logloss 0.5078 vs 0.5077 | — |

**All weeks:** 3308 windows · right 75% vs Kalshi 75% · logloss 0.5016 vs 0.5007

**All months:** 29959 windows · right 75% vs Kalshi 75% · logloss 0.5025 vs 0.5023

| Month | Result |
|---|---|
| 2026-09 | 5642 windows · right 75% vs Kalshi 75% · logloss 0.5055 vs 0.5048 |
| 2026-10 | 12146 windows · right 75% vs Kalshi 75% · logloss 0.5055 vs 0.5055 |
| 2026-11 | 12171 windows · right 75% vs Kalshi 75% · logloss 0.4978 vs 0.4979 |

Strongest signals: `dmid5` +0.028, `m_NATGAS` +0.026, `m_PALLADIUM` -0.025, `s_EU` +0.021, `m_BRENT` +0.020

## Cheap-spike alerts
Contracts at 20¢ or less, 2-13 min left. Buy at the ask + fee, sell at 2x (at least +10¢) if the bid gets there before the close, otherwise hold to settlement. Alert when expected profit ≥ 3¢ per contract.

| Market | Weeks test | Months test | Proven |
|---|---|---|---|
| GOLD | setups 1,663, target reached normally 25% | setups 16,592, target reached normally 20% | — |
| SILVER | setups 1,784, target reached normally 22% | setups 16,613, target reached normally 22% | — |
| WTI | setups 1,681, target reached normally 21% | setups 18,028, target reached normally 21% | — |
| BRENT | setups 1,950, target reached normally 14% | setups 10,525, target reached normally 17% | — |
| COPPER | setups 1,863, target reached normally 20% | setups 19,012, target reached normally 16% | — |
| NATGAS | setups 1,947, target reached normally 17% | setups 19,194, target reached normally 16% | — |
| PALLADIUM | setups 1,686, target reached normally 18% | setups 13,368, target reached normally 15% | — |
| PLATINUM | setups 2,023, target reached normally 19% | setups 15,161, target reached normally 17% | — |

**All weeks:** setups 14,597, target reached normally 19%

**All months:** setups 128,493, target reached normally 18%
