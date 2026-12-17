# Kalshi commodity 15-min model report
Trained 2026-12-17 03:36 ET

Model = Kalshi's own price + what it misses (quote changes, spread, volume, order flow, big-money flow, time left, session, market).
**Weeks** = trained on the older 70% of the last 3 weeks, tested on the newest 30%. **Months** = trained on the 3 weeks, tested on older months it never saw. Edge bets buy at the ask + fee when the model beats it by 4+ pts (≤70¢), held to settlement.
Order-flow coverage: 100% of rows · commodity whale events on file: 55697

| Market | Weeks test | Months test | Proven |
|---|---|---|---|
| GOLD | 401 windows · right 74% vs Kalshi 74% · logloss 0.5236 vs 0.5247 | 4168 windows · right 75% vs Kalshi 75% · logloss 0.5021 vs 0.5012 · edge bets 15: won 40%, ROI -28% | — |
| SILVER | 402 windows · right 76% vs Kalshi 76% · logloss 0.4972 vs 0.4975 | 4151 windows · right 74% vs Kalshi 74% · logloss 0.5095 vs 0.5084 · edge bets 1: won 0%, ROI -100% | — |
| WTI | 424 windows · right 73% vs Kalshi 73% · logloss 0.5299 vs 0.5312 | 4520 windows · right 74% vs Kalshi 75% · logloss 0.5069 vs 0.5057 | — |
| BRENT | 442 windows · right 74% vs Kalshi 74% · logloss 0.5225 vs 0.5226 | 2523 windows · right 75% vs Kalshi 75% · logloss 0.4968 vs 0.4956 | — |
| COPPER | 401 windows · right 75% vs Kalshi 75% · logloss 0.5062 vs 0.5084 | 4150 windows · right 76% vs Kalshi 76% · logloss 0.497 vs 0.4961 | — |
| NATGAS | 425 windows · right 74% vs Kalshi 74% · logloss 0.5135 vs 0.5128 | 4519 windows · right 75% vs Kalshi 75% · logloss 0.5005 vs 0.4997 | — |
| PALLADIUM | 401 windows · right 76% vs Kalshi 76% · logloss 0.4857 vs 0.4882 | 3350 windows · right 75% vs Kalshi 75% · logloss 0.5054 vs 0.5062 | — |
| PLATINUM | 402 windows · right 77% vs Kalshi 76% · logloss 0.4834 vs 0.4843 | 3705 windows · right 74% vs Kalshi 74% · logloss 0.5115 vs 0.5106 | — |

**All weeks:** 3298 windows · right 75% vs Kalshi 75% · logloss 0.5082 vs 0.5091

**All months:** 31086 windows · right 75% vs Kalshi 75% · logloss 0.5039 vs 0.5031 · edge bets 16: won 38%, ROI -32%

| Month | Result |
|---|---|
| 2026-09 | 5259 windows · right 74% vs Kalshi 75% · logloss 0.5072 vs 0.5058 · edge bets 2: won 0%, ROI -100% |
| 2026-10 | 12146 windows · right 74% vs Kalshi 75% · logloss 0.5061 vs 0.5055 · edge bets 6: won 67%, ROI +21% |
| 2026-11 | 13681 windows · right 75% vs Kalshi 75% · logloss 0.5005 vs 0.4998 · edge bets 8: won 25%, ROI -55% |

Strongest signals: `dmid5` +0.032, `m_NATGAS` +0.028, `m_PALLADIUM` -0.024, `m_BRENT` +0.022, `s_EU` +0.017

## Cheap-spike alerts
Contracts at 20¢ or less, 2-13 min left. Buy at the ask + fee, sell at 2x (at least +10¢) if the bid gets there before the close, otherwise hold to settlement. Alert when expected profit ≥ 3¢ per contract.

| Market | Weeks test | Months test | Proven |
|---|---|---|---|
| GOLD | setups 1,633, target reached normally 24% | setups 17,022, target reached normally 20% | — |
| SILVER | setups 1,682, target reached normally 21% | setups 17,091, target reached normally 22% | — |
| WTI | setups 1,607, target reached normally 22% | setups 18,519, target reached normally 21% | — |
| BRENT | setups 1,845, target reached normally 15% | setups 11,473, target reached normally 17% | — |
| COPPER | setups 1,882, target reached normally 22% | setups 19,568, target reached normally 16% | — |
| NATGAS | setups 1,899, target reached normally 16% | setups 19,735, target reached normally 16% | — |
| PALLADIUM | setups 1,698, target reached normally 17% | setups 14,191, target reached normally 16% | — |
| PLATINUM | setups 1,909, target reached normally 20% | setups 16,023, target reached normally 17% | — |

**All weeks:** setups 14,155, target reached normally 20%

**All months:** setups 133,622, target reached normally 18%
