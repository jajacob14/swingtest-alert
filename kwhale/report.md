# Kalshi commodity 15-min model report
Trained 2026-12-06 00:35 ET

Model = Kalshi's own price + what it misses (quote changes, spread, volume, order flow, big-money flow, time left, session, market).
**Weeks** = trained on the older 70% of the last 3 weeks, tested on the newest 30%. **Months** = trained on the 3 weeks, tested on older months it never saw. Edge bets buy at the ask + fee when the model beats it by 4+ pts (≤70¢), held to settlement.
Order-flow coverage: 100% of rows · commodity whale events on file: 40908

| Market | Weeks test | Months test | Proven |
|---|---|---|---|
| GOLD | 397 windows · right 74% vs Kalshi 74% · logloss 0.5095 vs 0.5087 | 3880 windows · right 74% vs Kalshi 74% · logloss 0.5064 vs 0.5062 | — |
| SILVER | 397 windows · right 76% vs Kalshi 76% · logloss 0.4942 vs 0.4929 | 3864 windows · right 74% vs Kalshi 74% · logloss 0.5127 vs 0.5128 | — |
| WTI | 445 windows · right 74% vs Kalshi 74% · logloss 0.4976 vs 0.4967 | 4152 windows · right 74% vs Kalshi 75% · logloss 0.5076 vs 0.5074 | — |
| BRENT | 445 windows · right 77% vs Kalshi 77% · logloss 0.4809 vs 0.4802 | 1703 windows · right 75% vs Kalshi 75% · logloss 0.4994 vs 0.4994 | — |
| COPPER | 398 windows · right 74% vs Kalshi 75% · logloss 0.5008 vs 0.4988 | 3816 windows · right 76% vs Kalshi 76% · logloss 0.493 vs 0.4928 | — |
| NATGAS | 445 windows · right 75% vs Kalshi 75% · logloss 0.498 vs 0.4959 · edge bets 9: won 56%, ROI +3% | 4122 windows · right 75% vs Kalshi 75% · logloss 0.5017 vs 0.5006 | — |
| PALLADIUM | 397 windows · right 74% vs Kalshi 74% · logloss 0.5121 vs 0.5104 | 2595 windows · right 75% vs Kalshi 75% · logloss 0.5012 vs 0.5014 | — |
| PLATINUM | 398 windows · right 74% vs Kalshi 74% · logloss 0.5137 vs 0.5123 | 2950 windows · right 74% vs Kalshi 74% · logloss 0.5098 vs 0.51 | — |

**All weeks:** 3322 windows · right 75% vs Kalshi 75% · logloss 0.5003 vs 0.499 · edge bets 9: won 56%, ROI +3%

**All months:** 27082 windows · right 75% vs Kalshi 75% · logloss 0.5043 vs 0.5041

| Month | Result |
|---|---|
| 2026-08 | 756 windows · right 75% vs Kalshi 75% · logloss 0.499 vs 0.4981 |
| 2026-09 | 6734 windows · right 74% vs Kalshi 74% · logloss 0.5087 vs 0.5083 |
| 2026-10 | 12146 windows · right 75% vs Kalshi 75% · logloss 0.5056 vs 0.5055 |
| 2026-11 | 7446 windows · right 75% vs Kalshi 75% · logloss 0.4985 vs 0.4985 |

Strongest signals: `tleft` -0.024, `m_PALLADIUM` -0.023, `m_NATGAS` +0.023, `s_ASIA` -0.020, `dmid5` +0.018

## Cheap-spike alerts
Contracts at 20¢ or less, 2-13 min left. Buy at the ask + fee, sell at 2x (at least +10¢) if the bid gets there before the close, otherwise hold to settlement. Alert when expected profit ≥ 3¢ per contract.

| Market | Weeks test | Months test | Proven |
|---|---|---|---|
| GOLD | setups 1,659, target reached normally 22% | setups 15,793, target reached normally 20% | — |
| SILVER | setups 1,692, target reached normally 22% | setups 15,691, target reached normally 22% | — |
| WTI | setups 1,650, target reached normally 14% | setups 16,971, target reached normally 20% | — |
| BRENT | setups 1,998, target reached normally 16% | setups 7,567, target reached normally 16% | — |
| COPPER | setups 1,920, target reached normally 20% | setups 17,656, target reached normally 15% | — |
| NATGAS | setups 1,946, target reached normally 15% | setups 18,281, target reached normally 16% | — |
| PALLADIUM | setups 1,719, target reached normally 17% | setups 10,867, target reached normally 15% | — |
| PLATINUM | setups 1,936, target reached normally 21% | setups 12,344, target reached normally 16% | — |

**All weeks:** setups 14,520, target reached normally 18%

**All months:** setups 115,170, target reached normally 18%
