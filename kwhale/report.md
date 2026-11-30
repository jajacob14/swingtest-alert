# Kalshi commodity 15-min model report
Trained 2026-11-30 00:54 ET

Model = Kalshi's own price + what it misses (quote changes, spread, volume, order flow, big-money flow, time left, session, market).
**Weeks** = trained on the older 70% of the last 3 weeks, tested on the newest 30%. **Months** = trained on the 3 weeks, tested on older months it never saw. Edge bets buy at the ask + fee when the model beats it by 4+ pts (≤70¢), held to settlement.
Order-flow coverage: 100% of rows · commodity whale events on file: 32320

| Market | Weeks test | Months test | Proven |
|---|---|---|---|
| GOLD | 390 windows · right 76% vs Kalshi 76% · logloss 0.4823 vs 0.4803 | 3619 windows · right 74% vs Kalshi 74% · logloss 0.5079 vs 0.5072 | — |
| SILVER | 390 windows · right 76% vs Kalshi 76% · logloss 0.481 vs 0.4815 | 3603 windows · right 74% vs Kalshi 74% · logloss 0.5125 vs 0.513 | — |
| WTI | 458 windows · right 72% vs Kalshi 72% · logloss 0.5384 vs 0.5364 | 3856 windows · right 75% vs Kalshi 75% · logloss 0.5071 vs 0.5073 | — |
| BRENT | 458 windows · right 74% vs Kalshi 74% · logloss 0.5254 vs 0.525 · edge bets 6: won 50%, ROI -0% | 1234 windows · right 75% vs Kalshi 76% · logloss 0.4993 vs 0.4992 · edge bets 1: won 100%, ROI +96% | — |
| COPPER | 389 windows · right 74% vs Kalshi 74% · logloss 0.5082 vs 0.5089 | 3395 windows · right 76% vs Kalshi 76% · logloss 0.4936 vs 0.4934 | — |
| NATGAS | 458 windows · right 76% vs Kalshi 75% · logloss 0.5017 vs 0.5044 · edge bets 3: won 67%, ROI +24% | 3653 windows · right 75% vs Kalshi 75% · logloss 0.4982 vs 0.497 · edge bets 42: won 45%, ROI -13% | — |
| PALLADIUM | 390 windows · right 74% vs Kalshi 74% · logloss 0.5336 vs 0.5337 | 2174 windows · right 75% vs Kalshi 75% · logloss 0.5013 vs 0.5015 | — |
| PLATINUM | 390 windows · right 74% vs Kalshi 74% · logloss 0.5139 vs 0.5131 | 2529 windows · right 75% vs Kalshi 75% · logloss 0.5063 vs 0.5068 | — |

**All weeks:** 3323 windows · right 74% vs Kalshi 74% · logloss 0.5113 vs 0.5112 · edge bets 9: won 56%, ROI +8%

**All months:** 24063 windows · right 75% vs Kalshi 75% · logloss 0.5037 vs 0.5036 · edge bets 43: won 46%, ROI -10%

| Month | Result |
|---|---|
| 2026-08 | 1249 windows · right 75% vs Kalshi 75% · logloss 0.5022 vs 0.502 |
| 2026-09 | 6734 windows · right 74% vs Kalshi 74% · logloss 0.5085 vs 0.5083 · edge bets 11: won 36%, ROI -31% |
| 2026-10 | 12146 windows · right 75% vs Kalshi 75% · logloss 0.5056 vs 0.5055 · edge bets 32: won 50%, ROI -3% |
| 2026-11 | 3934 windows · right 76% vs Kalshi 76% · logloss 0.4898 vs 0.4896 |

Strongest signals: `s_ASIA` -0.030, `m_NATGAS` +0.028, `tleft` -0.024, `m_BRENT` +0.024, `dmid5` +0.023

## Cheap-spike alerts
Contracts at 20¢ or less, 2-13 min left. Buy at the ask + fee, sell at 2x (at least +10¢) if the bid gets there before the close, otherwise hold to settlement. Alert when expected profit ≥ 3¢ per contract.

| Market | Weeks test | Months test | Proven |
|---|---|---|---|
| GOLD | setups 1,677, target reached normally 20% | setups 14,580, target reached normally 20% | — |
| SILVER | setups 1,672, target reached normally 22% | setups 14,603, target reached normally 22% | — |
| WTI | setups 1,702, target reached normally 22% | setups 15,765, target reached normally 21% | — |
| BRENT | setups 2,038, target reached normally 20% | setups 5,354, target reached normally 15% | — |
| COPPER | setups 1,848, target reached normally 20% | setups 15,480, target reached normally 15% | — |
| NATGAS | setups 1,890, target reached normally 19% | setups 16,306, target reached normally 16% | — |
| PALLADIUM | setups 1,778, target reached normally 20% | setups 8,867, target reached normally 14% | — |
| PLATINUM | setups 1,831, target reached normally 20% | setups 10,434, target reached normally 16% | — |

**All weeks:** setups 14,436, target reached normally 20%

**All months:** setups 101,389, target reached normally 18%
