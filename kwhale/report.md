# Kalshi commodity 15-min model report
Trained 2026-12-10 00:43 ET

Model = Kalshi's own price + what it misses (quote changes, spread, volume, order flow, big-money flow, time left, session, market).
**Weeks** = trained on the older 70% of the last 3 weeks, tested on the newest 30%. **Months** = trained on the 3 weeks, tested on older months it never saw. Edge bets buy at the ask + fee when the model beats it by 4+ pts (≤70¢), held to settlement.
Order-flow coverage: 100% of rows · commodity whale events on file: 46876

| Market | Weeks test | Months test | Proven |
|---|---|---|---|
| GOLD | 397 windows · right 74% vs Kalshi 74% · logloss 0.5284 vs 0.5288 | 3993 windows · right 74% vs Kalshi 74% · logloss 0.5057 vs 0.5057 | — |
| SILVER | 397 windows · right 76% vs Kalshi 76% · logloss 0.4911 vs 0.4904 | 3977 windows · right 74% vs Kalshi 74% · logloss 0.5125 vs 0.5121 | — |
| WTI | 442 windows · right 73% vs Kalshi 73% · logloss 0.5214 vs 0.5203 | 4296 windows · right 75% vs Kalshi 75% · logloss 0.5051 vs 0.5046 | — |
| BRENT | 447 windows · right 74% vs Kalshi 74% · logloss 0.5187 vs 0.5202 | 2017 windows · right 75% vs Kalshi 75% · logloss 0.497 vs 0.497 | — |
| COPPER | 398 windows · right 74% vs Kalshi 75% · logloss 0.4966 vs 0.4966 | 3975 windows · right 76% vs Kalshi 76% · logloss 0.4936 vs 0.493 | — |
| NATGAS | 442 windows · right 75% vs Kalshi 75% · logloss 0.4791 vs 0.4783 | 4296 windows · right 75% vs Kalshi 75% · logloss 0.5024 vs 0.5017 | — |
| PALLADIUM | 398 windows · right 74% vs Kalshi 74% · logloss 0.5233 vs 0.5244 | 2893 windows · right 75% vs Kalshi 75% · logloss 0.5013 vs 0.5012 | — |
| PLATINUM | 398 windows · right 78% vs Kalshi 78% · logloss 0.463 vs 0.4633 | 3248 windows · right 75% vs Kalshi 75% · logloss 0.5074 vs 0.5072 | — |

**All weeks:** 3319 windows · right 75% vs Kalshi 75% · logloss 0.503 vs 0.503

**All months:** 28695 windows · right 75% vs Kalshi 75% · logloss 0.5035 vs 0.5032

| Month | Result |
|---|---|
| 2026-09 | 6671 windows · right 74% vs Kalshi 74% · logloss 0.5093 vs 0.5088 |
| 2026-10 | 12146 windows · right 75% vs Kalshi 75% · logloss 0.5056 vs 0.5055 |
| 2026-11 | 9878 windows · right 75% vs Kalshi 75% · logloss 0.4968 vs 0.4963 |

Strongest signals: `m_PALLADIUM` -0.030, `m_NATGAS` +0.026, `dmid5` +0.025, `tleft` -0.024, `m_BRENT` +0.018

## Cheap-spike alerts
Contracts at 20¢ or less, 2-13 min left. Buy at the ask + fee, sell at 2x (at least +10¢) if the bid gets there before the close, otherwise hold to settlement. Alert when expected profit ≥ 3¢ per contract.

| Market | Weeks test | Months test | Proven |
|---|---|---|---|
| GOLD | setups 1,654, target reached normally 24% | setups 16,224, target reached normally 20% | — |
| SILVER | setups 1,630, target reached normally 23% | setups 16,122, target reached normally 21% | — |
| WTI | setups 1,628, target reached normally 18% | setups 17,597, target reached normally 20% | — |
| BRENT | setups 1,984, target reached normally 16% | setups 9,040, target reached normally 16% | — |
| COPPER | setups 1,838, target reached normally 20% | setups 18,559, target reached normally 15% | — |
| NATGAS | setups 2,012, target reached normally 14% | setups 18,793, target reached normally 16% | — |
| PALLADIUM | setups 1,625, target reached normally 18% | setups 12,225, target reached normally 15% | — |
| PLATINUM | setups 1,968, target reached normally 18% | setups 13,811, target reached normally 16% | — |

**All weeks:** setups 14,339, target reached normally 19%

**All months:** setups 122,371, target reached normally 18%
