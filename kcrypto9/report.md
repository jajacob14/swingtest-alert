# Kalshi crypto 15-min model report
Trained 2026-12-12 21:45 ET

Model = Kalshi's own price + what it misses (quote changes, spread, volume, order flow, big-money flow, time left, session, market).
**Weeks** = trained on the older 70% of the last 3 weeks, tested on the newest 30%. **Months** = trained on the 3 weeks, tested on older months it never saw. Edge bets buy at the ask + fee when the model beats it by 4+ pts (≤70¢), held to settlement.
Order-flow coverage: 0% of rows · commodity whale events on file: 474920

| Market | Weeks test | Months test | Proven |
|---|---|---|---|
| DOGE | 597 windows · right 71% vs Kalshi 71% · logloss 0.5461 vs 0.5461 · edge bets 4: won 50%, ROI -18% | 2929 windows · right 76% vs Kalshi 76% · logloss 0.4921 vs 0.491 | — |
| XRP | 598 windows · right 69% vs Kalshi 69% · logloss 0.5616 vs 0.5619 · edge bets 1: won 100%, ROI +72% | 2930 windows · right 76% vs Kalshi 76% · logloss 0.4947 vs 0.4948 | — |
| ETH | 598 windows · right 74% vs Kalshi 74% · logloss 0.5244 vs 0.5248 · edge bets 1: won 0%, ROI -100% | 2933 windows · right 75% vs Kalshi 75% · logloss 0.5006 vs 0.5003 | — |
| BTC | 597 windows · right 74% vs Kalshi 73% · logloss 0.5188 vs 0.5205 | 2933 windows · right 74% vs Kalshi 74% · logloss 0.5152 vs 0.5127 · edge bets 15: won 47%, ROI -14% | — |
| SOL | 597 windows · right 71% vs Kalshi 71% · logloss 0.5581 vs 0.557 · edge bets 1: won 0%, ROI -100% | 2934 windows · right 75% vs Kalshi 75% · logloss 0.4984 vs 0.4983 | — |
| NEAR | 598 windows · right 73% vs Kalshi 73% · logloss 0.5175 vs 0.5184 · edge bets 1: won 0%, ROI -100% | 2931 windows · right 75% vs Kalshi 75% · logloss 0.4998 vs 0.5002 | — |
| HYPE | 596 windows · right 76% vs Kalshi 76% · logloss 0.4943 vs 0.4918 · edge bets 1: won 0%, ROI -100% | 2930 windows · right 75% vs Kalshi 75% · logloss 0.5095 vs 0.5091 | — |
| BNB | 598 windows · right 74% vs Kalshi 74% · logloss 0.5163 vs 0.5138 · edge bets 4: won 25%, ROI -51% | 2928 windows · right 75% vs Kalshi 75% · logloss 0.4997 vs 0.4994 · edge bets 1: won 0%, ROI -100% | — |
| ZEC | 597 windows · right 74% vs Kalshi 74% · logloss 0.5171 vs 0.5163 · edge bets 1: won 0%, ROI -100% | 2777 windows · right 74% vs Kalshi 74% · logloss 0.5081 vs 0.5082 | — |

**All weeks:** 5376 windows · right 73% vs Kalshi 73% · logloss 0.5283 vs 0.5279 · edge bets 14: won 29%, ROI -48%

**All months:** 26225 windows · right 75% vs Kalshi 75% · logloss 0.502 vs 0.5016 · edge bets 16: won 44%, ROI -19%

| Month | Result |
|---|---|
| 2026-09 | 822 windows · right 76% vs Kalshi 76% · logloss 0.4801 vs 0.4813 |
| 2026-10 | 8744 windows · right 76% vs Kalshi 75% · logloss 0.4957 vs 0.4954 · edge bets 7: won 43%, ROI -22% |
| 2026-11 | 16659 windows · right 75% vs Kalshi 75% · logloss 0.5064 vs 0.5058 · edge bets 9: won 44%, ROI -17% |

Strongest signals: `tleft` -0.029, `s_US` -0.025, `svz` -0.024, `s_ASIA` +0.022, `dmid5` +0.015

## Cheap-spike alerts
Contracts at 20¢ or less, 2-13 min left. Buy at the ask + fee, sell at 2x (at least +10¢) if the bid gets there before the close, otherwise hold to settlement. Alert when expected profit ≥ 3¢ per contract.

| Market | Weeks test | Months test | Proven |
|---|---|---|---|
| DOGE | setups 2,072, target reached normally 21% | setups 12,899, target reached normally 22% | — |
| XRP | setups 2,016, target reached normally 23% | setups 12,805, target reached normally 22% | — |
| ETH | setups 2,092, target reached normally 24% | setups 12,093, target reached normally 24% | — |
| BTC | setups 2,037, target reached normally 23% | setups 11,938, target reached normally 22% | — |
| SOL | setups 2,152, target reached normally 26% | setups 12,477, target reached normally 22% | — |
| NEAR | setups 2,223, target reached normally 22% | setups 12,555, target reached normally 22% | — |
| HYPE | setups 2,254, target reached normally 21% | setups 12,392, target reached normally 24% | — |
| BNB | setups 2,183, target reached normally 23% | setups 12,191, target reached normally 21% | — |
| ZEC | setups 2,283, target reached normally 21% | setups 11,845, target reached normally 22% | — |

**All weeks:** setups 19,312, target reached normally 23%

**All months:** setups 111,195, target reached normally 22%

## Wave alerts (buy near the low, cash out before the close)
Either side at 12-60¢ with 4-13 min left. Buy at the ask + fee, sell when the bid is 12¢ higher, otherwise hold to settlement. Alert when expected profit ≥ 3¢.

| Market | Weeks test | Months test | Proven |
|---|---|---|---|
| DOGE | setups 6,380, target reached normally 59% | setups 27,447, target reached normally 55% | — |
| XRP | setups 6,425, target reached normally 60% | setups 27,331, target reached normally 55% | — |
| ETH | setups 6,238, target reached normally 58% | setups 28,331, target reached normally 56% | — |
| BTC | setups 6,519, target reached normally 58% | setups 29,148, target reached normally 57% | — |
| SOL | setups 6,261, target reached normally 60% | setups 27,920, target reached normally 56% | — |
| NEAR | setups 6,203, target reached normally 58% | setups 27,767, target reached normally 56% | — |
| HYPE | setups 6,105, target reached normally 55% | setups 27,663, target reached normally 56% | — |
| BNB | setups 6,093, target reached normally 58% | setups 27,722, target reached normally 55% | — |
| ZEC | setups 5,893, target reached normally 57% | setups 26,350, target reached normally 56% | — |
