# Kalshi crypto 15-min model report
Trained 2026-12-14 14:50 ET

Model = Kalshi's own price + what it misses (quote changes, spread, volume, order flow, big-money flow, time left, session, market).
**Weeks** = trained on the older 70% of the last 3 weeks, tested on the newest 30%. **Months** = trained on the 3 weeks, tested on older months it never saw. Edge bets buy at the ask + fee when the model beats it by 4+ pts (≤70¢), held to settlement.
Order-flow coverage: 0% of rows · commodity whale events on file: 854930

| Market | Weeks test | Months test | Proven |
|---|---|---|---|
| DOGE | 598 windows · right 72% vs Kalshi 72% · logloss 0.5378 vs 0.5382 · edge bets 4: won 50%, ROI -15% | 4869 windows · right 76% vs Kalshi 76% · logloss 0.4899 vs 0.4879 · edge bets 1: won 0%, ROI -100% | — |
| XRP | 597 windows · right 71% vs Kalshi 70% · logloss 0.5437 vs 0.5449 · edge bets 5: won 60%, ROI +14% | 4870 windows · right 76% vs Kalshi 76% · logloss 0.4936 vs 0.4931 · edge bets 5: won 20%, ROI -61% | — |
| ETH | 598 windows · right 75% vs Kalshi 75% · logloss 0.511 vs 0.5115 · edge bets 5: won 60%, ROI +8% | 4869 windows · right 76% vs Kalshi 76% · logloss 0.4917 vs 0.4911 | — |
| BTC | 597 windows · right 75% vs Kalshi 74% · logloss 0.5089 vs 0.5099 · edge bets 10: won 90%, ROI +43% | 4873 windows · right 74% vs Kalshi 74% · logloss 0.5106 vs 0.507 · edge bets 43: won 44%, ROI -23% | — |
| SOL | 598 windows · right 72% vs Kalshi 72% · logloss 0.5402 vs 0.5381 · edge bets 3: won 67%, ROI +27% | 4871 windows · right 75% vs Kalshi 75% · logloss 0.4961 vs 0.4948 | — |

**All weeks:** 2988 windows · right 73% vs Kalshi 73% · logloss 0.5283 vs 0.5285 · edge bets 27: won 70%, ROI +22%

**All months:** 24352 windows · right 75% vs Kalshi 75% · logloss 0.4964 vs 0.4949 · edge bets 49: won 41%, ROI -28%

| Month | Result |
|---|---|
| 2026-09 | 3983 windows · right 77% vs Kalshi 77% · logloss 0.4691 vs 0.4673 · edge bets 7: won 29%, ROI -47% |
| 2026-10 | 9530 windows · right 75% vs Kalshi 75% · logloss 0.498 vs 0.4969 · edge bets 24: won 46%, ROI -20% |
| 2026-11 | 10839 windows · right 75% vs Kalshi 75% · logloss 0.5054 vs 0.5035 · edge bets 18: won 39%, ROI -32% |

Strongest signals: `s_ASIA` +0.029, `s_US` -0.025, `svz` -0.022, `dmid5` +0.018, `ext` +0.017

## Cheap-spike alerts
Contracts at 20¢ or less, 2-13 min left. Buy at the ask + fee, sell at 2x (at least +10¢) if the bid gets there before the close, otherwise hold to settlement. Alert when expected profit ≥ 3¢ per contract.

| Market | Weeks test | Months test | Proven |
|---|---|---|---|
| DOGE | setups 2,122, target reached normally 22% | setups 21,037, target reached normally 21% | — |
| XRP | setups 2,135, target reached normally 23% | setups 21,024, target reached normally 22% | — |
| ETH | setups 2,185, target reached normally 22% | setups 20,283, target reached normally 22% | — |
| BTC | setups 2,067, target reached normally 22% | setups 19,607, target reached normally 21% | — |
| SOL | setups 2,178, target reached normally 24% | setups 20,634, target reached normally 22% | — |

**All weeks:** setups 10,687, target reached normally 23%

**All months:** setups 102,585, target reached normally 22%

## Wave alerts (buy near the low, cash out before the close)
Either side at 12-60¢ with 4-13 min left. Buy at the ask + fee, sell when the bid is 12¢ higher, otherwise hold to settlement. Alert when expected profit ≥ 3¢.

| Market | Weeks test | Months test | Proven |
|---|---|---|---|
| DOGE | setups 6,332, target reached normally 58% | setups 46,168, target reached normally 56% | — |
| XRP | setups 6,375, target reached normally 59% | setups 46,134, target reached normally 56% | — |
| ETH | setups 6,054, target reached normally 56% | setups 47,022, target reached normally 56% | — |
| BTC | setups 6,456, target reached normally 57% | setups 49,373, target reached normally 56% | — |
| SOL | setups 6,250, target reached normally 59% | setups 46,534, target reached normally 56% | — |
