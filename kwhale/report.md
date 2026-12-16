# Kalshi commodity 15-min model report
Trained 2026-12-16 06:53 ET

Model = Kalshi's own price + what it misses (quote changes, spread, volume, order flow, big-money flow, time left, session, market).
**Weeks** = trained on the older 70% of the last 3 weeks, tested on the newest 30%. **Months** = trained on the 3 weeks, tested on older months it never saw. Edge bets buy at the ask + fee when the model beats it by 4+ pts (≤70¢), held to settlement.
Order-flow coverage: 100% of rows · commodity whale events on file: 54399

| Market | Weeks test | Months test | Proven |
|---|---|---|---|
| GOLD | 403 windows · right 74% vs Kalshi 73% · logloss 0.5323 vs 0.5345 | 4137 windows · right 75% vs Kalshi 75% · logloss 0.5036 vs 0.5028 | — |
| SILVER | 403 windows · right 75% vs Kalshi 75% · logloss 0.5071 vs 0.5069 | 4121 windows · right 74% vs Kalshi 74% · logloss 0.5095 vs 0.5089 | — |
| WTI | 425 windows · right 74% vs Kalshi 75% · logloss 0.5158 vs 0.5155 | 4485 windows · right 75% vs Kalshi 75% · logloss 0.5061 vs 0.5054 | — |
| BRENT | 443 windows · right 74% vs Kalshi 74% · logloss 0.5056 vs 0.5048 | 2442 windows · right 76% vs Kalshi 76% · logloss 0.4955 vs 0.495 | — |
| COPPER | 402 windows · right 75% vs Kalshi 75% · logloss 0.5081 vs 0.5092 | 4120 windows · right 76% vs Kalshi 76% · logloss 0.4971 vs 0.4967 | — |
| NATGAS | 425 windows · right 74% vs Kalshi 74% · logloss 0.5082 vs 0.5065 | 4484 windows · right 75% vs Kalshi 75% · logloss 0.499 vs 0.4987 | — |
| PALLADIUM | 402 windows · right 76% vs Kalshi 76% · logloss 0.4895 vs 0.4917 | 3274 windows · right 75% vs Kalshi 75% · logloss 0.5056 vs 0.5066 | — |
| PLATINUM | 402 windows · right 76% vs Kalshi 76% · logloss 0.4828 vs 0.4821 | 3629 windows · right 74% vs Kalshi 74% · logloss 0.5108 vs 0.5104 | — |

**All weeks:** 3305 windows · right 75% vs Kalshi 75% · logloss 0.5063 vs 0.5065

**All months:** 30692 windows · right 75% vs Kalshi 75% · logloss 0.5036 vs 0.5032

| Month | Result |
|---|---|
| 2026-09 | 5488 windows · right 74% vs Kalshi 75% · logloss 0.5068 vs 0.5058 |
| 2026-10 | 12146 windows · right 75% vs Kalshi 75% · logloss 0.5058 vs 0.5055 |
| 2026-11 | 13058 windows · right 75% vs Kalshi 75% · logloss 0.5001 vs 0.5 |

Strongest signals: `dmid5` +0.030, `m_PALLADIUM` -0.030, `m_NATGAS` +0.028, `m_BRENT` +0.020, `m_WTI` +0.015

## Cheap-spike alerts
Contracts at 20¢ or less, 2-13 min left. Buy at the ask + fee, sell at 2x (at least +10¢) if the bid gets there before the close, otherwise hold to settlement. Alert when expected profit ≥ 3¢ per contract.

| Market | Weeks test | Months test | Proven |
|---|---|---|---|
| GOLD | setups 1,613, target reached normally 26% | setups 16,874, target reached normally 20% | — |
| SILVER | setups 1,713, target reached normally 22% | setups 16,890, target reached normally 22% | — |
| WTI | setups 1,643, target reached normally 22% | setups 18,379, target reached normally 21% | — |
| BRENT | setups 1,892, target reached normally 15% | setups 11,098, target reached normally 16% | — |
| COPPER | setups 1,937, target reached normally 22% | setups 19,405, target reached normally 16% | — |
| NATGAS | setups 1,883, target reached normally 18% | setups 19,619, target reached normally 16% | — |
| PALLADIUM | setups 1,680, target reached normally 17% | setups 13,813, target reached normally 15% | — |
| PLATINUM | setups 1,961, target reached normally 20% | setups 15,659, target reached normally 17% | — |

**All weeks:** setups 14,322, target reached normally 20%

**All months:** setups 131,737, target reached normally 18%
