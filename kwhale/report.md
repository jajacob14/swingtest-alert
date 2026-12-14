# Kalshi commodity 15-min model report
Trained 2026-12-13 21:04 ET

Model = Kalshi's own price + what it misses (quote changes, spread, volume, order flow, big-money flow, time left, session, market).
**Weeks** = trained on the older 70% of the last 3 weeks, tested on the newest 30%. **Months** = trained on the 3 weeks, tested on older months it never saw. Edge bets buy at the ask + fee when the model beats it by 4+ pts (≤70¢), held to settlement.
Order-flow coverage: 100% of rows · commodity whale events on file: 50331

| Market | Weeks test | Months test | Proven |
|---|---|---|---|
| GOLD | 400 windows · right 74% vs Kalshi 74% · logloss 0.5266 vs 0.5267 | 3951 windows · right 75% vs Kalshi 75% · logloss 0.503 vs 0.5032 | — |
| SILVER | 400 windows · right 75% vs Kalshi 75% · logloss 0.4991 vs 0.4988 | 3935 windows · right 74% vs Kalshi 74% · logloss 0.5106 vs 0.5107 | — |
| WTI | 432 windows · right 73% vs Kalshi 73% · logloss 0.5283 vs 0.5273 | 4288 windows · right 75% vs Kalshi 75% · logloss 0.5035 vs 0.5035 | — |
| BRENT | 448 windows · right 74% vs Kalshi 74% · logloss 0.5036 vs 0.5034 | 2211 windows · right 76% vs Kalshi 76% · logloss 0.4944 vs 0.495 | — |
| COPPER | 400 windows · right 74% vs Kalshi 74% · logloss 0.5074 vs 0.5077 | 3934 windows · right 76% vs Kalshi 76% · logloss 0.4952 vs 0.4951 | — |
| NATGAS | 433 windows · right 75% vs Kalshi 75% · logloss 0.4865 vs 0.4859 | 4288 windows · right 75% vs Kalshi 75% · logloss 0.4996 vs 0.4993 | — |
| PALLADIUM | 399 windows · right 74% vs Kalshi 74% · logloss 0.5227 vs 0.5225 | 3053 windows · right 75% vs Kalshi 75% · logloss 0.5013 vs 0.5023 | — |
| PLATINUM | 400 windows · right 77% vs Kalshi 77% · logloss 0.4577 vs 0.4566 | 3408 windows · right 75% vs Kalshi 74% · logloss 0.5083 vs 0.5085 | — |

**All weeks:** 3312 windows · right 74% vs Kalshi 74% · logloss 0.5042 vs 0.5038

**All months:** 29068 windows · right 75% vs Kalshi 75% · logloss 0.5023 vs 0.5024

| Month | Result |
|---|---|
| 2026-09 | 5662 windows · right 75% vs Kalshi 75% · logloss 0.5051 vs 0.5048 |
| 2026-10 | 12146 windows · right 75% vs Kalshi 75% · logloss 0.5052 vs 0.5055 |
| 2026-11 | 11260 windows · right 75% vs Kalshi 75% · logloss 0.4976 vs 0.4979 |

Strongest signals: `m_PALLADIUM` -0.029, `dmid5` +0.027, `m_NATGAS` +0.027, `tleft` -0.021, `s_ASIA` -0.018

## Cheap-spike alerts
Contracts at 20¢ or less, 2-13 min left. Buy at the ask + fee, sell at 2x (at least +10¢) if the bid gets there before the close, otherwise hold to settlement. Alert when expected profit ≥ 3¢ per contract.

| Market | Weeks test | Months test | Proven |
|---|---|---|---|
| GOLD | setups 1,677, target reached normally 24% | setups 16,141, target reached normally 20% | — |
| SILVER | setups 1,674, target reached normally 22% | setups 16,123, target reached normally 22% | — |
| WTI | setups 1,625, target reached normally 21% | setups 17,580, target reached normally 20% | — |
| BRENT | setups 1,986, target reached normally 16% | setups 9,987, target reached normally 17% | — |
| COPPER | setups 1,843, target reached normally 19% | setups 18,491, target reached normally 16% | — |
| NATGAS | setups 2,000, target reached normally 16% | setups 18,684, target reached normally 16% | — |
| PALLADIUM | setups 1,634, target reached normally 19% | setups 12,921, target reached normally 15% | — |
| PLATINUM | setups 2,022, target reached normally 18% | setups 14,635, target reached normally 17% | — |

**All weeks:** setups 14,461, target reached normally 19%

**All months:** setups 124,562, target reached normally 18%
