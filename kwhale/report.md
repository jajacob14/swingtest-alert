# Kalshi commodity 15-min model report
Trained 2026-12-16 18:27 ET

Model = Kalshi's own price + what it misses (quote changes, spread, volume, order flow, big-money flow, time left, session, market).
**Weeks** = trained on the older 70% of the last 3 weeks, tested on the newest 30%. **Months** = trained on the 3 weeks, tested on older months it never saw. Edge bets buy at the ask + fee when the model beats it by 4+ pts (≤70¢), held to settlement.
Order-flow coverage: 100% of rows · commodity whale events on file: 55304

| Market | Weeks test | Months test | Proven |
|---|---|---|---|
| GOLD | 402 windows · right 74% vs Kalshi 74% · logloss 0.5169 vs 0.5182 | 4153 windows · right 75% vs Kalshi 75% · logloss 0.5024 vs 0.5014 · edge bets 3: won 67%, ROI +22% | — |
| SILVER | 402 windows · right 75% vs Kalshi 74% · logloss 0.5075 vs 0.508 | 4137 windows · right 74% vs Kalshi 74% · logloss 0.5092 vs 0.5084 | — |
| WTI | 425 windows · right 74% vs Kalshi 74% · logloss 0.5198 vs 0.5203 | 4506 windows · right 75% vs Kalshi 75% · logloss 0.5069 vs 0.5058 | — |
| BRENT | 442 windows · right 74% vs Kalshi 74% · logloss 0.5111 vs 0.5104 | 2488 windows · right 76% vs Kalshi 76% · logloss 0.4961 vs 0.495 | — |
| COPPER | 402 windows · right 75% vs Kalshi 75% · logloss 0.5103 vs 0.5123 | 4136 windows · right 76% vs Kalshi 75% · logloss 0.4976 vs 0.4969 | — |
| NATGAS | 425 windows · right 73% vs Kalshi 74% · logloss 0.5194 vs 0.5191 | 4505 windows · right 75% vs Kalshi 75% · logloss 0.5001 vs 0.4995 | — |
| PALLADIUM | 402 windows · right 76% vs Kalshi 76% · logloss 0.4884 vs 0.4913 | 3315 windows · right 75% vs Kalshi 75% · logloss 0.5064 vs 0.5072 | — |
| PLATINUM | 401 windows · right 76% vs Kalshi 76% · logloss 0.49 vs 0.4901 | 3670 windows · right 74% vs Kalshi 74% · logloss 0.5118 vs 0.5112 | — |

**All weeks:** 3301 windows · right 75% vs Kalshi 75% · logloss 0.5082 vs 0.509

**All months:** 30910 windows · right 75% vs Kalshi 75% · logloss 0.504 vs 0.5033 · edge bets 3: won 67%, ROI +22%

| Month | Result |
|---|---|
| 2026-09 | 5363 windows · right 74% vs Kalshi 75% · logloss 0.5073 vs 0.506 |
| 2026-10 | 12146 windows · right 75% vs Kalshi 75% · logloss 0.506 vs 0.5055 · edge bets 1: won 100%, ROI +75% |
| 2026-11 | 13401 windows · right 75% vs Kalshi 75% · logloss 0.5008 vs 0.5002 · edge bets 2: won 50%, ROI -6% |

Strongest signals: `dmid5` +0.031, `m_NATGAS` +0.030, `m_PALLADIUM` -0.027, `m_BRENT` +0.022, `s_EU` +0.018

## Cheap-spike alerts
Contracts at 20¢ or less, 2-13 min left. Buy at the ask + fee, sell at 2x (at least +10¢) if the bid gets there before the close, otherwise hold to settlement. Alert when expected profit ≥ 3¢ per contract.

| Market | Weeks test | Months test | Proven |
|---|---|---|---|
| GOLD | setups 1,621, target reached normally 24% | setups 16,980, target reached normally 20% | — |
| SILVER | setups 1,676, target reached normally 22% | setups 17,013, target reached normally 22% | — |
| WTI | setups 1,620, target reached normally 22% | setups 18,462, target reached normally 21% | — |
| BRENT | setups 1,874, target reached normally 16% | setups 11,301, target reached normally 16% | — |
| COPPER | setups 1,891, target reached normally 22% | setups 19,489, target reached normally 16% | — |
| NATGAS | setups 1,873, target reached normally 17% | setups 19,680, target reached normally 16% | — |
| PALLADIUM | setups 1,704, target reached normally 17% | setups 14,024, target reached normally 16% | — |
| PLATINUM | setups 1,941, target reached normally 20% | setups 15,841, target reached normally 17% | — |

**All weeks:** setups 14,200, target reached normally 20%

**All months:** setups 132,790, target reached normally 18%
