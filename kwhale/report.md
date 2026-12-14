# Kalshi commodity 15-min model report
Trained 2026-12-14 03:22 ET

Model = Kalshi's own price + what it misses (quote changes, spread, volume, order flow, big-money flow, time left, session, market).
**Weeks** = trained on the older 70% of the last 3 weeks, tested on the newest 30%. **Months** = trained on the 3 weeks, tested on older months it never saw. Edge bets buy at the ask + fee when the model beats it by 4+ pts (≤70¢), held to settlement.
Order-flow coverage: 100% of rows · commodity whale events on file: 50800

| Market | Weeks test | Months test | Proven |
|---|---|---|---|
| GOLD | 399 windows · right 74% vs Kalshi 73% · logloss 0.5348 vs 0.534 | 3972 windows · right 75% vs Kalshi 75% · logloss 0.5035 vs 0.5037 | — |
| SILVER | 399 windows · right 75% vs Kalshi 75% · logloss 0.5005 vs 0.5006 | 3956 windows · right 74% vs Kalshi 74% · logloss 0.511 vs 0.511 | — |
| WTI | 433 windows · right 73% vs Kalshi 73% · logloss 0.5268 vs 0.5263 | 4310 windows · right 75% vs Kalshi 75% · logloss 0.5034 vs 0.5033 | — |
| BRENT | 448 windows · right 74% vs Kalshi 75% · logloss 0.5001 vs 0.5003 | 2236 windows · right 76% vs Kalshi 76% · logloss 0.4946 vs 0.495 | — |
| COPPER | 400 windows · right 74% vs Kalshi 74% · logloss 0.517 vs 0.5174 | 3954 windows · right 76% vs Kalshi 76% · logloss 0.4957 vs 0.4956 | — |
| NATGAS | 433 windows · right 74% vs Kalshi 74% · logloss 0.498 vs 0.4972 | 4309 windows · right 75% vs Kalshi 75% · logloss 0.4993 vs 0.4988 | — |
| PALLADIUM | 400 windows · right 74% vs Kalshi 74% · logloss 0.5262 vs 0.5259 | 3078 windows · right 75% vs Kalshi 75% · logloss 0.5017 vs 0.5027 | — |
| PLATINUM | 400 windows · right 77% vs Kalshi 77% · logloss 0.4688 vs 0.4683 | 3433 windows · right 74% vs Kalshi 74% · logloss 0.5081 vs 0.5084 | — |

**All weeks:** 3312 windows · right 74% vs Kalshi 74% · logloss 0.5091 vs 0.5088

**All months:** 29248 windows · right 75% vs Kalshi 75% · logloss 0.5025 vs 0.5026

| Month | Result |
|---|---|
| 2026-09 | 5642 windows · right 75% vs Kalshi 75% · logloss 0.5052 vs 0.5048 |
| 2026-10 | 12146 windows · right 75% vs Kalshi 75% · logloss 0.5052 vs 0.5055 |
| 2026-11 | 11460 windows · right 75% vs Kalshi 75% · logloss 0.4981 vs 0.4982 |

Strongest signals: `m_PALLADIUM` -0.032, `m_NATGAS` +0.028, `dmid5` +0.026, `m_BRENT` +0.021, `m_WTI` +0.019

## Cheap-spike alerts
Contracts at 20¢ or less, 2-13 min left. Buy at the ask + fee, sell at 2x (at least +10¢) if the bid gets there before the close, otherwise hold to settlement. Alert when expected profit ≥ 3¢ per contract.

| Market | Weeks test | Months test | Proven |
|---|---|---|---|
| GOLD | setups 1,687, target reached normally 25% | setups 16,215, target reached normally 20% | — |
| SILVER | setups 1,711, target reached normally 22% | setups 16,219, target reached normally 22% | — |
| WTI | setups 1,628, target reached normally 22% | setups 17,674, target reached normally 21% | — |
| BRENT | setups 1,971, target reached normally 16% | setups 10,113, target reached normally 17% | — |
| COPPER | setups 1,853, target reached normally 20% | setups 18,612, target reached normally 16% | — |
| NATGAS | setups 1,987, target reached normally 17% | setups 18,772, target reached normally 16% | — |
| PALLADIUM | setups 1,645, target reached normally 19% | setups 12,988, target reached normally 15% | — |
| PLATINUM | setups 2,014, target reached normally 19% | setups 14,732, target reached normally 17% | — |

**All weeks:** setups 14,496, target reached normally 20%

**All months:** setups 125,325, target reached normally 18%
