# Kalshi commodity 15-min model report
Trained 2026-12-19 01:25 ET

Model = Kalshi's own price + what it misses (quote changes, spread, volume, order flow, big-money flow, time left, session, market).
**Weeks** = trained on the older 70% of the last 3 weeks, tested on the newest 30%. **Months** = trained on the 3 weeks, tested on older months it never saw. Edge bets buy at the ask + fee when the model beats it by 4+ pts (≤70¢), held to settlement.
Order-flow coverage: 100% of rows · commodity whale events on file: 58798

| Market | Weeks test | Months test | Proven |
|---|---|---|---|
| GOLD | 406 windows · right 73% vs Kalshi 72% · logloss 0.5286 vs 0.5284 | 4186 windows · right 75% vs Kalshi 75% · logloss 0.5007 vs 0.5001 · edge bets 25: won 40%, ROI -26% | — |
| SILVER | 406 windows · right 75% vs Kalshi 75% · logloss 0.5023 vs 0.5031 | 4169 windows · right 74% vs Kalshi 75% · logloss 0.5084 vs 0.5076 · edge bets 4: won 50%, ROI -14% | — |
| WTI | 428 windows · right 74% vs Kalshi 74% · logloss 0.5237 vs 0.5247 | 4591 windows · right 74% vs Kalshi 74% · logloss 0.5099 vs 0.5094 | — |
| BRENT | 436 windows · right 73% vs Kalshi 73% · logloss 0.5227 vs 0.5239 | 2695 windows · right 75% vs Kalshi 75% · logloss 0.5008 vs 0.5006 · edge bets 2: won 100%, ROI +89% | — |
| COPPER | 405 windows · right 76% vs Kalshi 76% · logloss 0.5044 vs 0.5049 | 4169 windows · right 75% vs Kalshi 75% · logloss 0.4998 vs 0.4996 | — |
| NATGAS | 428 windows · right 74% vs Kalshi 74% · logloss 0.5146 vs 0.5122 | 4590 windows · right 75% vs Kalshi 75% · logloss 0.5027 vs 0.5024 | — |
| PALLADIUM | 405 windows · right 77% vs Kalshi 78% · logloss 0.4821 vs 0.4815 | 3470 windows · right 75% vs Kalshi 75% · logloss 0.5059 vs 0.5068 | — |
| PLATINUM | 406 windows · right 76% vs Kalshi 76% · logloss 0.4927 vs 0.4936 | 3825 windows · right 74% vs Kalshi 74% · logloss 0.5097 vs 0.5096 | — |

**All weeks:** 3320 windows · right 75% vs Kalshi 75% · logloss 0.5091 vs 0.5093

**All months:** 31695 windows · right 75% vs Kalshi 75% · logloss 0.5049 vs 0.5046 · edge bets 31: won 45%, ROI -17%

| Month | Result |
|---|---|
| 2026-09 | 4752 windows · right 74% vs Kalshi 74% · logloss 0.5108 vs 0.51 · edge bets 4: won 0%, ROI -100% |
| 2026-10 | 12146 windows · right 75% vs Kalshi 75% · logloss 0.5056 vs 0.5055 · edge bets 11: won 64%, ROI +18% |
| 2026-11 | 14797 windows · right 75% vs Kalshi 75% · logloss 0.5023 vs 0.5021 · edge bets 16: won 44%, ROI -21% |

Strongest signals: `dmid5` +0.032, `m_BRENT` +0.023, `m_NATGAS` +0.022, `m_WTI` +0.021, `m_PALLADIUM` -0.020

## Cheap-spike alerts
Contracts at 20¢ or less, 2-13 min left. Buy at the ask + fee, sell at 2x (at least +10¢) if the bid gets there before the close, otherwise hold to settlement. Alert when expected profit ≥ 3¢ per contract.

| Market | Weeks test | Months test | Proven |
|---|---|---|---|
| GOLD | setups 1,668, target reached normally 24% | setups 17,067, target reached normally 20% | — |
| SILVER | setups 1,682, target reached normally 23% | setups 17,167, target reached normally 22% | — |
| WTI | setups 1,636, target reached normally 22% | setups 18,580, target reached normally 21% | — |
| BRENT | setups 1,824, target reached normally 17% | setups 12,153, target reached normally 17% | — |
| COPPER | setups 1,961, target reached normally 22% | setups 19,612, target reached normally 16% | — |
| NATGAS | setups 1,945, target reached normally 16% | setups 19,794, target reached normally 16% | — |
| PALLADIUM | setups 1,757, target reached normally 17% | setups 14,740, target reached normally 16% | — |
| PLATINUM | setups 1,899, target reached normally 21% | setups 16,570, target reached normally 17% | — |

**All weeks:** setups 14,372, target reached normally 20%

**All months:** setups 135,683, target reached normally 18%
