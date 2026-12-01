# Kalshi commodity 15-min model report
Trained 2026-12-01 06:43 ET

Model = Kalshi's own price + what it misses (quote changes, spread, volume, order flow, big-money flow, time left, session, market).
**Weeks** = trained on the older 70% of the last 3 weeks, tested on the newest 30%. **Months** = trained on the 3 weeks, tested on older months it never saw. Edge bets buy at the ask + fee when the model beats it by 4+ pts (≤70¢), held to settlement.
Order-flow coverage: 100% of rows · commodity whale events on file: 34756

| Market | Weeks test | Months test | Proven |
|---|---|---|---|
| GOLD | 390 windows · right 76% vs Kalshi 76% · logloss 0.4857 vs 0.4847 | 3733 windows · right 74% vs Kalshi 74% · logloss 0.5061 vs 0.505 | — |
| SILVER | 389 windows · right 77% vs Kalshi 77% · logloss 0.4717 vs 0.4716 | 3717 windows · right 74% vs Kalshi 74% · logloss 0.5114 vs 0.5112 | — |
| WTI | 458 windows · right 74% vs Kalshi 73% · logloss 0.5219 vs 0.5207 | 3975 windows · right 74% vs Kalshi 75% · logloss 0.507 vs 0.5068 | — |
| BRENT | 457 windows · right 75% vs Kalshi 76% · logloss 0.5011 vs 0.5019 | 1353 windows · right 75% vs Kalshi 76% · logloss 0.4996 vs 0.4984 · edge bets 4: won 50%, ROI -3% | — |
| COPPER | 391 windows · right 74% vs Kalshi 73% · logloss 0.5049 vs 0.5059 | 3509 windows · right 76% vs Kalshi 76% · logloss 0.4928 vs 0.4922 | — |
| NATGAS | 458 windows · right 75% vs Kalshi 75% · logloss 0.516 vs 0.5169 · edge bets 4: won 100%, ROI +97% | 3772 windows · right 75% vs Kalshi 75% · logloss 0.4999 vs 0.4985 · edge bets 15: won 53%, ROI +3% | — |
| PALLADIUM | 389 windows · right 75% vs Kalshi 75% · logloss 0.5161 vs 0.5156 | 2288 windows · right 75% vs Kalshi 75% · logloss 0.4995 vs 0.4988 | — |
| PLATINUM | 390 windows · right 76% vs Kalshi 76% · logloss 0.4953 vs 0.495 | 2643 windows · right 75% vs Kalshi 75% · logloss 0.5051 vs 0.505 | — |

**All weeks:** 3322 windows · right 75% vs Kalshi 75% · logloss 0.5024 vs 0.5024 · edge bets 4: won 100%, ROI +97%

**All months:** 24990 windows · right 75% vs Kalshi 75% · logloss 0.5032 vs 0.5025 · edge bets 19: won 53%, ROI +2%

| Month | Result |
|---|---|
| 2026-08 | 1249 windows · right 75% vs Kalshi 75% · logloss 0.5028 vs 0.502 |
| 2026-09 | 6734 windows · right 74% vs Kalshi 74% · logloss 0.5089 vs 0.5083 · edge bets 9: won 44%, ROI -15% |
| 2026-10 | 12146 windows · right 74% vs Kalshi 75% · logloss 0.506 vs 0.5055 · edge bets 9: won 56%, ROI +8% |
| 2026-11 | 4861 windows · right 76% vs Kalshi 76% · logloss 0.4876 vs 0.4865 · edge bets 1: won 100%, ROI +108% |

Strongest signals: `tleft` -0.026, `m_NATGAS` +0.026, `m_BRENT` +0.023, `m_COPPER` -0.022, `m_PALLADIUM` -0.021

## Cheap-spike alerts
Contracts at 20¢ or less, 2-13 min left. Buy at the ask + fee, sell at 2x (at least +10¢) if the bid gets there before the close, otherwise hold to settlement. Alert when expected profit ≥ 3¢ per contract.

| Market | Weeks test | Months test | Proven |
|---|---|---|---|
| GOLD | setups 1,625, target reached normally 20% | setups 15,094, target reached normally 20% | — |
| SILVER | setups 1,690, target reached normally 23% | setups 15,080, target reached normally 22% | — |
| WTI | setups 1,724, target reached normally 20% | setups 16,233, target reached normally 20% | — |
| BRENT | setups 2,068, target reached normally 19% | setups 5,933, target reached normally 15% | — |
| COPPER | setups 1,842, target reached normally 20% | setups 16,104, target reached normally 15% | — |
| NATGAS | setups 1,902, target reached normally 21% | setups 16,841, target reached normally 16% | — |
| PALLADIUM | setups 1,844, target reached normally 20% | setups 9,396, target reached normally 14% | — |
| PLATINUM | setups 1,904, target reached normally 20% | setups 10,946, target reached normally 16% | — |

**All weeks:** setups 14,599, target reached normally 20%

**All months:** setups 105,627, target reached normally 18%
