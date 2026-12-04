# Kalshi commodity 15-min model report
Trained 2026-12-03 23:24 ET

Model = Kalshi's own price + what it misses (quote changes, spread, volume, order flow, big-money flow, time left, session, market).
**Weeks** = trained on the older 70% of the last 3 weeks, tested on the newest 30%. **Months** = trained on the 3 weeks, tested on older months it never saw. Edge bets buy at the ask + fee when the model beats it by 4+ pts (≤70¢), held to settlement.
Order-flow coverage: 100% of rows · commodity whale events on file: 39253

| Market | Weeks test | Months test | Proven |
|---|---|---|---|
| GOLD | 394 windows · right 73% vs Kalshi 73% · logloss 0.5119 vs 0.5118 | 3849 windows · right 74% vs Kalshi 74% · logloss 0.506 vs 0.5058 | — |
| SILVER | 393 windows · right 76% vs Kalshi 76% · logloss 0.4919 vs 0.4919 | 3833 windows · right 74% vs Kalshi 74% · logloss 0.5141 vs 0.514 | — |
| WTI | 452 windows · right 73% vs Kalshi 73% · logloss 0.507 vs 0.5069 | 4107 windows · right 75% vs Kalshi 75% · logloss 0.5055 vs 0.5052 | — |
| BRENT | 452 windows · right 77% vs Kalshi 76% · logloss 0.4832 vs 0.4842 | 1604 windows · right 76% vs Kalshi 76% · logloss 0.4962 vs 0.4961 | — |
| COPPER | 394 windows · right 74% vs Kalshi 75% · logloss 0.493 vs 0.4923 | 3745 windows · right 76% vs Kalshi 76% · logloss 0.4929 vs 0.4924 | — |
| NATGAS | 452 windows · right 76% vs Kalshi 76% · logloss 0.4913 vs 0.4926 | 4023 windows · right 75% vs Kalshi 75% · logloss 0.5019 vs 0.5007 | — |
| PALLADIUM | 392 windows · right 74% vs Kalshi 74% · logloss 0.5176 vs 0.5167 | 2524 windows · right 75% vs Kalshi 75% · logloss 0.5011 vs 0.5012 | — |
| PLATINUM | 393 windows · right 75% vs Kalshi 75% · logloss 0.5028 vs 0.5027 | 2879 windows · right 75% vs Kalshi 74% · logloss 0.5095 vs 0.5096 | — |

**All weeks:** 3322 windows · right 75% vs Kalshi 75% · logloss 0.4994 vs 0.4995

**All months:** 26564 windows · right 75% vs Kalshi 75% · logloss 0.5039 vs 0.5036

| Month | Result |
|---|---|
| 2026-08 | 890 windows · right 75% vs Kalshi 75% · logloss 0.4979 vs 0.4975 |
| 2026-09 | 6734 windows · right 74% vs Kalshi 74% · logloss 0.5087 vs 0.5083 |
| 2026-10 | 12146 windows · right 74% vs Kalshi 75% · logloss 0.5058 vs 0.5055 |
| 2026-11 | 6794 windows · right 76% vs Kalshi 76% · logloss 0.4963 vs 0.4961 |

Strongest signals: `m_NATGAS` +0.025, `tleft` -0.023, `m_BRENT` +0.020, `m_PALLADIUM` -0.020, `s_ASIA` -0.018

## Cheap-spike alerts
Contracts at 20¢ or less, 2-13 min left. Buy at the ask + fee, sell at 2x (at least +10¢) if the bid gets there before the close, otherwise hold to settlement. Alert when expected profit ≥ 3¢ per contract.

| Market | Weeks test | Months test | Proven |
|---|---|---|---|
| GOLD | setups 1,630, target reached normally 23% | setups 15,606, target reached normally 20% | — |
| SILVER | setups 1,670, target reached normally 22% | setups 15,540, target reached normally 22% | — |
| WTI | setups 1,641, target reached normally 15% | setups 16,843, target reached normally 20% | — |
| BRENT | setups 1,994, target reached normally 16% | setups 7,178, target reached normally 15% | — |
| COPPER | setups 1,950, target reached normally 18% | setups 17,295, target reached normally 15% | — |
| NATGAS | setups 2,022, target reached normally 16% | setups 17,907, target reached normally 16% | — |
| PALLADIUM | setups 1,750, target reached normally 18% | setups 10,489, target reached normally 15% | — |
| PLATINUM | setups 1,928, target reached normally 20% | setups 12,006, target reached normally 16% | — |

**All weeks:** setups 14,585, target reached normally 18%

**All months:** setups 112,864, target reached normally 18%
