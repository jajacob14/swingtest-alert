# Kalshi commodity 15-min model report
Trained 2026-12-10 23:45 ET

Model = Kalshi's own price + what it misses (quote changes, spread, volume, order flow, big-money flow, time left, session, market).
**Weeks** = trained on the older 70% of the last 3 weeks, tested on the newest 30%. **Months** = trained on the 3 weeks, tested on older months it never saw. Edge bets buy at the ask + fee when the model beats it by 4+ pts (≤70¢), held to settlement.
Order-flow coverage: 100% of rows · commodity whale events on file: 48479

| Market | Weeks test | Months test | Proven |
|---|---|---|---|
| GOLD | 398 windows · right 73% vs Kalshi 73% · logloss 0.5427 vs 0.5428 | 4021 windows · right 74% vs Kalshi 74% · logloss 0.5071 vs 0.5071 | — |
| SILVER | 397 windows · right 76% vs Kalshi 76% · logloss 0.4958 vs 0.4948 | 4005 windows · right 74% vs Kalshi 74% · logloss 0.5128 vs 0.5125 | — |
| WTI | 438 windows · right 74% vs Kalshi 74% · logloss 0.5076 vs 0.506 | 4329 windows · right 75% vs Kalshi 75% · logloss 0.504 vs 0.5037 | — |
| BRENT | 448 windows · right 75% vs Kalshi 75% · logloss 0.5004 vs 0.5006 | 2102 windows · right 76% vs Kalshi 76% · logloss 0.4946 vs 0.4948 | — |
| COPPER | 398 windows · right 74% vs Kalshi 75% · logloss 0.4975 vs 0.4989 | 4004 windows · right 76% vs Kalshi 76% · logloss 0.4942 vs 0.4935 | — |
| NATGAS | 438 windows · right 75% vs Kalshi 75% · logloss 0.4779 vs 0.4769 | 4329 windows · right 75% vs Kalshi 75% · logloss 0.5013 vs 0.5005 | — |
| PALLADIUM | 398 windows · right 74% vs Kalshi 74% · logloss 0.5232 vs 0.5233 | 2973 windows · right 75% vs Kalshi 75% · logloss 0.5027 vs 0.503 | — |
| PLATINUM | 398 windows · right 77% vs Kalshi 77% · logloss 0.4658 vs 0.4657 | 3328 windows · right 74% vs Kalshi 74% · logloss 0.51 vs 0.5099 | — |

**All weeks:** 3313 windows · right 75% vs Kalshi 75% · logloss 0.5011 vs 0.5009

**All months:** 29091 windows · right 75% vs Kalshi 75% · logloss 0.5037 vs 0.5035

| Month | Result |
|---|---|
| 2026-09 | 6412 windows · right 74% vs Kalshi 74% · logloss 0.5091 vs 0.5085 |
| 2026-10 | 12146 windows · right 75% vs Kalshi 75% · logloss 0.5056 vs 0.5055 |
| 2026-11 | 10533 windows · right 75% vs Kalshi 75% · logloss 0.498 vs 0.4979 |

Strongest signals: `m_NATGAS` +0.031, `m_PALLADIUM` -0.029, `dmid5` +0.026, `tleft` -0.023, `m_COPPER` -0.016

## Cheap-spike alerts
Contracts at 20¢ or less, 2-13 min left. Buy at the ask + fee, sell at 2x (at least +10¢) if the bid gets there before the close, otherwise hold to settlement. Alert when expected profit ≥ 3¢ per contract.

| Market | Weeks test | Months test | Proven |
|---|---|---|---|
| GOLD | setups 1,623, target reached normally 26% | setups 16,314, target reached normally 21% | — |
| SILVER | setups 1,647, target reached normally 24% | setups 16,255, target reached normally 22% | — |
| WTI | setups 1,695, target reached normally 19% | setups 17,760, target reached normally 20% | — |
| BRENT | setups 2,055, target reached normally 15% | setups 9,472, target reached normally 16% | — |
| COPPER | setups 1,838, target reached normally 19% | setups 18,673, target reached normally 16% | — |
| NATGAS | setups 2,012, target reached normally 15% | setups 18,925, target reached normally 16% | — |
| PALLADIUM | setups 1,641, target reached normally 18% | setups 12,540, target reached normally 15% | — |
| PLATINUM | setups 1,965, target reached normally 18% | setups 14,193, target reached normally 17% | — |

**All weeks:** setups 14,476, target reached normally 19%

**All months:** setups 124,132, target reached normally 18%
