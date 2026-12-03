# Kalshi commodity 15-min model report
Trained 2026-12-03 07:23 ET

Model = Kalshi's own price + what it misses (quote changes, spread, volume, order flow, big-money flow, time left, session, market).
**Weeks** = trained on the older 70% of the last 3 weeks, tested on the newest 30%. **Months** = trained on the 3 weeks, tested on older months it never saw. Edge bets buy at the ask + fee when the model beats it by 4+ pts (≤70¢), held to settlement.
Order-flow coverage: 100% of rows · commodity whale events on file: 38112

| Market | Weeks test | Months test | Proven |
|---|---|---|---|
| GOLD | 395 windows · right 73% vs Kalshi 73% · logloss 0.5165 vs 0.516 | 3825 windows · right 74% vs Kalshi 74% · logloss 0.5067 vs 0.5064 | — |
| SILVER | 396 windows · right 75% vs Kalshi 76% · logloss 0.4946 vs 0.494 | 3809 windows · right 74% vs Kalshi 74% · logloss 0.5129 vs 0.5125 | — |
| WTI | 448 windows · right 73% vs Kalshi 73% · logloss 0.5135 vs 0.5116 | 4078 windows · right 75% vs Kalshi 75% · logloss 0.5052 vs 0.5048 | — |
| BRENT | 448 windows · right 76% vs Kalshi 76% · logloss 0.4939 vs 0.4948 | 1540 windows · right 76% vs Kalshi 76% · logloss 0.4964 vs 0.4959 | — |
| COPPER | 396 windows · right 74% vs Kalshi 75% · logloss 0.4942 vs 0.4952 | 3686 windows · right 76% vs Kalshi 76% · logloss 0.494 vs 0.4929 | — |
| NATGAS | 449 windows · right 76% vs Kalshi 76% · logloss 0.4945 vs 0.4931 · edge bets 7: won 57%, ROI +7% | 3959 windows · right 75% vs Kalshi 75% · logloss 0.5013 vs 0.5 | — |
| PALLADIUM | 394 windows · right 74% vs Kalshi 75% · logloss 0.5149 vs 0.5143 | 2465 windows · right 75% vs Kalshi 75% · logloss 0.5005 vs 0.5003 | — |
| PLATINUM | 396 windows · right 75% vs Kalshi 75% · logloss 0.5073 vs 0.5063 | 2820 windows · right 75% vs Kalshi 75% · logloss 0.5072 vs 0.5068 | — |

**All weeks:** 3322 windows · right 75% vs Kalshi 75% · logloss 0.5035 vs 0.5029 · edge bets 7: won 57%, ROI +7%

**All months:** 26182 windows · right 75% vs Kalshi 75% · logloss 0.5036 vs 0.503

| Month | Result |
|---|---|
| 2026-08 | 995 windows · right 75% vs Kalshi 75% · logloss 0.5025 vs 0.502 |
| 2026-09 | 6734 windows · right 74% vs Kalshi 74% · logloss 0.5089 vs 0.5083 |
| 2026-10 | 12146 windows · right 74% vs Kalshi 75% · logloss 0.5061 vs 0.5055 |
| 2026-11 | 6307 windows · right 76% vs Kalshi 76% · logloss 0.493 vs 0.4924 |

Strongest signals: `tleft` -0.022, `m_NATGAS` +0.022, `m_COPPER` -0.021, `m_PALLADIUM` -0.020, `m_BRENT` +0.020

## Cheap-spike alerts
Contracts at 20¢ or less, 2-13 min left. Buy at the ask + fee, sell at 2x (at least +10¢) if the bid gets there before the close, otherwise hold to settlement. Alert when expected profit ≥ 3¢ per contract.

| Market | Weeks test | Months test | Proven |
|---|---|---|---|
| GOLD | setups 1,668, target reached normally 24% | setups 15,510, target reached normally 20% | — |
| SILVER | setups 1,701, target reached normally 22% | setups 15,453, target reached normally 22% | — |
| WTI | setups 1,661, target reached normally 17% | setups 16,735, target reached normally 20% | — |
| BRENT | setups 2,017, target reached normally 18% | setups 6,860, target reached normally 15% | — |
| COPPER | setups 1,930, target reached normally 18% | setups 17,009, target reached normally 15% | — |
| NATGAS | setups 1,977, target reached normally 18% | setups 17,658, target reached normally 16% | — |
| PALLADIUM | setups 1,872, target reached normally 17% | setups 10,232, target reached normally 15% | — |
| PLATINUM | setups 1,934, target reached normally 21% | setups 11,759, target reached normally 16% | — |

**All weeks:** setups 14,760, target reached normally 19%

**All months:** setups 111,216, target reached normally 18%
