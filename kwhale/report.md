# Kalshi commodity 15-min model report
Trained 2026-11-30 19:11 ET

Model = Kalshi's own price + what it misses (quote changes, spread, volume, order flow, big-money flow, time left, session, market).
**Weeks** = trained on the older 70% of the last 3 weeks, tested on the newest 30%. **Months** = trained on the 3 weeks, tested on older months it never saw. Edge bets buy at the ask + fee when the model beats it by 4+ pts (≤70¢), held to settlement.
Order-flow coverage: 100% of rows · commodity whale events on file: 33874

| Market | Weeks test | Months test | Proven |
|---|---|---|---|
| GOLD | 390 windows · right 76% vs Kalshi 75% · logloss 0.4812 vs 0.4815 | 3687 windows · right 74% vs Kalshi 74% · logloss 0.5066 vs 0.5055 | — |
| SILVER | 389 windows · right 76% vs Kalshi 76% · logloss 0.4873 vs 0.4875 | 3671 windows · right 74% vs Kalshi 74% · logloss 0.5121 vs 0.5122 | — |
| WTI | 458 windows · right 72% vs Kalshi 72% · logloss 0.5393 vs 0.5382 | 3929 windows · right 75% vs Kalshi 75% · logloss 0.5069 vs 0.5069 | — |
| BRENT | 458 windows · right 74% vs Kalshi 74% · logloss 0.5193 vs 0.5194 · edge bets 3: won 67%, ROI +38% | 1307 windows · right 75% vs Kalshi 76% · logloss 0.4988 vs 0.4978 · edge bets 3: won 67%, ROI +32% | — |
| COPPER | 390 windows · right 73% vs Kalshi 73% · logloss 0.5192 vs 0.5196 | 3463 windows · right 76% vs Kalshi 76% · logloss 0.4929 vs 0.4924 | — |
| NATGAS | 458 windows · right 74% vs Kalshi 74% · logloss 0.5189 vs 0.5209 · edge bets 4: won 100%, ROI +101% | 3726 windows · right 75% vs Kalshi 75% · logloss 0.4991 vs 0.4975 · edge bets 20: won 60%, ROI +15% | — |
| PALLADIUM | 389 windows · right 75% vs Kalshi 75% · logloss 0.53 vs 0.5308 | 2242 windows · right 75% vs Kalshi 75% · logloss 0.5006 vs 0.5 | — |
| PLATINUM | 390 windows · right 75% vs Kalshi 74% · logloss 0.514 vs 0.5141 | 2597 windows · right 75% vs Kalshi 75% · logloss 0.5051 vs 0.5051 | — |

**All weeks:** 3322 windows · right 74% vs Kalshi 74% · logloss 0.5145 vs 0.5148 · edge bets 7: won 86%, ROI +74%

**All months:** 24622 windows · right 75% vs Kalshi 75% · logloss 0.5033 vs 0.5027 · edge bets 23: won 61%, ROI +17%

| Month | Result |
|---|---|
| 2026-08 | 1249 windows · right 75% vs Kalshi 75% · logloss 0.5028 vs 0.502 |
| 2026-09 | 6734 windows · right 74% vs Kalshi 74% · logloss 0.5088 vs 0.5083 · edge bets 10: won 40%, ROI -24% |
| 2026-10 | 12146 windows · right 75% vs Kalshi 75% · logloss 0.5059 vs 0.5055 · edge bets 12: won 75%, ROI +44% |
| 2026-11 | 4493 windows · right 76% vs Kalshi 76% · logloss 0.4873 vs 0.4863 · edge bets 1: won 100%, ROI +108% |

Strongest signals: `m_NATGAS` +0.028, `tleft` -0.027, `s_ASIA` -0.025, `m_PALLADIUM` -0.024, `m_COPPER` -0.024

## Cheap-spike alerts
Contracts at 20¢ or less, 2-13 min left. Buy at the ask + fee, sell at 2x (at least +10¢) if the bid gets there before the close, otherwise hold to settlement. Alert when expected profit ≥ 3¢ per contract.

| Market | Weeks test | Months test | Proven |
|---|---|---|---|
| GOLD | setups 1,618, target reached normally 20% | setups 14,861, target reached normally 20% | — |
| SILVER | setups 1,653, target reached normally 22% | setups 14,865, target reached normally 22% | — |
| WTI | setups 1,707, target reached normally 22% | setups 16,052, target reached normally 20% | — |
| BRENT | setups 2,060, target reached normally 19% | setups 5,717, target reached normally 15% | — |
| COPPER | setups 1,866, target reached normally 21% | setups 15,869, target reached normally 15% | — |
| NATGAS | setups 1,907, target reached normally 21% | setups 16,613, target reached normally 16% | — |
| PALLADIUM | setups 1,822, target reached normally 20% | setups 9,174, target reached normally 14% | — |
| PLATINUM | setups 1,867, target reached normally 21% | setups 10,719, target reached normally 16% | — |

**All weeks:** setups 14,500, target reached normally 21%

**All months:** setups 103,870, target reached normally 18%
