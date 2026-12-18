# Kalshi commodity 15-min model report
Trained 2026-12-18 13:57 ET

Model = Kalshi's own price + what it misses (quote changes, spread, volume, order flow, big-money flow, time left, session, market).
**Weeks** = trained on the older 70% of the last 3 weeks, tested on the newest 30%. **Months** = trained on the 3 weeks, tested on older months it never saw. Edge bets buy at the ask + fee when the model beats it by 4+ pts (≤70¢), held to settlement.
Order-flow coverage: 100% of rows · commodity whale events on file: 58285

| Market | Weeks test | Months test | Proven |
|---|---|---|---|
| GOLD | 414 windows · right 73% vs Kalshi 72% · logloss 0.533 vs 0.5337 | 4207 windows · right 75% vs Kalshi 75% · logloss 0.5013 vs 0.5007 · edge bets 22: won 46%, ROI -17% | — |
| SILVER | 413 windows · right 75% vs Kalshi 75% · logloss 0.4992 vs 0.5006 | 4191 windows · right 74% vs Kalshi 74% · logloss 0.509 vs 0.5081 · edge bets 4: won 50%, ROI -14% | — |
| WTI | 413 windows · right 75% vs Kalshi 75% · logloss 0.5121 vs 0.5134 | 4575 windows · right 74% vs Kalshi 74% · logloss 0.5087 vs 0.5081 | — |
| BRENT | 420 windows · right 74% vs Kalshi 74% · logloss 0.5137 vs 0.515 | 2654 windows · right 75% vs Kalshi 75% · logloss 0.4992 vs 0.4988 · edge bets 2: won 100%, ROI +89% | — |
| COPPER | 413 windows · right 76% vs Kalshi 76% · logloss 0.5029 vs 0.5037 | 4191 windows · right 75% vs Kalshi 75% · logloss 0.499 vs 0.4988 | — |
| NATGAS | 413 windows · right 75% vs Kalshi 75% · logloss 0.4995 vs 0.4973 | 4575 windows · right 75% vs Kalshi 75% · logloss 0.503 vs 0.5024 | — |
| PALLADIUM | 412 windows · right 77% vs Kalshi 77% · logloss 0.4864 vs 0.4872 | 3466 windows · right 75% vs Kalshi 75% · logloss 0.5051 vs 0.5061 | — |
| PLATINUM | 413 windows · right 76% vs Kalshi 75% · logloss 0.4989 vs 0.4999 | 3821 windows · right 74% vs Kalshi 74% · logloss 0.5098 vs 0.5096 | — |

**All weeks:** 3311 windows · right 75% vs Kalshi 75% · logloss 0.5057 vs 0.5063

**All months:** 31680 windows · right 75% vs Kalshi 75% · logloss 0.5046 vs 0.5042 · edge bets 28: won 50%, ROI -9%

| Month | Result |
|---|---|
| 2026-09 | 4880 windows · right 74% vs Kalshi 74% · logloss 0.5107 vs 0.5098 · edge bets 3: won 0%, ROI -100% |
| 2026-10 | 12146 windows · right 75% vs Kalshi 75% · logloss 0.5057 vs 0.5055 · edge bets 8: won 75%, ROI +40% |
| 2026-11 | 14654 windows · right 75% vs Kalshi 75% · logloss 0.5015 vs 0.5012 · edge bets 17: won 47%, ROI -16% |

Strongest signals: `dmid5` +0.032, `m_NATGAS` +0.026, `m_BRENT` +0.022, `m_PALLADIUM` -0.022, `s_EU` +0.019

## Cheap-spike alerts
Contracts at 20¢ or less, 2-13 min left. Buy at the ask + fee, sell at 2x (at least +10¢) if the bid gets there before the close, otherwise hold to settlement. Alert when expected profit ≥ 3¢ per contract.

| Market | Weeks test | Months test | Proven |
|---|---|---|---|
| GOLD | setups 1,683, target reached normally 25% | setups 17,175, target reached normally 20% | — |
| SILVER | setups 1,713, target reached normally 22% | setups 17,264, target reached normally 22% | — |
| WTI | setups 1,614, target reached normally 23% | setups 18,633, target reached normally 21% | — |
| BRENT | setups 1,784, target reached normally 17% | setups 12,054, target reached normally 17% | — |
| COPPER | setups 1,977, target reached normally 22% | setups 19,710, target reached normally 16% | — |
| NATGAS | setups 1,911, target reached normally 16% | setups 19,772, target reached normally 16% | — |
| PALLADIUM | setups 1,781, target reached normally 17% | setups 14,724, target reached normally 16% | — |
| PLATINUM | setups 1,926, target reached normally 21% | setups 16,553, target reached normally 17% | — |

**All weeks:** setups 14,389, target reached normally 20%

**All months:** setups 135,885, target reached normally 18%
