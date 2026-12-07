# Kalshi commodity 15-min model report
Trained 2026-12-07 07:39 ET

Model = Kalshi's own price + what it misses (quote changes, spread, volume, order flow, big-money flow, time left, session, market).
**Weeks** = trained on the older 70% of the last 3 weeks, tested on the newest 30%. **Months** = trained on the 3 weeks, tested on older months it never saw. Edge bets buy at the ask + fee when the model beats it by 4+ pts (≤70¢), held to settlement.
Order-flow coverage: 100% of rows · commodity whale events on file: 41884

| Market | Weeks test | Months test | Proven |
|---|---|---|---|
| GOLD | 398 windows · right 74% vs Kalshi 74% · logloss 0.5124 vs 0.5117 | 3818 windows · right 74% vs Kalshi 74% · logloss 0.5082 vs 0.5081 | — |
| SILVER | 398 windows · right 76% vs Kalshi 76% · logloss 0.4995 vs 0.4986 | 3802 windows · right 74% vs Kalshi 74% · logloss 0.5117 vs 0.512 | — |
| WTI | 443 windows · right 75% vs Kalshi 75% · logloss 0.4907 vs 0.4899 | 4106 windows · right 75% vs Kalshi 75% · logloss 0.5049 vs 0.5051 | — |
| BRENT | 443 windows · right 77% vs Kalshi 77% · logloss 0.4877 vs 0.4877 | 1757 windows · right 75% vs Kalshi 75% · logloss 0.4983 vs 0.4984 | — |
| COPPER | 399 windows · right 75% vs Kalshi 75% · logloss 0.4903 vs 0.4884 | 3800 windows · right 76% vs Kalshi 76% · logloss 0.4933 vs 0.4932 | — |
| NATGAS | 444 windows · right 76% vs Kalshi 76% · logloss 0.4795 vs 0.4779 · edge bets 5: won 40%, ROI -25% | 4106 windows · right 75% vs Kalshi 75% · logloss 0.5008 vs 0.5 | — |
| PALLADIUM | 398 windows · right 74% vs Kalshi 74% · logloss 0.5061 vs 0.5053 | 2648 windows · right 75% vs Kalshi 75% · logloss 0.5016 vs 0.5017 | — |
| PLATINUM | 399 windows · right 74% vs Kalshi 74% · logloss 0.5098 vs 0.5091 | 3003 windows · right 75% vs Kalshi 74% · logloss 0.5092 vs 0.5097 | — |

**All weeks:** 3322 windows · right 75% vs Kalshi 75% · logloss 0.4964 vs 0.4955 · edge bets 5: won 40%, ROI -25%

**All months:** 27040 windows · right 75% vs Kalshi 75% · logloss 0.5038 vs 0.5038

| Month | Result |
|---|---|
| 2026-08 | 287 windows · right 76% vs Kalshi 76% · logloss 0.4855 vs 0.4848 |
| 2026-09 | 6734 windows · right 74% vs Kalshi 74% · logloss 0.5085 vs 0.5083 |
| 2026-10 | 12146 windows · right 75% vs Kalshi 75% · logloss 0.5054 vs 0.5055 |
| 2026-11 | 7873 windows · right 75% vs Kalshi 75% · logloss 0.4977 vs 0.4977 |

Strongest signals: `m_PALLADIUM` -0.026, `tleft` -0.026, `m_NATGAS` +0.025, `s_ASIA` -0.023, `dmid5` +0.019

## Cheap-spike alerts
Contracts at 20¢ or less, 2-13 min left. Buy at the ask + fee, sell at 2x (at least +10¢) if the bid gets there before the close, otherwise hold to settlement. Alert when expected profit ≥ 3¢ per contract.

| Market | Weeks test | Months test | Proven |
|---|---|---|---|
| GOLD | setups 1,664, target reached normally 23% | setups 15,481, target reached normally 21% | — |
| SILVER | setups 1,686, target reached normally 23% | setups 15,403, target reached normally 21% | — |
| WTI | setups 1,661, target reached normally 14% | setups 16,830, target reached normally 20% | — |
| BRENT | setups 2,025, target reached normally 16% | setups 7,832, target reached normally 16% | — |
| COPPER | setups 1,935, target reached normally 20% | setups 17,620, target reached normally 15% | — |
| NATGAS | setups 1,929, target reached normally 14% | setups 18,158, target reached normally 16% | — |
| PALLADIUM | setups 1,748, target reached normally 17% | setups 11,139, target reached normally 15% | — |
| PLATINUM | setups 1,919, target reached normally 21% | setups 12,587, target reached normally 16% | — |

**All weeks:** setups 14,567, target reached normally 18%

**All months:** setups 115,050, target reached normally 18%
