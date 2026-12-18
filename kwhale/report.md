# Kalshi commodity 15-min model report
Trained 2026-12-18 02:40 ET

Model = Kalshi's own price + what it misses (quote changes, spread, volume, order flow, big-money flow, time left, session, market).
**Weeks** = trained on the older 70% of the last 3 weeks, tested on the newest 30%. **Months** = trained on the 3 weeks, tested on older months it never saw. Edge bets buy at the ask + fee when the model beats it by 4+ pts (≤70¢), held to settlement.
Order-flow coverage: 100% of rows · commodity whale events on file: 57329

| Market | Weeks test | Months test | Proven |
|---|---|---|---|
| GOLD | 404 windows · right 72% vs Kalshi 72% · logloss 0.5389 vs 0.5396 | 4187 windows · right 75% vs Kalshi 75% · logloss 0.5013 vs 0.5007 · edge bets 10: won 40%, ROI -27% | — |
| SILVER | 404 windows · right 75% vs Kalshi 75% · logloss 0.5054 vs 0.5068 | 4171 windows · right 74% vs Kalshi 74% · logloss 0.5101 vs 0.5092 · edge bets 4: won 50%, ROI -14% | — |
| WTI | 427 windows · right 74% vs Kalshi 74% · logloss 0.5293 vs 0.5304 | 4555 windows · right 75% vs Kalshi 75% · logloss 0.508 vs 0.5075 | — |
| BRENT | 440 windows · right 73% vs Kalshi 73% · logloss 0.5284 vs 0.53 | 2609 windows · right 75% vs Kalshi 75% · logloss 0.4985 vs 0.4979 · edge bets 2: won 100%, ROI +108% | — |
| COPPER | 403 windows · right 75% vs Kalshi 75% · logloss 0.508 vs 0.5087 | 4171 windows · right 75% vs Kalshi 75% · logloss 0.4974 vs 0.4972 | — |
| NATGAS | 427 windows · right 75% vs Kalshi 75% · logloss 0.505 vs 0.5027 | 4554 windows · right 75% vs Kalshi 75% · logloss 0.5027 vs 0.5021 | — |
| PALLADIUM | 403 windows · right 76% vs Kalshi 76% · logloss 0.4927 vs 0.4942 | 3421 windows · right 75% vs Kalshi 75% · logloss 0.5041 vs 0.5051 | — |
| PLATINUM | 403 windows · right 76% vs Kalshi 75% · logloss 0.4928 vs 0.494 | 3776 windows · right 74% vs Kalshi 74% · logloss 0.509 vs 0.5089 | — |

**All weeks:** 3311 windows · right 74% vs Kalshi 74% · logloss 0.5128 vs 0.5136

**All months:** 31444 windows · right 75% vs Kalshi 75% · logloss 0.5041 vs 0.5038 · edge bets 16: won 50%, ROI -9%

| Month | Result |
|---|---|
| 2026-09 | 5004 windows · right 74% vs Kalshi 74% · logloss 0.5099 vs 0.5093 · edge bets 1: won 0%, ROI -100% |
| 2026-10 | 12146 windows · right 75% vs Kalshi 75% · logloss 0.5057 vs 0.5055 · edge bets 4: won 50%, ROI -7% |
| 2026-11 | 14294 windows · right 75% vs Kalshi 75% · logloss 0.5005 vs 0.5003 · edge bets 11: won 55%, ROI -0% |

Strongest signals: `dmid5` +0.034, `m_NATGAS` +0.029, `m_PALLADIUM` -0.025, `m_BRENT` +0.023, `s_EU` +0.019

## Cheap-spike alerts
Contracts at 20¢ or less, 2-13 min left. Buy at the ask + fee, sell at 2x (at least +10¢) if the bid gets there before the close, otherwise hold to settlement. Alert when expected profit ≥ 3¢ per contract.

| Market | Weeks test | Months test | Proven |
|---|---|---|---|
| GOLD | setups 1,686, target reached normally 25% | setups 17,066, target reached normally 20% | — |
| SILVER | setups 1,711, target reached normally 22% | setups 17,173, target reached normally 22% | — |
| WTI | setups 1,571, target reached normally 22% | setups 18,599, target reached normally 21% | — |
| BRENT | setups 1,781, target reached normally 16% | setups 11,872, target reached normally 17% | — |
| COPPER | setups 1,926, target reached normally 22% | setups 19,647, target reached normally 16% | — |
| NATGAS | setups 1,955, target reached normally 16% | setups 19,739, target reached normally 16% | — |
| PALLADIUM | setups 1,741, target reached normally 17% | setups 14,514, target reached normally 16% | — |
| PLATINUM | setups 1,913, target reached normally 20% | setups 16,366, target reached normally 17% | — |

**All weeks:** setups 14,284, target reached normally 20%

**All months:** setups 134,976, target reached normally 18%
