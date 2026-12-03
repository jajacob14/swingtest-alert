# Kalshi commodity 15-min model report
Trained 2026-12-02 22:48 ET

Model = Kalshi's own price + what it misses (quote changes, spread, volume, order flow, big-money flow, time left, session, market).
**Weeks** = trained on the older 70% of the last 3 weeks, tested on the newest 30%. **Months** = trained on the 3 weeks, tested on older months it never saw. Edge bets buy at the ask + fee when the model beats it by 4+ pts (≤70¢), held to settlement.
Order-flow coverage: 100% of rows · commodity whale events on file: 37653

| Market | Weeks test | Months test | Proven |
|---|---|---|---|
| GOLD | 390 windows · right 73% vs Kalshi 73% · logloss 0.5123 vs 0.5112 | 3818 windows · right 74% vs Kalshi 74% · logloss 0.5064 vs 0.5058 | — |
| SILVER | 389 windows · right 76% vs Kalshi 76% · logloss 0.4922 vs 0.4912 | 3802 windows · right 74% vs Kalshi 74% · logloss 0.5143 vs 0.5138 | — |
| WTI | 458 windows · right 73% vs Kalshi 73% · logloss 0.5165 vs 0.5134 | 4071 windows · right 75% vs Kalshi 75% · logloss 0.5046 vs 0.5041 | — |
| BRENT | 458 windows · right 75% vs Kalshi 76% · logloss 0.5 vs 0.5003 · edge bets 7: won 71%, ROI +46% | 1514 windows · right 75% vs Kalshi 76% · logloss 0.496 vs 0.495 · edge bets 1: won 0%, ROI -100% | — |
| COPPER | 390 windows · right 74% vs Kalshi 74% · logloss 0.504 vs 0.5048 | 3660 windows · right 76% vs Kalshi 76% · logloss 0.4937 vs 0.4926 | — |
| NATGAS | 458 windows · right 75% vs Kalshi 75% · logloss 0.5067 vs 0.5052 · edge bets 31: won 55%, ROI +2% | 3933 windows · right 75% vs Kalshi 75% · logloss 0.5012 vs 0.4997 · edge bets 2: won 50%, ROI +5% | — |
| PALLADIUM | 389 windows · right 74% vs Kalshi 74% · logloss 0.5174 vs 0.5156 | 2439 windows · right 75% vs Kalshi 75% · logloss 0.5003 vs 0.4997 | — |
| PLATINUM | 390 windows · right 75% vs Kalshi 75% · logloss 0.5009 vs 0.4995 | 2794 windows · right 75% vs Kalshi 75% · logloss 0.5067 vs 0.5059 | — |

**All weeks:** 3322 windows · right 74% vs Kalshi 74% · logloss 0.5064 vs 0.5052 · edge bets 38: won 58%, ROI +10%

**All months:** 26031 windows · right 75% vs Kalshi 75% · logloss 0.5035 vs 0.5027 · edge bets 3: won 33%, ROI -33%

| Month | Result |
|---|---|
| 2026-08 | 1052 windows · right 74% vs Kalshi 74% · logloss 0.5058 vs 0.5052 |
| 2026-09 | 6734 windows · right 74% vs Kalshi 74% · logloss 0.509 vs 0.5083 · edge bets 2: won 50%, ROI +5% |
| 2026-10 | 12146 windows · right 74% vs Kalshi 75% · logloss 0.5063 vs 0.5055 · edge bets 1: won 0%, ROI -100% |
| 2026-11 | 6099 windows · right 76% vs Kalshi 76% · logloss 0.4911 vs 0.4902 |

Strongest signals: `m_BRENT` +0.023, `tleft` -0.023, `m_NATGAS` +0.022, `m_COPPER` -0.019, `m_PALLADIUM` -0.019

## Cheap-spike alerts
Contracts at 20¢ or less, 2-13 min left. Buy at the ask + fee, sell at 2x (at least +10¢) if the bid gets there before the close, otherwise hold to settlement. Alert when expected profit ≥ 3¢ per contract.

| Market | Weeks test | Months test | Proven |
|---|---|---|---|
| GOLD | setups 1,631, target reached normally 23% | setups 15,449, target reached normally 20% | — |
| SILVER | setups 1,693, target reached normally 22% | setups 15,401, target reached normally 22% | — |
| WTI | setups 1,669, target reached normally 17% | setups 16,684, target reached normally 20% | — |
| BRENT | setups 2,039, target reached normally 18% | setups 6,732, target reached normally 15% | — |
| COPPER | setups 1,909, target reached normally 20% | setups 16,875, target reached normally 15% | — |
| NATGAS | setups 1,915, target reached normally 18% | setups 17,555, target reached normally 16% | — |
| PALLADIUM | setups 1,842, target reached normally 17% | setups 10,109, target reached normally 15% | — |
| PLATINUM | setups 1,909, target reached normally 21% | setups 11,634, target reached normally 16% | — |

**All weeks:** setups 14,607, target reached normally 20%

**All months:** setups 110,439, target reached normally 18%
