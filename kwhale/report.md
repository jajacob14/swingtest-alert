# Kalshi commodity 15-min model report
Trained 2026-12-08 18:14 ET

Model = Kalshi's own price + what it misses (quote changes, spread, volume, order flow, big-money flow, time left, session, market).
**Weeks** = trained on the older 70% of the last 3 weeks, tested on the newest 30%. **Months** = trained on the 3 weeks, tested on older months it never saw. Edge bets buy at the ask + fee when the model beats it by 4+ pts (≤70¢), held to settlement.
Order-flow coverage: 100% of rows · commodity whale events on file: 44548

| Market | Weeks test | Months test | Proven |
|---|---|---|---|
| GOLD | 397 windows · right 74% vs Kalshi 74% · logloss 0.5189 vs 0.5193 | 3945 windows · right 74% vs Kalshi 74% · logloss 0.5076 vs 0.5076 | — |
| SILVER | 397 windows · right 75% vs Kalshi 75% · logloss 0.5084 vs 0.5086 | 3928 windows · right 74% vs Kalshi 74% · logloss 0.5112 vs 0.511 | — |
| WTI | 446 windows · right 72% vs Kalshi 72% · logloss 0.5247 vs 0.5228 | 4242 windows · right 75% vs Kalshi 75% · logloss 0.5047 vs 0.5047 | — |
| BRENT | 446 windows · right 72% vs Kalshi 73% · logloss 0.5305 vs 0.5295 | 1895 windows · right 75% vs Kalshi 75% · logloss 0.4998 vs 0.4999 | — |
| COPPER | 398 windows · right 75% vs Kalshi 75% · logloss 0.4955 vs 0.496 | 3927 windows · right 76% vs Kalshi 76% · logloss 0.4926 vs 0.4922 | — |
| NATGAS | 445 windows · right 75% vs Kalshi 75% · logloss 0.4852 vs 0.4826 · edge bets 8: won 62%, ROI +20% | 4241 windows · right 75% vs Kalshi 75% · logloss 0.5022 vs 0.501 | — |
| PALLADIUM | 396 windows · right 73% vs Kalshi 73% · logloss 0.5362 vs 0.5354 | 2777 windows · right 75% vs Kalshi 75% · logloss 0.5011 vs 0.5011 | — |
| PLATINUM | 397 windows · right 76% vs Kalshi 76% · logloss 0.4834 vs 0.4829 | 3132 windows · right 75% vs Kalshi 75% · logloss 0.5083 vs 0.5086 | — |

**All weeks:** 3322 windows · right 74% vs Kalshi 74% · logloss 0.5106 vs 0.5098 · edge bets 8: won 62%, ROI +20%

**All months:** 28087 windows · right 75% vs Kalshi 75% · logloss 0.5036 vs 0.5034

| Month | Result |
|---|---|
| 2026-08 | 275 windows · right 76% vs Kalshi 76% · logloss 0.4843 vs 0.4838 |
| 2026-09 | 6734 windows · right 74% vs Kalshi 74% · logloss 0.5087 vs 0.5083 |
| 2026-10 | 12146 windows · right 75% vs Kalshi 75% · logloss 0.5056 vs 0.5055 |
| 2026-11 | 8932 windows · right 75% vs Kalshi 75% · logloss 0.4975 vs 0.4973 |

Strongest signals: `m_NATGAS` +0.029, `m_PALLADIUM` -0.026, `tleft` -0.024, `dmid5` +0.023, `s_ASIA` -0.018

## Cheap-spike alerts
Contracts at 20¢ or less, 2-13 min left. Buy at the ask + fee, sell at 2x (at least +10¢) if the bid gets there before the close, otherwise hold to settlement. Alert when expected profit ≥ 3¢ per contract.

| Market | Weeks test | Months test | Proven |
|---|---|---|---|
| GOLD | setups 1,703, target reached normally 24% | setups 16,010, target reached normally 21% | — |
| SILVER | setups 1,589, target reached normally 25% | setups 15,941, target reached normally 21% | — |
| WTI | setups 1,606, target reached normally 16% | setups 17,381, target reached normally 20% | — |
| BRENT | setups 1,982, target reached normally 16% | setups 8,468, target reached normally 16% | — |
| COPPER | setups 1,870, target reached normally 21% | setups 18,250, target reached normally 15% | — |
| NATGAS | setups 2,018, target reached normally 14% | setups 18,615, target reached normally 16% | — |
| PALLADIUM | setups 1,561, target reached normally 18% | setups 11,772, target reached normally 15% | — |
| PLATINUM | setups 1,898, target reached normally 20% | setups 13,244, target reached normally 16% | — |

**All weeks:** setups 14,227, target reached normally 19%

**All months:** setups 119,681, target reached normally 18%
