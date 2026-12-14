# Kalshi commodity 15-min model report
Trained 2026-12-14 14:56 ET

Model = Kalshi's own price + what it misses (quote changes, spread, volume, order flow, big-money flow, time left, session, market).
**Weeks** = trained on the older 70% of the last 3 weeks, tested on the newest 30%. **Months** = trained on the 3 weeks, tested on older months it never saw. Edge bets buy at the ask + fee when the model beats it by 4+ pts (≤70¢), held to settlement.
Order-flow coverage: 100% of rows · commodity whale events on file: 51733

| Market | Weeks test | Months test | Proven |
|---|---|---|---|
| GOLD | 402 windows · right 74% vs Kalshi 74% · logloss 0.5249 vs 0.5252 | 4018 windows · right 75% vs Kalshi 75% · logloss 0.5031 vs 0.5031 | — |
| SILVER | 402 windows · right 76% vs Kalshi 76% · logloss 0.4847 vs 0.4838 | 4002 windows · right 74% vs Kalshi 74% · logloss 0.5097 vs 0.5098 | — |
| WTI | 429 windows · right 73% vs Kalshi 74% · logloss 0.519 vs 0.5183 | 4356 windows · right 75% vs Kalshi 75% · logloss 0.5036 vs 0.5035 | — |
| BRENT | 445 windows · right 74% vs Kalshi 74% · logloss 0.5035 vs 0.5034 | 2282 windows · right 76% vs Kalshi 76% · logloss 0.4932 vs 0.4936 | — |
| COPPER | 402 windows · right 74% vs Kalshi 74% · logloss 0.5049 vs 0.5053 | 4000 windows · right 76% vs Kalshi 76% · logloss 0.495 vs 0.4948 | — |
| NATGAS | 430 windows · right 75% vs Kalshi 75% · logloss 0.4943 vs 0.4914 | 4355 windows · right 75% vs Kalshi 75% · logloss 0.4998 vs 0.4995 | — |
| PALLADIUM | 401 windows · right 75% vs Kalshi 75% · logloss 0.5078 vs 0.507 | 3124 windows · right 75% vs Kalshi 75% · logloss 0.5025 vs 0.5035 | — |
| PLATINUM | 401 windows · right 76% vs Kalshi 77% · logloss 0.4696 vs 0.4681 | 3479 windows · right 75% vs Kalshi 74% · logloss 0.5083 vs 0.5085 | — |

**All weeks:** 3312 windows · right 75% vs Kalshi 75% · logloss 0.5013 vs 0.5005

**All months:** 29616 windows · right 75% vs Kalshi 75% · logloss 0.5022 vs 0.5023

| Month | Result |
|---|---|
| 2026-09 | 5642 windows · right 75% vs Kalshi 75% · logloss 0.5053 vs 0.5048 |
| 2026-10 | 12146 windows · right 75% vs Kalshi 75% · logloss 0.5052 vs 0.5055 |
| 2026-11 | 11828 windows · right 75% vs Kalshi 75% · logloss 0.4976 vs 0.4978 |

Strongest signals: `dmid5` +0.030, `m_PALLADIUM` -0.029, `m_NATGAS` +0.027, `s_EU` +0.021, `m_BRENT` +0.018

## Cheap-spike alerts
Contracts at 20¢ or less, 2-13 min left. Buy at the ask + fee, sell at 2x (at least +10¢) if the bid gets there before the close, otherwise hold to settlement. Alert when expected profit ≥ 3¢ per contract.

| Market | Weeks test | Months test | Proven |
|---|---|---|---|
| GOLD | setups 1,680, target reached normally 24% | setups 16,395, target reached normally 20% | — |
| SILVER | setups 1,751, target reached normally 21% | setups 16,433, target reached normally 22% | — |
| WTI | setups 1,641, target reached normally 21% | setups 17,873, target reached normally 20% | — |
| BRENT | setups 1,935, target reached normally 15% | setups 10,352, target reached normally 16% | — |
| COPPER | setups 1,865, target reached normally 20% | setups 18,839, target reached normally 16% | — |
| NATGAS | setups 1,944, target reached normally 17% | setups 18,973, target reached normally 16% | — |
| PALLADIUM | setups 1,666, target reached normally 17% | setups 13,198, target reached normally 15% | — |
| PLATINUM | setups 2,014, target reached normally 18% | setups 14,977, target reached normally 17% | — |

**All weeks:** setups 14,496, target reached normally 19%

**All months:** setups 127,040, target reached normally 18%
