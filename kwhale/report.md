# Kalshi commodity 15-min model report
Trained 2026-12-07 19:12 ET

Model = Kalshi's own price + what it misses (quote changes, spread, volume, order flow, big-money flow, time left, session, market).
**Weeks** = trained on the older 70% of the last 3 weeks, tested on the newest 30%. **Months** = trained on the 3 weeks, tested on older months it never saw. Edge bets buy at the ask + fee when the model beats it by 4+ pts (≤70¢), held to settlement.
Order-flow coverage: 100% of rows · commodity whale events on file: 42802

| Market | Weeks test | Months test | Proven |
|---|---|---|---|
| GOLD | 397 windows · right 74% vs Kalshi 74% · logloss 0.5103 vs 0.5102 | 3859 windows · right 74% vs Kalshi 74% · logloss 0.5077 vs 0.5079 | — |
| SILVER | 397 windows · right 75% vs Kalshi 75% · logloss 0.5123 vs 0.5114 | 3843 windows · right 74% vs Kalshi 74% · logloss 0.511 vs 0.5112 | — |
| WTI | 446 windows · right 73% vs Kalshi 73% · logloss 0.5125 vs 0.51 | 4152 windows · right 75% vs Kalshi 75% · logloss 0.5044 vs 0.5047 | — |
| BRENT | 447 windows · right 75% vs Kalshi 75% · logloss 0.5113 vs 0.5102 | 1803 windows · right 75% vs Kalshi 75% · logloss 0.498 vs 0.4983 | — |
| COPPER | 397 windows · right 75% vs Kalshi 75% · logloss 0.4955 vs 0.4947 | 3841 windows · right 76% vs Kalshi 76% · logloss 0.4926 vs 0.4926 | — |
| NATGAS | 445 windows · right 76% vs Kalshi 76% · logloss 0.4764 vs 0.4746 · edge bets 9: won 56%, ROI +1% | 4152 windows · right 75% vs Kalshi 75% · logloss 0.5013 vs 0.5 | — |
| PALLADIUM | 396 windows · right 74% vs Kalshi 74% · logloss 0.5098 vs 0.5103 | 2689 windows · right 75% vs Kalshi 75% · logloss 0.5001 vs 0.5005 | — |
| PLATINUM | 396 windows · right 74% vs Kalshi 74% · logloss 0.5114 vs 0.5108 | 3044 windows · right 75% vs Kalshi 75% · logloss 0.508 vs 0.5085 | — |

**All weeks:** 3321 windows · right 74% vs Kalshi 75% · logloss 0.5047 vs 0.5037 · edge bets 9: won 56%, ROI +1%

**All months:** 27383 windows · right 75% vs Kalshi 75% · logloss 0.5032 vs 0.5032

| Month | Result |
|---|---|
| 2026-08 | 287 windows · right 76% vs Kalshi 76% · logloss 0.4857 vs 0.4848 |
| 2026-09 | 6734 windows · right 74% vs Kalshi 74% · logloss 0.5084 vs 0.5083 |
| 2026-10 | 12146 windows · right 75% vs Kalshi 75% · logloss 0.5053 vs 0.5055 |
| 2026-11 | 8216 windows · right 76% vs Kalshi 76% · logloss 0.4961 vs 0.496 |

Strongest signals: `m_NATGAS` +0.028, `m_PALLADIUM` -0.025, `dmid5` +0.023, `tleft` -0.023, `s_ASIA` -0.022

## Cheap-spike alerts
Contracts at 20¢ or less, 2-13 min left. Buy at the ask + fee, sell at 2x (at least +10¢) if the bid gets there before the close, otherwise hold to settlement. Alert when expected profit ≥ 3¢ per contract.

| Market | Weeks test | Months test | Proven |
|---|---|---|---|
| GOLD | setups 1,657, target reached normally 24% | setups 15,636, target reached normally 21% | — |
| SILVER | setups 1,632, target reached normally 24% | setups 15,580, target reached normally 21% | — |
| WTI | setups 1,640, target reached normally 16% | setups 16,993, target reached normally 20% | — |
| BRENT | setups 2,009, target reached normally 16% | setups 8,030, target reached normally 16% | — |
| COPPER | setups 1,901, target reached normally 20% | setups 17,809, target reached normally 15% | — |
| NATGAS | setups 1,979, target reached normally 13% | setups 18,297, target reached normally 16% | — |
| PALLADIUM | setups 1,712, target reached normally 17% | setups 11,357, target reached normally 15% | — |
| PLATINUM | setups 1,874, target reached normally 20% | setups 12,790, target reached normally 16% | — |

**All weeks:** setups 14,404, target reached normally 19%

**All months:** setups 116,492, target reached normally 18%
