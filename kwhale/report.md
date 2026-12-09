# Kalshi commodity 15-min model report
Trained 2026-12-09 13:10 ET

Model = Kalshi's own price + what it misses (quote changes, spread, volume, order flow, big-money flow, time left, session, market).
**Weeks** = trained on the older 70% of the last 3 weeks, tested on the newest 30%. **Months** = trained on the 3 weeks, tested on older months it never saw. Edge bets buy at the ask + fee when the model beats it by 4+ pts (≤70¢), held to settlement.
Order-flow coverage: 100% of rows · commodity whale events on file: 45918

| Market | Weeks test | Months test | Proven |
|---|---|---|---|
| GOLD | 398 windows · right 74% vs Kalshi 74% · logloss 0.5288 vs 0.5288 | 3977 windows · right 74% vs Kalshi 74% · logloss 0.5062 vs 0.5061 | — |
| SILVER | 398 windows · right 76% vs Kalshi 76% · logloss 0.503 vs 0.5029 | 3961 windows · right 74% vs Kalshi 74% · logloss 0.5126 vs 0.512 | — |
| WTI | 443 windows · right 72% vs Kalshi 72% · logloss 0.5286 vs 0.5277 | 4275 windows · right 75% vs Kalshi 75% · logloss 0.5047 vs 0.5043 | — |
| BRENT | 442 windows · right 72% vs Kalshi 73% · logloss 0.5356 vs 0.5367 | 1971 windows · right 75% vs Kalshi 75% · logloss 0.4974 vs 0.4973 | — |
| COPPER | 399 windows · right 74% vs Kalshi 74% · logloss 0.5049 vs 0.5044 | 3960 windows · right 76% vs Kalshi 76% · logloss 0.4934 vs 0.4929 | — |
| NATGAS | 443 windows · right 76% vs Kalshi 76% · logloss 0.4759 vs 0.4764 | 4275 windows · right 75% vs Kalshi 75% · logloss 0.5025 vs 0.5015 | — |
| PALLADIUM | 400 windows · right 74% vs Kalshi 74% · logloss 0.5357 vs 0.5365 | 2852 windows · right 75% vs Kalshi 75% · logloss 0.5021 vs 0.502 | — |
| PLATINUM | 399 windows · right 77% vs Kalshi 77% · logloss 0.4731 vs 0.4733 | 3207 windows · right 74% vs Kalshi 74% · logloss 0.5088 vs 0.5086 | — |

**All weeks:** 3322 windows · right 74% vs Kalshi 74% · logloss 0.5109 vs 0.511

**All months:** 28478 windows · right 75% vs Kalshi 75% · logloss 0.5038 vs 0.5034

| Month | Result |
|---|---|
| 2026-08 | 63 windows · right 85% vs Kalshi 84% · logloss 0.4262 vs 0.4307 |
| 2026-09 | 6734 windows · right 74% vs Kalshi 74% · logloss 0.5089 vs 0.5083 |
| 2026-10 | 12146 windows · right 74% vs Kalshi 75% · logloss 0.5058 vs 0.5055 |
| 2026-11 | 9535 windows · right 75% vs Kalshi 75% · logloss 0.498 vs 0.4975 |

Strongest signals: `m_PALLADIUM` -0.029, `m_NATGAS` +0.028, `tleft` -0.025, `dmid5` +0.024, `m_BRENT` +0.018

## Cheap-spike alerts
Contracts at 20¢ or less, 2-13 min left. Buy at the ask + fee, sell at 2x (at least +10¢) if the bid gets there before the close, otherwise hold to settlement. Alert when expected profit ≥ 3¢ per contract.

| Market | Weeks test | Months test | Proven |
|---|---|---|---|
| GOLD | setups 1,653, target reached normally 24% | setups 16,135, target reached normally 20% | — |
| SILVER | setups 1,597, target reached normally 24% | setups 16,065, target reached normally 21% | — |
| WTI | setups 1,641, target reached normally 18% | setups 17,542, target reached normally 20% | — |
| BRENT | setups 1,976, target reached normally 17% | setups 8,871, target reached normally 16% | — |
| COPPER | setups 1,821, target reached normally 20% | setups 18,501, target reached normally 15% | — |
| NATGAS | setups 2,039, target reached normally 14% | setups 18,706, target reached normally 16% | — |
| PALLADIUM | setups 1,605, target reached normally 19% | setups 12,040, target reached normally 15% | — |
| PLATINUM | setups 1,933, target reached normally 19% | setups 13,573, target reached normally 16% | — |

**All weeks:** setups 14,265, target reached normally 19%

**All months:** setups 121,433, target reached normally 18%
