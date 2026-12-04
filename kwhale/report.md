# Kalshi commodity 15-min model report
Trained 2026-12-04 17:49 ET

Model = Kalshi's own price + what it misses (quote changes, spread, volume, order flow, big-money flow, time left, session, market).
**Weeks** = trained on the older 70% of the last 3 weeks, tested on the newest 30%. **Months** = trained on the 3 weeks, tested on older months it never saw. Edge bets buy at the ask + fee when the model beats it by 4+ pts (≤70¢), held to settlement.
Order-flow coverage: 100% of rows · commodity whale events on file: 40741

| Market | Weeks test | Months test | Proven |
|---|---|---|---|
| GOLD | 406 windows · right 74% vs Kalshi 74% · logloss 0.5074 vs 0.5067 | 3880 windows · right 74% vs Kalshi 74% · logloss 0.5064 vs 0.5062 | — |
| SILVER | 406 windows · right 76% vs Kalshi 76% · logloss 0.4932 vs 0.4922 | 3864 windows · right 74% vs Kalshi 74% · logloss 0.5128 vs 0.5128 | — |
| WTI | 430 windows · right 74% vs Kalshi 74% · logloss 0.5008 vs 0.4996 | 4140 windows · right 75% vs Kalshi 75% · logloss 0.507 vs 0.5067 | — |
| BRENT | 430 windows · right 76% vs Kalshi 76% · logloss 0.4821 vs 0.4814 | 1678 windows · right 75% vs Kalshi 75% · logloss 0.4999 vs 0.4999 | — |
| COPPER | 407 windows · right 75% vs Kalshi 75% · logloss 0.4988 vs 0.4968 | 3816 windows · right 76% vs Kalshi 76% · logloss 0.4931 vs 0.4928 | — |
| NATGAS | 430 windows · right 76% vs Kalshi 76% · logloss 0.4884 vs 0.4868 · edge bets 8: won 62%, ROI +15% | 4097 windows · right 75% vs Kalshi 75% · logloss 0.5019 vs 0.5005 | — |
| PALLADIUM | 406 windows · right 74% vs Kalshi 74% · logloss 0.5114 vs 0.5101 | 2595 windows · right 75% vs Kalshi 75% · logloss 0.5012 vs 0.5014 | — |
| PLATINUM | 407 windows · right 74% vs Kalshi 74% · logloss 0.5112 vs 0.5099 | 2950 windows · right 74% vs Kalshi 74% · logloss 0.5098 vs 0.51 | — |

**All weeks:** 3322 windows · right 75% vs Kalshi 75% · logloss 0.4989 vs 0.4976 · edge bets 8: won 62%, ROI +15%

**All months:** 27020 windows · right 75% vs Kalshi 75% · logloss 0.5043 vs 0.504

| Month | Result |
|---|---|
| 2026-08 | 769 windows · right 75% vs Kalshi 75% · logloss 0.4978 vs 0.497 |
| 2026-09 | 6734 windows · right 74% vs Kalshi 74% · logloss 0.5087 vs 0.5083 |
| 2026-10 | 12146 windows · right 75% vs Kalshi 75% · logloss 0.5057 vs 0.5055 |
| 2026-11 | 7371 windows · right 75% vs Kalshi 75% · logloss 0.4984 vs 0.4982 |

Strongest signals: `m_NATGAS` +0.024, `tleft` -0.023, `m_PALLADIUM` -0.022, `s_ASIA` -0.019, `dmid5` +0.017

## Cheap-spike alerts
Contracts at 20¢ or less, 2-13 min left. Buy at the ask + fee, sell at 2x (at least +10¢) if the bid gets there before the close, otherwise hold to settlement. Alert when expected profit ≥ 3¢ per contract.

| Market | Weeks test | Months test | Proven |
|---|---|---|---|
| GOLD | setups 1,680, target reached normally 22% | setups 15,793, target reached normally 20% | — |
| SILVER | setups 1,730, target reached normally 22% | setups 15,691, target reached normally 22% | — |
| WTI | setups 1,577, target reached normally 15% | setups 16,972, target reached normally 20% | — |
| BRENT | setups 1,921, target reached normally 16% | setups 7,489, target reached normally 16% | — |
| COPPER | setups 1,962, target reached normally 20% | setups 17,656, target reached normally 15% | — |
| NATGAS | setups 1,927, target reached normally 15% | setups 18,221, target reached normally 16% | — |
| PALLADIUM | setups 1,764, target reached normally 17% | setups 10,867, target reached normally 15% | — |
| PLATINUM | setups 1,973, target reached normally 21% | setups 12,344, target reached normally 16% | — |

**All weeks:** setups 14,534, target reached normally 18%

**All months:** setups 115,033, target reached normally 18%
