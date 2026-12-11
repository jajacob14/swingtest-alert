# Kalshi commodity 15-min model report
Trained 2026-12-11 11:17 ET

Model = Kalshi's own price + what it misses (quote changes, spread, volume, order flow, big-money flow, time left, session, market).
**Weeks** = trained on the older 70% of the last 3 weeks, tested on the newest 30%. **Months** = trained on the 3 weeks, tested on older months it never saw. Edge bets buy at the ask + fee when the model beats it by 4+ pts (≤70¢), held to settlement.
Order-flow coverage: 100% of rows · commodity whale events on file: 49407

| Market | Weeks test | Months test | Proven |
|---|---|---|---|
| GOLD | 409 windows · right 73% vs Kalshi 73% · logloss 0.5326 vs 0.5333 | 4042 windows · right 74% vs Kalshi 74% · logloss 0.5072 vs 0.5072 | — |
| SILVER | 409 windows · right 75% vs Kalshi 75% · logloss 0.5079 vs 0.5075 | 4026 windows · right 74% vs Kalshi 74% · logloss 0.5111 vs 0.511 | — |
| WTI | 419 windows · right 73% vs Kalshi 73% · logloss 0.5226 vs 0.5215 | 4350 windows · right 75% vs Kalshi 75% · logloss 0.5044 vs 0.5042 | — |
| BRENT | 430 windows · right 74% vs Kalshi 74% · logloss 0.5052 vs 0.5053 | 2148 windows · right 76% vs Kalshi 76% · logloss 0.4956 vs 0.496 | — |
| COPPER | 409 windows · right 74% vs Kalshi 74% · logloss 0.5007 vs 0.5018 | 4025 windows · right 76% vs Kalshi 76% · logloss 0.4947 vs 0.4944 | — |
| NATGAS | 419 windows · right 75% vs Kalshi 75% · logloss 0.4774 vs 0.4773 | 4350 windows · right 75% vs Kalshi 75% · logloss 0.4999 vs 0.4992 | — |
| PALLADIUM | 410 windows · right 74% vs Kalshi 74% · logloss 0.5229 vs 0.5234 | 3019 windows · right 75% vs Kalshi 75% · logloss 0.5011 vs 0.5019 | — |
| PLATINUM | 409 windows · right 77% vs Kalshi 77% · logloss 0.4647 vs 0.4647 | 3374 windows · right 74% vs Kalshi 74% · logloss 0.509 vs 0.5092 | — |

**All weeks:** 3314 windows · right 74% vs Kalshi 74% · logloss 0.5043 vs 0.5044

**All months:** 29334 windows · right 75% vs Kalshi 75% · logloss 0.5032 vs 0.5031

| Month | Result |
|---|---|
| 2026-09 | 6287 windows · right 75% vs Kalshi 75% · logloss 0.5082 vs 0.5077 |
| 2026-10 | 12146 windows · right 75% vs Kalshi 75% · logloss 0.5054 vs 0.5055 |
| 2026-11 | 10901 windows · right 75% vs Kalshi 75% · logloss 0.4976 vs 0.4977 |

Strongest signals: `m_NATGAS` +0.032, `m_PALLADIUM` -0.028, `dmid5` +0.026, `tleft` -0.022, `s_ASIA` -0.017

## Cheap-spike alerts
Contracts at 20¢ or less, 2-13 min left. Buy at the ask + fee, sell at 2x (at least +10¢) if the bid gets there before the close, otherwise hold to settlement. Alert when expected profit ≥ 3¢ per contract.

| Market | Weeks test | Months test | Proven |
|---|---|---|---|
| GOLD | setups 1,669, target reached normally 25% | setups 16,441, target reached normally 21% | — |
| SILVER | setups 1,700, target reached normally 24% | setups 16,347, target reached normally 21% | — |
| WTI | setups 1,641, target reached normally 20% | setups 17,863, target reached normally 20% | — |
| BRENT | setups 1,977, target reached normally 16% | setups 9,721, target reached normally 16% | — |
| COPPER | setups 1,894, target reached normally 19% | setups 18,799, target reached normally 16% | — |
| NATGAS | setups 1,985, target reached normally 15% | setups 19,024, target reached normally 16% | — |
| PALLADIUM | setups 1,675, target reached normally 18% | setups 12,774, target reached normally 15% | — |
| PLATINUM | setups 2,037, target reached normally 18% | setups 14,429, target reached normally 17% | — |

**All weeks:** setups 14,578, target reached normally 19%

**All months:** setups 125,398, target reached normally 18%
