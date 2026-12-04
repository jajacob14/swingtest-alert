# Kalshi commodity 15-min model report
Trained 2026-12-04 07:54 ET

Model = Kalshi's own price + what it misses (quote changes, spread, volume, order flow, big-money flow, time left, session, market).
**Weeks** = trained on the older 70% of the last 3 weeks, tested on the newest 30%. **Months** = trained on the 3 weeks, tested on older months it never saw. Edge bets buy at the ask + fee when the model beats it by 4+ pts (≤70¢), held to settlement.
Order-flow coverage: 100% of rows · commodity whale events on file: 39996

| Market | Weeks test | Months test | Proven |
|---|---|---|---|
| GOLD | 407 windows · right 75% vs Kalshi 75% · logloss 0.4959 vs 0.4959 | 3864 windows · right 74% vs Kalshi 74% · logloss 0.5065 vs 0.5064 | — |
| SILVER | 408 windows · right 76% vs Kalshi 76% · logloss 0.4893 vs 0.4885 | 3847 windows · right 74% vs Kalshi 74% · logloss 0.5139 vs 0.5139 | — |
| WTI | 428 windows · right 74% vs Kalshi 74% · logloss 0.5017 vs 0.5007 | 4122 windows · right 75% vs Kalshi 75% · logloss 0.5062 vs 0.506 | — |
| BRENT | 428 windows · right 76% vs Kalshi 77% · logloss 0.4787 vs 0.4781 | 1638 windows · right 75% vs Kalshi 75% · logloss 0.4993 vs 0.4992 | — |
| COPPER | 408 windows · right 75% vs Kalshi 75% · logloss 0.4894 vs 0.489 | 3779 windows · right 76% vs Kalshi 76% · logloss 0.4934 vs 0.4928 | — |
| NATGAS | 428 windows · right 75% vs Kalshi 76% · logloss 0.4932 vs 0.4935 · edge bets 1: won 0%, ROI -100% | 4057 windows · right 75% vs Kalshi 75% · logloss 0.5017 vs 0.5006 | — |
| PALLADIUM | 407 windows · right 74% vs Kalshi 74% · logloss 0.5138 vs 0.5131 | 2558 windows · right 75% vs Kalshi 75% · logloss 0.5015 vs 0.5017 | — |
| PLATINUM | 408 windows · right 75% vs Kalshi 75% · logloss 0.5015 vs 0.5011 | 2913 windows · right 74% vs Kalshi 74% · logloss 0.5097 vs 0.5099 | — |

**All weeks:** 3322 windows · right 75% vs Kalshi 75% · logloss 0.4953 vs 0.4948 · edge bets 1: won 0%, ROI -100%

**All months:** 26778 windows · right 75% vs Kalshi 75% · logloss 0.5043 vs 0.5041

| Month | Result |
|---|---|
| 2026-08 | 832 windows · right 75% vs Kalshi 75% · logloss 0.4974 vs 0.497 |
| 2026-09 | 6734 windows · right 74% vs Kalshi 74% · logloss 0.5087 vs 0.5083 |
| 2026-10 | 12146 windows · right 75% vs Kalshi 75% · logloss 0.5056 vs 0.5055 |
| 2026-11 | 7066 windows · right 75% vs Kalshi 75% · logloss 0.4985 vs 0.4983 |

Strongest signals: `m_NATGAS` +0.025, `tleft` -0.024, `m_PALLADIUM` -0.021, `s_ASIA` -0.021, `dmid5` +0.017

## Cheap-spike alerts
Contracts at 20¢ or less, 2-13 min left. Buy at the ask + fee, sell at 2x (at least +10¢) if the bid gets there before the close, otherwise hold to settlement. Alert when expected profit ≥ 3¢ per contract.

| Market | Weeks test | Months test | Proven |
|---|---|---|---|
| GOLD | setups 1,703, target reached normally 22% | setups 15,706, target reached normally 20% | — |
| SILVER | setups 1,726, target reached normally 21% | setups 15,593, target reached normally 22% | — |
| WTI | setups 1,596, target reached normally 16% | setups 16,908, target reached normally 21% | — |
| BRENT | setups 1,957, target reached normally 16% | setups 7,318, target reached normally 16% | — |
| COPPER | setups 1,995, target reached normally 18% | setups 17,442, target reached normally 15% | — |
| NATGAS | setups 1,949, target reached normally 16% | setups 18,070, target reached normally 16% | — |
| PALLADIUM | setups 1,788, target reached normally 17% | setups 10,679, target reached normally 15% | — |
| PLATINUM | setups 1,995, target reached normally 20% | setups 12,153, target reached normally 16% | — |

**All weeks:** setups 14,709, target reached normally 18%

**All months:** setups 113,869, target reached normally 18%
