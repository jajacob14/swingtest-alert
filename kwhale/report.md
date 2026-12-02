# Kalshi commodity 15-min model report
Trained 2026-12-02 13:27 ET

Model = Kalshi's own price + what it misses (quote changes, spread, volume, order flow, big-money flow, time left, session, market).
**Weeks** = trained on the older 70% of the last 3 weeks, tested on the newest 30%. **Months** = trained on the 3 weeks, tested on older months it never saw. Edge bets buy at the ask + fee when the model beats it by 4+ pts (≤70¢), held to settlement.
Order-flow coverage: 100% of rows · commodity whale events on file: 37053

| Market | Weeks test | Months test | Proven |
|---|---|---|---|
| GOLD | 392 windows · right 73% vs Kalshi 73% · logloss 0.5074 vs 0.5067 | 3806 windows · right 74% vs Kalshi 74% · logloss 0.5054 vs 0.5049 | — |
| SILVER | 392 windows · right 76% vs Kalshi 76% · logloss 0.4885 vs 0.488 | 3790 windows · right 74% vs Kalshi 74% · logloss 0.5119 vs 0.5114 | — |
| WTI | 455 windows · right 73% vs Kalshi 73% · logloss 0.5154 vs 0.5126 | 4054 windows · right 75% vs Kalshi 75% · logloss 0.5044 vs 0.5041 | — |
| BRENT | 454 windows · right 75% vs Kalshi 75% · logloss 0.5028 vs 0.5033 · edge bets 4: won 50%, ROI +0% | 1476 windows · right 75% vs Kalshi 76% · logloss 0.4981 vs 0.4971 · edge bets 1: won 0%, ROI -100% | — |
| COPPER | 392 windows · right 74% vs Kalshi 74% · logloss 0.5007 vs 0.502 | 3627 windows · right 76% vs Kalshi 76% · logloss 0.4941 vs 0.4927 | — |
| NATGAS | 455 windows · right 75% vs Kalshi 75% · logloss 0.5102 vs 0.5098 · edge bets 33: won 67%, ROI +22% | 3895 windows · right 75% vs Kalshi 75% · logloss 0.5015 vs 0.4994 · edge bets 20: won 20%, ROI -60% | — |
| PALLADIUM | 391 windows · right 75% vs Kalshi 76% · logloss 0.5068 vs 0.5051 | 2406 windows · right 75% vs Kalshi 75% · logloss 0.4988 vs 0.4981 | — |
| PLATINUM | 391 windows · right 76% vs Kalshi 76% · logloss 0.494 vs 0.4931 | 2761 windows · right 75% vs Kalshi 75% · logloss 0.5061 vs 0.5057 | — |

**All weeks:** 3322 windows · right 75% vs Kalshi 75% · logloss 0.5037 vs 0.503 · edge bets 37: won 65%, ROI +20%

**All months:** 25815 windows · right 75% vs Kalshi 75% · logloss 0.503 vs 0.5022 · edge bets 21: won 19%, ROI -62%

| Month | Result |
|---|---|
| 2026-08 | 1115 windows · right 75% vs Kalshi 75% · logloss 0.5016 vs 0.501 |
| 2026-09 | 6734 windows · right 74% vs Kalshi 74% · logloss 0.509 vs 0.5083 · edge bets 9: won 22%, ROI -54% |
| 2026-10 | 12146 windows · right 74% vs Kalshi 75% · logloss 0.5063 vs 0.5055 · edge bets 10: won 10%, ROI -80% |
| 2026-11 | 5820 windows · right 76% vs Kalshi 76% · logloss 0.4891 vs 0.4879 · edge bets 2: won 50%, ROI -9% |

Strongest signals: `m_NATGAS` +0.025, `m_BRENT` +0.024, `tleft` -0.024, `m_PALLADIUM` -0.021, `m_COPPER` -0.019

## Cheap-spike alerts
Contracts at 20¢ or less, 2-13 min left. Buy at the ask + fee, sell at 2x (at least +10¢) if the bid gets there before the close, otherwise hold to settlement. Alert when expected profit ≥ 3¢ per contract.

| Market | Weeks test | Months test | Proven |
|---|---|---|---|
| GOLD | setups 1,618, target reached normally 22% | setups 15,420, target reached normally 20% | — |
| SILVER | setups 1,675, target reached normally 21% | setups 15,385, target reached normally 22% | — |
| WTI | setups 1,680, target reached normally 18% | setups 16,599, target reached normally 20% | — |
| BRENT | setups 2,048, target reached normally 19% | setups 6,532, target reached normally 15% | — |
| COPPER | setups 1,912, target reached normally 21% | setups 16,729, target reached normally 15% | — |
| NATGAS | setups 1,922, target reached normally 18% | setups 17,412, target reached normally 16% | — |
| PALLADIUM | setups 1,862, target reached normally 18% | setups 9,965, target reached normally 14% | — |
| PLATINUM | setups 1,928, target reached normally 20% | setups 11,492, target reached normally 16% | — |

**All weeks:** setups 14,645, target reached normally 20%

**All months:** setups 109,534, target reached normally 18%
