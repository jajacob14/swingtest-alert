# Kalshi commodity 15-min model report
Trained 2026-12-09 02:55 ET

Model = Kalshi's own price + what it misses (quote changes, spread, volume, order flow, big-money flow, time left, session, market).
**Weeks** = trained on the older 70% of the last 3 weeks, tested on the newest 30%. **Months** = trained on the 3 weeks, tested on older months it never saw. Edge bets buy at the ask + fee when the model beats it by 4+ pts (≤70¢), held to settlement.
Order-flow coverage: 100% of rows · commodity whale events on file: 45144

| Market | Weeks test | Months test | Proven |
|---|---|---|---|
| GOLD | 396 windows · right 74% vs Kalshi 74% · logloss 0.5188 vs 0.5187 | 3959 windows · right 74% vs Kalshi 74% · logloss 0.5069 vs 0.5067 | — |
| SILVER | 396 windows · right 76% vs Kalshi 76% · logloss 0.5 vs 0.5003 | 3943 windows · right 74% vs Kalshi 74% · logloss 0.5131 vs 0.5124 | — |
| WTI | 446 windows · right 72% vs Kalshi 72% · logloss 0.5324 vs 0.5305 | 4257 windows · right 75% vs Kalshi 75% · logloss 0.5048 vs 0.5045 | — |
| BRENT | 446 windows · right 72% vs Kalshi 73% · logloss 0.5356 vs 0.5347 | 1930 windows · right 75% vs Kalshi 75% · logloss 0.4975 vs 0.4974 | — |
| COPPER | 398 windows · right 75% vs Kalshi 75% · logloss 0.4951 vs 0.4946 | 3942 windows · right 76% vs Kalshi 76% · logloss 0.4938 vs 0.4932 | — |
| NATGAS | 446 windows · right 76% vs Kalshi 76% · logloss 0.4804 vs 0.48 | 4257 windows · right 75% vs Kalshi 75% · logloss 0.5019 vs 0.5008 | — |
| PALLADIUM | 397 windows · right 73% vs Kalshi 73% · logloss 0.5367 vs 0.5368 | 2811 windows · right 75% vs Kalshi 75% · logloss 0.5017 vs 0.5014 | — |
| PLATINUM | 397 windows · right 77% vs Kalshi 77% · logloss 0.4778 vs 0.4776 | 3166 windows · right 74% vs Kalshi 74% · logloss 0.509 vs 0.5086 | — |

**All weeks:** 3322 windows · right 74% vs Kalshi 74% · logloss 0.51 vs 0.5095

**All months:** 28265 windows · right 75% vs Kalshi 75% · logloss 0.5039 vs 0.5034

| Month | Result |
|---|---|
| 2026-08 | 178 windows · right 78% vs Kalshi 78% · logloss 0.4686 vs 0.4695 |
| 2026-09 | 6734 windows · right 74% vs Kalshi 74% · logloss 0.509 vs 0.5083 |
| 2026-10 | 12146 windows · right 74% vs Kalshi 75% · logloss 0.5059 vs 0.5055 |
| 2026-11 | 9207 windows · right 75% vs Kalshi 75% · logloss 0.4981 vs 0.4976 |

Strongest signals: `m_NATGAS` +0.028, `tleft` -0.026, `m_PALLADIUM` -0.025, `dmid5` +0.025, `m_COPPER` -0.015

## Cheap-spike alerts
Contracts at 20¢ or less, 2-13 min left. Buy at the ask + fee, sell at 2x (at least +10¢) if the bid gets there before the close, otherwise hold to settlement. Alert when expected profit ≥ 3¢ per contract.

| Market | Weeks test | Months test | Proven |
|---|---|---|---|
| GOLD | setups 1,656, target reached normally 24% | setups 16,063, target reached normally 21% | — |
| SILVER | setups 1,599, target reached normally 24% | setups 16,000, target reached normally 21% | — |
| WTI | setups 1,592, target reached normally 18% | setups 17,465, target reached normally 20% | — |
| BRENT | setups 1,970, target reached normally 17% | setups 8,672, target reached normally 16% | — |
| COPPER | setups 1,870, target reached normally 20% | setups 18,380, target reached normally 15% | — |
| NATGAS | setups 2,051, target reached normally 14% | setups 18,680, target reached normally 16% | — |
| PALLADIUM | setups 1,554, target reached normally 19% | setups 11,873, target reached normally 15% | — |
| PLATINUM | setups 1,919, target reached normally 19% | setups 13,394, target reached normally 16% | — |

**All weeks:** setups 14,211, target reached normally 19%

**All months:** setups 120,527, target reached normally 18%
