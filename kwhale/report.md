# Kalshi commodity 15-min model report
Trained 2026-12-02 01:49 ET

Model = Kalshi's own price + what it misses (quote changes, spread, volume, order flow, big-money flow, time left, session, market).
**Weeks** = trained on the older 70% of the last 3 weeks, tested on the newest 30%. **Months** = trained on the 3 weeks, tested on older months it never saw. Edge bets buy at the ask + fee when the model beats it by 4+ pts (≤70¢), held to settlement.
Order-flow coverage: 100% of rows · commodity whale events on file: 36151

| Market | Weeks test | Months test | Proven |
|---|---|---|---|
| GOLD | 390 windows · right 75% vs Kalshi 75% · logloss 0.4918 vs 0.491 | 3786 windows · right 74% vs Kalshi 74% · logloss 0.5063 vs 0.5056 | — |
| SILVER | 390 windows · right 75% vs Kalshi 75% · logloss 0.4911 vs 0.4905 | 3769 windows · right 74% vs Kalshi 74% · logloss 0.5117 vs 0.5113 | — |
| WTI | 457 windows · right 72% vs Kalshi 72% · logloss 0.5262 vs 0.5244 | 4034 windows · right 75% vs Kalshi 75% · logloss 0.5058 vs 0.5054 | — |
| BRENT | 458 windows · right 75% vs Kalshi 75% · logloss 0.5098 vs 0.5121 · edge bets 2: won 50%, ROI +5% | 1430 windows · right 75% vs Kalshi 76% · logloss 0.4982 vs 0.4971 · edge bets 12: won 33%, ROI -35% | — |
| COPPER | 390 windows · right 74% vs Kalshi 74% · logloss 0.4992 vs 0.5001 | 3581 windows · right 76% vs Kalshi 76% · logloss 0.4934 vs 0.492 | — |
| NATGAS | 458 windows · right 74% vs Kalshi 74% · logloss 0.5193 vs 0.5198 · edge bets 23: won 61%, ROI +15% | 3849 windows · right 75% vs Kalshi 75% · logloss 0.5021 vs 0.4995 · edge bets 175: won 44%, ROI -16% | — |
| PALLADIUM | 390 windows · right 76% vs Kalshi 77% · logloss 0.4934 vs 0.4929 | 2360 windows · right 75% vs Kalshi 75% · logloss 0.5001 vs 0.4995 | — |
| PLATINUM | 390 windows · right 76% vs Kalshi 76% · logloss 0.4948 vs 0.4936 | 2715 windows · right 75% vs Kalshi 75% · logloss 0.5073 vs 0.5066 | — |

**All weeks:** 3323 windows · right 75% vs Kalshi 75% · logloss 0.5043 vs 0.5042 · edge bets 25: won 60%, ROI +14%

**All months:** 25524 windows · right 75% vs Kalshi 75% · logloss 0.5036 vs 0.5026 · edge bets 187: won 43%, ROI -18%

| Month | Result |
|---|---|
| 2026-08 | 1192 windows · right 75% vs Kalshi 75% · logloss 0.5038 vs 0.503 · edge bets 2: won 0%, ROI -100% |
| 2026-09 | 6734 windows · right 74% vs Kalshi 74% · logloss 0.5092 vs 0.5083 · edge bets 53: won 38%, ROI -29% |
| 2026-10 | 12146 windows · right 74% vs Kalshi 75% · logloss 0.5064 vs 0.5055 · edge bets 101: won 45%, ROI -14% |
| 2026-11 | 5452 windows · right 76% vs Kalshi 76% · logloss 0.49 vs 0.4886 · edge bets 31: won 52%, ROI -2% |

Strongest signals: `m_NATGAS` +0.028, `tleft` -0.027, `m_BRENT` +0.026, `m_PALLADIUM` -0.025, `dmid5` +0.021

## Cheap-spike alerts
Contracts at 20¢ or less, 2-13 min left. Buy at the ask + fee, sell at 2x (at least +10¢) if the bid gets there before the close, otherwise hold to settlement. Alert when expected profit ≥ 3¢ per contract.

| Market | Weeks test | Months test | Proven |
|---|---|---|---|
| GOLD | setups 1,638, target reached normally 21% | setups 15,322, target reached normally 20% | — |
| SILVER | setups 1,695, target reached normally 22% | setups 15,250, target reached normally 22% | — |
| WTI | setups 1,703, target reached normally 20% | setups 16,466, target reached normally 20% | — |
| BRENT | setups 2,044, target reached normally 21% | setups 6,276, target reached normally 15% | — |
| COPPER | setups 1,853, target reached normally 20% | setups 16,488, target reached normally 15% | — |
| NATGAS | setups 1,902, target reached normally 19% | setups 17,202, target reached normally 16% | — |
| PALLADIUM | setups 1,897, target reached normally 18% | setups 9,716, target reached normally 14% | — |
| PLATINUM | setups 1,903, target reached normally 21% | setups 11,247, target reached normally 16% | — |

**All weeks:** setups 14,635, target reached normally 20%

**All months:** setups 107,967, target reached normally 18%
