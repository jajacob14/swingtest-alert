# Kalshi commodity 15-min model report
Trained 2026-12-16 00:25 ET

Model = Kalshi's own price + what it misses (quote changes, spread, volume, order flow, big-money flow, time left, session, market).
**Weeks** = trained on the older 70% of the last 3 weeks, tested on the newest 30%. **Months** = trained on the 3 weeks, tested on older months it never saw. Edge bets buy at the ask + fee when the model beats it by 4+ pts (≤70¢), held to settlement.
Order-flow coverage: 100% of rows · commodity whale events on file: 53926

| Market | Weeks test | Months test | Proven |
|---|---|---|---|
| GOLD | 402 windows · right 73% vs Kalshi 73% · logloss 0.5302 vs 0.5318 | 4126 windows · right 75% vs Kalshi 75% · logloss 0.5025 vs 0.502 | — |
| SILVER | 401 windows · right 75% vs Kalshi 75% · logloss 0.5084 vs 0.5086 | 4110 windows · right 74% vs Kalshi 74% · logloss 0.5096 vs 0.509 | — |
| WTI | 425 windows · right 75% vs Kalshi 75% · logloss 0.5107 vs 0.5102 | 4474 windows · right 75% vs Kalshi 75% · logloss 0.5056 vs 0.505 | — |
| BRENT | 448 windows · right 75% vs Kalshi 75% · logloss 0.5012 vs 0.5 | 2416 windows · right 76% vs Kalshi 76% · logloss 0.4953 vs 0.495 | — |
| COPPER | 401 windows · right 75% vs Kalshi 75% · logloss 0.5127 vs 0.5136 | 4109 windows · right 76% vs Kalshi 76% · logloss 0.4963 vs 0.4959 | — |
| NATGAS | 424 windows · right 74% vs Kalshi 75% · logloss 0.5093 vs 0.507 | 4473 windows · right 75% vs Kalshi 75% · logloss 0.4999 vs 0.4994 | — |
| PALLADIUM | 402 windows · right 75% vs Kalshi 75% · logloss 0.4921 vs 0.4937 | 3248 windows · right 75% vs Kalshi 75% · logloss 0.5051 vs 0.5059 | — |
| PLATINUM | 402 windows · right 76% vs Kalshi 76% · logloss 0.4832 vs 0.4823 | 3603 windows · right 74% vs Kalshi 75% · logloss 0.5094 vs 0.5089 | — |

**All weeks:** 3305 windows · right 75% vs Kalshi 75% · logloss 0.506 vs 0.5059

**All months:** 30559 windows · right 75% vs Kalshi 75% · logloss 0.5032 vs 0.5028

| Month | Result |
|---|---|
| 2026-09 | 5563 windows · right 75% vs Kalshi 75% · logloss 0.5056 vs 0.5048 |
| 2026-10 | 12146 windows · right 74% vs Kalshi 75% · logloss 0.5058 vs 0.5055 |
| 2026-11 | 12850 windows · right 75% vs Kalshi 75% · logloss 0.4995 vs 0.4994 |

Strongest signals: `dmid5` +0.031, `m_PALLADIUM` -0.028, `m_NATGAS` +0.028, `m_BRENT` +0.019, `s_EU` +0.014

## Cheap-spike alerts
Contracts at 20¢ or less, 2-13 min left. Buy at the ask + fee, sell at 2x (at least +10¢) if the bid gets there before the close, otherwise hold to settlement. Alert when expected profit ≥ 3¢ per contract.

| Market | Weeks test | Months test | Proven |
|---|---|---|---|
| GOLD | setups 1,629, target reached normally 26% | setups 16,866, target reached normally 20% | — |
| SILVER | setups 1,743, target reached normally 22% | setups 16,872, target reached normally 22% | — |
| WTI | setups 1,651, target reached normally 21% | setups 18,325, target reached normally 21% | — |
| BRENT | setups 1,929, target reached normally 15% | setups 10,961, target reached normally 16% | — |
| COPPER | setups 1,906, target reached normally 22% | setups 19,368, target reached normally 16% | — |
| NATGAS | setups 1,872, target reached normally 17% | setups 19,510, target reached normally 16% | — |
| PALLADIUM | setups 1,679, target reached normally 17% | setups 13,716, target reached normally 15% | — |
| PLATINUM | setups 1,976, target reached normally 19% | setups 15,549, target reached normally 17% | — |

**All weeks:** setups 14,385, target reached normally 20%

**All months:** setups 131,167, target reached normally 18%
