# Kalshi commodity 15-min model report
Trained 2026-12-17 15:08 ET

Model = Kalshi's own price + what it misses (quote changes, spread, volume, order flow, big-money flow, time left, session, market).
**Weeks** = trained on the older 70% of the last 3 weeks, tested on the newest 30%. **Months** = trained on the 3 weeks, tested on older months it never saw. Edge bets buy at the ask + fee when the model beats it by 4+ pts (≤70¢), held to settlement.
Order-flow coverage: 100% of rows · commodity whale events on file: 56483

| Market | Weeks test | Months test | Proven |
|---|---|---|---|
| GOLD | 403 windows · right 73% vs Kalshi 73% · logloss 0.5309 vs 0.5306 | 4180 windows · right 75% vs Kalshi 75% · logloss 0.5014 vs 0.5005 · edge bets 8: won 50%, ROI -7% | — |
| SILVER | 403 windows · right 76% vs Kalshi 76% · logloss 0.4931 vs 0.4929 | 4164 windows · right 74% vs Kalshi 74% · logloss 0.5101 vs 0.509 · edge bets 1: won 0%, ROI -100% | — |
| WTI | 426 windows · right 73% vs Kalshi 73% · logloss 0.5442 vs 0.546 | 4534 windows · right 75% vs Kalshi 75% · logloss 0.5075 vs 0.5065 | — |
| BRENT | 438 windows · right 72% vs Kalshi 72% · logloss 0.5383 vs 0.5411 | 2563 windows · right 75% vs Kalshi 76% · logloss 0.4968 vs 0.496 | — |
| COPPER | 403 windows · right 75% vs Kalshi 75% · logloss 0.5065 vs 0.5072 | 4163 windows · right 75% vs Kalshi 75% · logloss 0.4978 vs 0.4973 | — |
| NATGAS | 425 windows · right 74% vs Kalshi 74% · logloss 0.5092 vs 0.5083 | 4534 windows · right 75% vs Kalshi 75% · logloss 0.5029 vs 0.5021 | — |
| PALLADIUM | 403 windows · right 76% vs Kalshi 76% · logloss 0.4895 vs 0.4912 | 3388 windows · right 75% vs Kalshi 75% · logloss 0.5046 vs 0.5053 | — |
| PLATINUM | 403 windows · right 77% vs Kalshi 77% · logloss 0.4818 vs 0.4825 | 3743 windows · right 74% vs Kalshi 74% · logloss 0.5107 vs 0.51 | — |

**All weeks:** 3304 windows · right 74% vs Kalshi 74% · logloss 0.5123 vs 0.513

**All months:** 31269 windows · right 75% vs Kalshi 75% · logloss 0.5042 vs 0.5036 · edge bets 9: won 44%, ROI -18%

| Month | Result |
|---|---|
| 2026-09 | 5132 windows · right 74% vs Kalshi 74% · logloss 0.5099 vs 0.5087 |
| 2026-10 | 12146 windows · right 74% vs Kalshi 75% · logloss 0.506 vs 0.5055 · edge bets 4: won 50%, ROI -7% |
| 2026-11 | 13991 windows · right 75% vs Kalshi 75% · logloss 0.5004 vs 0.4999 · edge bets 5: won 40%, ROI -26% |

Strongest signals: `dmid5` +0.032, `m_NATGAS` +0.027, `m_PALLADIUM` -0.023, `m_BRENT` +0.023, `s_EU` +0.016

## Cheap-spike alerts
Contracts at 20¢ or less, 2-13 min left. Buy at the ask + fee, sell at 2x (at least +10¢) if the bid gets there before the close, otherwise hold to settlement. Alert when expected profit ≥ 3¢ per contract.

| Market | Weeks test | Months test | Proven |
|---|---|---|---|
| GOLD | setups 1,689, target reached normally 25% | setups 17,065, target reached normally 20% | — |
| SILVER | setups 1,726, target reached normally 21% | setups 17,149, target reached normally 22% | — |
| WTI | setups 1,597, target reached normally 24% | setups 18,558, target reached normally 21% | — |
| BRENT | setups 1,804, target reached normally 17% | setups 11,676, target reached normally 17% | — |
| COPPER | setups 1,924, target reached normally 22% | setups 19,606, target reached normally 16% | — |
| NATGAS | setups 1,923, target reached normally 17% | setups 19,699, target reached normally 16% | — |
| PALLADIUM | setups 1,740, target reached normally 17% | setups 14,343, target reached normally 16% | — |
| PLATINUM | setups 1,938, target reached normally 20% | setups 16,198, target reached normally 17% | — |

**All weeks:** setups 14,341, target reached normally 20%

**All months:** setups 134,294, target reached normally 18%
