# Kalshi commodity 15-min model report
Trained 2026-12-08 06:45 ET

Model = Kalshi's own price + what it misses (quote changes, spread, volume, order flow, big-money flow, time left, session, market).
**Weeks** = trained on the older 70% of the last 3 weeks, tested on the newest 30%. **Months** = trained on the 3 weeks, tested on older months it never saw. Edge bets buy at the ask + fee when the model beats it by 4+ pts (≤70¢), held to settlement.
Order-flow coverage: 100% of rows · commodity whale events on file: 43686

| Market | Weeks test | Months test | Proven |
|---|---|---|---|
| GOLD | 397 windows · right 73% vs Kalshi 73% · logloss 0.5266 vs 0.5267 | 3906 windows · right 74% vs Kalshi 74% · logloss 0.5078 vs 0.5078 | — |
| SILVER | 398 windows · right 75% vs Kalshi 75% · logloss 0.5103 vs 0.5104 | 3890 windows · right 74% vs Kalshi 74% · logloss 0.5107 vs 0.5104 | — |
| WTI | 443 windows · right 74% vs Kalshi 74% · logloss 0.5095 vs 0.5083 | 4199 windows · right 75% vs Kalshi 75% · logloss 0.5045 vs 0.5046 | — |
| BRENT | 442 windows · right 74% vs Kalshi 74% · logloss 0.5212 vs 0.52 | 1850 windows · right 75% vs Kalshi 75% · logloss 0.499 vs 0.4992 | — |
| COPPER | 399 windows · right 75% vs Kalshi 75% · logloss 0.4977 vs 0.497 | 3888 windows · right 76% vs Kalshi 76% · logloss 0.4924 vs 0.4919 | — |
| NATGAS | 443 windows · right 75% vs Kalshi 75% · logloss 0.4864 vs 0.4858 · edge bets 9: won 78%, ROI +41% | 4199 windows · right 75% vs Kalshi 75% · logloss 0.5025 vs 0.5008 · edge bets 1: won 100%, ROI +100% | — |
| PALLADIUM | 398 windows · right 72% vs Kalshi 73% · logloss 0.5346 vs 0.5344 | 2736 windows · right 75% vs Kalshi 75% · logloss 0.5011 vs 0.501 | — |
| PLATINUM | 399 windows · right 76% vs Kalshi 76% · logloss 0.4916 vs 0.4909 | 3091 windows · right 75% vs Kalshi 75% · logloss 0.5081 vs 0.5082 | — |

**All weeks:** 3319 windows · right 74% vs Kalshi 74% · logloss 0.5095 vs 0.5089 · edge bets 9: won 78%, ROI +41%

**All months:** 27759 windows · right 75% vs Kalshi 75% · logloss 0.5035 vs 0.5032 · edge bets 1: won 100%, ROI +100%

| Month | Result |
|---|---|
| 2026-08 | 287 windows · right 76% vs Kalshi 76% · logloss 0.4857 vs 0.4848 |
| 2026-09 | 6734 windows · right 74% vs Kalshi 74% · logloss 0.5088 vs 0.5083 · edge bets 1: won 100%, ROI +100% |
| 2026-10 | 12146 windows · right 75% vs Kalshi 75% · logloss 0.5057 vs 0.5055 |
| 2026-11 | 8592 windows · right 76% vs Kalshi 76% · logloss 0.4967 vs 0.4963 |

Strongest signals: `m_NATGAS` +0.030, `m_PALLADIUM` -0.027, `tleft` -0.025, `dmid5` +0.021, `s_ASIA` -0.019

## Cheap-spike alerts
Contracts at 20¢ or less, 2-13 min left. Buy at the ask + fee, sell at 2x (at least +10¢) if the bid gets there before the close, otherwise hold to settlement. Alert when expected profit ≥ 3¢ per contract.

| Market | Weeks test | Months test | Proven |
|---|---|---|---|
| GOLD | setups 1,656, target reached normally 24% | setups 15,846, target reached normally 21% | — |
| SILVER | setups 1,636, target reached normally 25% | setups 15,784, target reached normally 21% | — |
| WTI | setups 1,638, target reached normally 16% | setups 17,227, target reached normally 20% | — |
| BRENT | setups 2,004, target reached normally 17% | setups 8,285, target reached normally 16% | — |
| COPPER | setups 1,901, target reached normally 21% | setups 18,044, target reached normally 15% | — |
| NATGAS | setups 1,982, target reached normally 14% | setups 18,462, target reached normally 16% | — |
| PALLADIUM | setups 1,652, target reached normally 18% | setups 11,574, target reached normally 15% | — |
| PLATINUM | setups 1,900, target reached normally 20% | setups 13,006, target reached normally 16% | — |

**All weeks:** setups 14,369, target reached normally 19%

**All months:** setups 118,228, target reached normally 18%
