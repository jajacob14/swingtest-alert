# Kalshi commodity 15-min model report
Trained 2026-12-03 15:04 ET

Model = Kalshi's own price + what it misses (quote changes, spread, volume, order flow, big-money flow, time left, session, market).
**Weeks** = trained on the older 70% of the last 3 weeks, tested on the newest 30%. **Months** = trained on the 3 weeks, tested on older months it never saw. Edge bets buy at the ask + fee when the model beats it by 4+ pts (≤70¢), held to settlement.
Order-flow coverage: 100% of rows · commodity whale events on file: 38628

| Market | Weeks test | Months test | Proven |
|---|---|---|---|
| GOLD | 395 windows · right 74% vs Kalshi 73% · logloss 0.5144 vs 0.5137 | 3839 windows · right 74% vs Kalshi 74% · logloss 0.5056 vs 0.5053 | — |
| SILVER | 396 windows · right 76% vs Kalshi 76% · logloss 0.4967 vs 0.4966 | 3823 windows · right 74% vs Kalshi 74% · logloss 0.5126 vs 0.5123 | — |
| WTI | 448 windows · right 73% vs Kalshi 73% · logloss 0.5071 vs 0.5065 | 4092 windows · right 75% vs Kalshi 75% · logloss 0.506 vs 0.5057 | — |
| BRENT | 448 windows · right 76% vs Kalshi 76% · logloss 0.489 vs 0.4898 | 1571 windows · right 75% vs Kalshi 76% · logloss 0.4983 vs 0.4981 | — |
| COPPER | 395 windows · right 75% vs Kalshi 75% · logloss 0.4975 vs 0.4978 | 3717 windows · right 76% vs Kalshi 76% · logloss 0.4935 vs 0.4927 | — |
| NATGAS | 449 windows · right 76% vs Kalshi 76% · logloss 0.4941 vs 0.4944 · edge bets 2: won 50%, ROI -2% | 3990 windows · right 75% vs Kalshi 75% · logloss 0.502 vs 0.5008 | — |
| PALLADIUM | 395 windows · right 73% vs Kalshi 74% · logloss 0.5277 vs 0.5267 | 2496 windows · right 75% vs Kalshi 75% · logloss 0.5003 vs 0.5004 | — |
| PLATINUM | 396 windows · right 74% vs Kalshi 74% · logloss 0.5118 vs 0.5118 | 2851 windows · right 75% vs Kalshi 75% · logloss 0.509 vs 0.5088 | — |

**All weeks:** 3322 windows · right 75% vs Kalshi 74% · logloss 0.5043 vs 0.5042 · edge bets 2: won 50%, ROI -2%

**All months:** 26379 windows · right 75% vs Kalshi 75% · logloss 0.5038 vs 0.5034

| Month | Result |
|---|---|
| 2026-08 | 944 windows · right 75% vs Kalshi 75% · logloss 0.4983 vs 0.4979 |
| 2026-09 | 6734 windows · right 74% vs Kalshi 74% · logloss 0.5088 vs 0.5083 |
| 2026-10 | 12146 windows · right 74% vs Kalshi 75% · logloss 0.506 vs 0.5055 |
| 2026-11 | 6555 windows · right 76% vs Kalshi 76% · logloss 0.4952 vs 0.495 |

Strongest signals: `m_NATGAS` +0.024, `tleft` -0.020, `m_BRENT` +0.019, `m_COPPER` -0.018, `m_PALLADIUM` -0.017

## Cheap-spike alerts
Contracts at 20¢ or less, 2-13 min left. Buy at the ask + fee, sell at 2x (at least +10¢) if the bid gets there before the close, otherwise hold to settlement. Alert when expected profit ≥ 3¢ per contract.

| Market | Weeks test | Months test | Proven |
|---|---|---|---|
| GOLD | setups 1,654, target reached normally 24% | setups 15,563, target reached normally 20% | — |
| SILVER | setups 1,682, target reached normally 22% | setups 15,512, target reached normally 22% | — |
| WTI | setups 1,642, target reached normally 16% | setups 16,811, target reached normally 21% | — |
| BRENT | setups 2,004, target reached normally 16% | setups 6,998, target reached normally 15% | — |
| COPPER | setups 1,935, target reached normally 19% | setups 17,152, target reached normally 15% | — |
| NATGAS | setups 1,977, target reached normally 17% | setups 17,778, target reached normally 16% | — |
| PALLADIUM | setups 1,813, target reached normally 18% | setups 10,376, target reached normally 15% | — |
| PLATINUM | setups 1,909, target reached normally 21% | setups 11,880, target reached normally 16% | — |

**All weeks:** setups 14,616, target reached normally 19%

**All months:** setups 112,070, target reached normally 18%
