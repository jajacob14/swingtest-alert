# Kalshi commodity 15-min model report
Trained 2026-12-01 18:13 ET

Model = Kalshi's own price + what it misses (quote changes, spread, volume, order flow, big-money flow, time left, session, market).
**Weeks** = trained on the older 70% of the last 3 weeks, tested on the newest 30%. **Months** = trained on the 3 weeks, tested on older months it never saw. Edge bets buy at the ask + fee when the model beats it by 4+ pts (≤70¢), held to settlement.
Order-flow coverage: 100% of rows · commodity whale events on file: 35709

| Market | Weeks test | Months test | Proven |
|---|---|---|---|
| GOLD | 390 windows · right 75% vs Kalshi 75% · logloss 0.4891 vs 0.4884 | 3773 windows · right 74% vs Kalshi 74% · logloss 0.5064 vs 0.5055 | — |
| SILVER | 390 windows · right 75% vs Kalshi 75% · logloss 0.4901 vs 0.4896 | 3757 windows · right 74% vs Kalshi 74% · logloss 0.5112 vs 0.5108 | — |
| WTI | 458 windows · right 72% vs Kalshi 72% · logloss 0.5276 vs 0.5265 | 4019 windows · right 75% vs Kalshi 75% · logloss 0.5064 vs 0.5061 | — |
| BRENT | 458 windows · right 75% vs Kalshi 75% · logloss 0.5066 vs 0.5086 | 1399 windows · right 75% vs Kalshi 75% · logloss 0.5003 vs 0.4992 · edge bets 6: won 50%, ROI -3% | — |
| COPPER | 390 windows · right 73% vs Kalshi 73% · logloss 0.509 vs 0.5103 | 3551 windows · right 76% vs Kalshi 76% · logloss 0.4929 vs 0.4917 | — |
| NATGAS | 457 windows · right 75% vs Kalshi 75% · logloss 0.5109 vs 0.5108 · edge bets 9: won 78%, ROI +48% | 3818 windows · right 75% vs Kalshi 75% · logloss 0.5016 vs 0.4997 · edge bets 38: won 40%, ROI -23% | — |
| PALLADIUM | 390 windows · right 76% vs Kalshi 76% · logloss 0.5078 vs 0.5085 | 2330 windows · right 75% vs Kalshi 75% · logloss 0.5 vs 0.4996 | — |
| PLATINUM | 390 windows · right 75% vs Kalshi 75% · logloss 0.5048 vs 0.504 | 2685 windows · right 75% vs Kalshi 75% · logloss 0.5068 vs 0.5064 | — |

**All weeks:** 3323 windows · right 75% vs Kalshi 74% · logloss 0.5064 vs 0.5065 · edge bets 9: won 78%, ROI +48%

**All months:** 25332 windows · right 75% vs Kalshi 75% · logloss 0.5036 vs 0.5028 · edge bets 44: won 41%, ROI -20%

| Month | Result |
|---|---|
| 2026-08 | 1243 windows · right 75% vs Kalshi 75% · logloss 0.5028 vs 0.5021 |
| 2026-09 | 6734 windows · right 74% vs Kalshi 74% · logloss 0.509 vs 0.5083 · edge bets 15: won 47%, ROI -10% |
| 2026-10 | 12146 windows · right 74% vs Kalshi 75% · logloss 0.5063 vs 0.5055 · edge bets 24: won 38%, ROI -26% |
| 2026-11 | 5209 windows · right 76% vs Kalshi 76% · logloss 0.49 vs 0.4889 · edge bets 5: won 40%, ROI -22% |

Strongest signals: `tleft` -0.027, `m_NATGAS` +0.025, `m_PALLADIUM` -0.024, `m_BRENT` +0.023, `dmid5` +0.022

## Cheap-spike alerts
Contracts at 20¢ or less, 2-13 min left. Buy at the ask + fee, sell at 2x (at least +10¢) if the bid gets there before the close, otherwise hold to settlement. Alert when expected profit ≥ 3¢ per contract.

| Market | Weeks test | Months test | Proven |
|---|---|---|---|
| GOLD | setups 1,637, target reached normally 21% | setups 15,273, target reached normally 20% | — |
| SILVER | setups 1,668, target reached normally 23% | setups 15,243, target reached normally 22% | — |
| WTI | setups 1,706, target reached normally 20% | setups 16,401, target reached normally 20% | — |
| BRENT | setups 2,068, target reached normally 20% | setups 6,131, target reached normally 15% | — |
| COPPER | setups 1,823, target reached normally 20% | setups 16,324, target reached normally 15% | — |
| NATGAS | setups 1,892, target reached normally 20% | setups 17,038, target reached normally 16% | — |
| PALLADIUM | setups 1,892, target reached normally 20% | setups 9,581, target reached normally 14% | — |
| PLATINUM | setups 1,878, target reached normally 21% | setups 11,131, target reached normally 16% | — |

**All weeks:** setups 14,564, target reached normally 21%

**All months:** setups 107,122, target reached normally 18%
