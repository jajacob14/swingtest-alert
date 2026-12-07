# Kalshi commodity 15-min model report
Trained 2026-12-06 22:53 ET

Model = Kalshi's own price + what it misses (quote changes, spread, volume, order flow, big-money flow, time left, session, market).
**Weeks** = trained on the older 70% of the last 3 weeks, tested on the newest 30%. **Months** = trained on the 3 weeks, tested on older months it never saw. Edge bets buy at the ask + fee when the model beats it by 4+ pts (≤70¢), held to settlement.
Order-flow coverage: 100% of rows · commodity whale events on file: 41199

| Market | Weeks test | Months test | Proven |
|---|---|---|---|
| GOLD | 397 windows · right 74% vs Kalshi 74% · logloss 0.5074 vs 0.5059 | 3783 windows · right 74% vs Kalshi 74% · logloss 0.5082 vs 0.5081 | — |
| SILVER | 396 windows · right 75% vs Kalshi 76% · logloss 0.5019 vs 0.5002 | 3767 windows · right 74% vs Kalshi 74% · logloss 0.5114 vs 0.5115 | — |
| WTI | 446 windows · right 75% vs Kalshi 75% · logloss 0.4943 vs 0.4935 | 4071 windows · right 75% vs Kalshi 75% · logloss 0.506 vs 0.5059 | — |
| BRENT | 446 windows · right 77% vs Kalshi 77% · logloss 0.484 vs 0.4833 · edge bets 1: won 0%, ROI -100% | 1722 windows · right 75% vs Kalshi 75% · logloss 0.4996 vs 0.4996 | — |
| COPPER | 396 windows · right 75% vs Kalshi 75% · logloss 0.4973 vs 0.4953 | 3766 windows · right 76% vs Kalshi 76% · logloss 0.493 vs 0.4928 | — |
| NATGAS | 447 windows · right 76% vs Kalshi 76% · logloss 0.4892 vs 0.4883 · edge bets 14: won 50%, ROI -9% | 4071 windows · right 75% vs Kalshi 75% · logloss 0.5016 vs 0.5005 · edge bets 1: won 100%, ROI +100% | — |
| PALLADIUM | 396 windows · right 74% vs Kalshi 75% · logloss 0.5068 vs 0.5059 | 2613 windows · right 75% vs Kalshi 75% · logloss 0.5017 vs 0.502 | — |
| PLATINUM | 398 windows · right 74% vs Kalshi 75% · logloss 0.5066 vs 0.505 | 2968 windows · right 74% vs Kalshi 74% · logloss 0.5099 vs 0.5102 | — |

**All weeks:** 3322 windows · right 75% vs Kalshi 75% · logloss 0.4979 vs 0.4967 · edge bets 15: won 47%, ROI -14%

**All months:** 26761 windows · right 75% vs Kalshi 75% · logloss 0.5041 vs 0.504 · edge bets 1: won 100%, ROI +100%

| Month | Result |
|---|---|
| 2026-08 | 288 windows · right 76% vs Kalshi 76% · logloss 0.4847 vs 0.4843 |
| 2026-09 | 6734 windows · right 74% vs Kalshi 74% · logloss 0.5086 vs 0.5083 · edge bets 1: won 100%, ROI +100% |
| 2026-10 | 12146 windows · right 75% vs Kalshi 75% · logloss 0.5056 vs 0.5055 |
| 2026-11 | 7593 windows · right 75% vs Kalshi 75% · logloss 0.4984 vs 0.4984 |

Strongest signals: `m_PALLADIUM` -0.026, `m_NATGAS` +0.025, `tleft` -0.024, `s_ASIA` -0.020, `dmid5` +0.018

## Cheap-spike alerts
Contracts at 20¢ or less, 2-13 min left. Buy at the ask + fee, sell at 2x (at least +10¢) if the bid gets there before the close, otherwise hold to settlement. Alert when expected profit ≥ 3¢ per contract.

| Market | Weeks test | Months test | Proven |
|---|---|---|---|
| GOLD | setups 1,660, target reached normally 22% | setups 15,364, target reached normally 21% | — |
| SILVER | setups 1,691, target reached normally 23% | setups 15,290, target reached normally 21% | — |
| WTI | setups 1,664, target reached normally 14% | setups 16,680, target reached normally 20% | — |
| BRENT | setups 2,023, target reached normally 16% | setups 7,647, target reached normally 16% | — |
| COPPER | setups 1,935, target reached normally 19% | setups 17,444, target reached normally 15% | — |
| NATGAS | setups 1,948, target reached normally 14% | setups 18,024, target reached normally 16% | — |
| PALLADIUM | setups 1,736, target reached normally 17% | setups 10,963, target reached normally 15% | — |
| PLATINUM | setups 1,932, target reached normally 21% | setups 12,446, target reached normally 16% | — |

**All weeks:** setups 14,589, target reached normally 18%

**All months:** setups 113,858, target reached normally 18%
