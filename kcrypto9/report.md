# Kalshi crypto 15-min model report
Trained 2026-12-05 13:06 ET

Model = Kalshi's own price + what it misses (quote changes, spread, volume, order flow, big-money flow, time left, session, market).
**Weeks** = trained on the older 70% of the last 3 weeks, tested on the newest 30%. **Months** = trained on the 3 weeks, tested on older months it never saw. Edge bets buy at the ask + fee when the model beats it by 4+ pts (≤70¢), held to settlement.
Order-flow coverage: 0% of rows · commodity whale events on file: 277838

| Market | Weeks test | Months test | Proven |
|---|---|---|---|
| DOGE | 598 windows · right 72% vs Kalshi 72% · logloss 0.5309 vs 0.5292 · edge bets 12: won 67%, ROI +18% | 2230 windows · right 76% vs Kalshi 76% · logloss 0.4853 vs 0.486 | — |
| XRP | 598 windows · right 73% vs Kalshi 73% · logloss 0.5109 vs 0.5092 · edge bets 10: won 60%, ROI +10% | 2231 windows · right 76% vs Kalshi 76% · logloss 0.4914 vs 0.4915 | — |
| ETH | 598 windows · right 75% vs Kalshi 75% · logloss 0.4961 vs 0.4924 · edge bets 38: won 45%, ROI -18% | 2234 windows · right 76% vs Kalshi 76% · logloss 0.4949 vs 0.4943 | — |
| BTC | 598 windows · right 74% vs Kalshi 73% · logloss 0.512 vs 0.512 · edge bets 13: won 46%, ROI -19% | 2234 windows · right 74% vs Kalshi 74% · logloss 0.5139 vs 0.5147 · edge bets 4: won 75%, ROI +24% | — |
| SOL | 597 windows · right 74% vs Kalshi 74% · logloss 0.5122 vs 0.5122 · edge bets 15: won 67%, ROI +21% | 2235 windows · right 76% vs Kalshi 76% · logloss 0.4932 vs 0.4935 | — |
| NEAR | 598 windows · right 74% vs Kalshi 74% · logloss 0.5054 vs 0.5056 · edge bets 4: won 75%, ROI +23% | 2232 windows · right 75% vs Kalshi 75% · logloss 0.5012 vs 0.5022 | — |
| HYPE | 598 windows · right 73% vs Kalshi 73% · logloss 0.5216 vs 0.5231 · edge bets 14: won 43%, ROI -22% | 2231 windows · right 75% vs Kalshi 75% · logloss 0.5049 vs 0.5055 | — |
| BNB | 597 windows · right 76% vs Kalshi 76% · logloss 0.4842 vs 0.4814 · edge bets 21: won 43%, ROI -23% | 2229 windows · right 75% vs Kalshi 75% · logloss 0.4975 vs 0.4984 · edge bets 2: won 50%, ROI -6% | — |
| ZEC | 597 windows · right 76% vs Kalshi 76% · logloss 0.4794 vs 0.4784 · edge bets 2: won 50%, ROI -24% | 2078 windows · right 75% vs Kalshi 75% · logloss 0.5059 vs 0.5059 | — |

**All weeks:** 5379 windows · right 74% vs Kalshi 74% · logloss 0.5059 vs 0.5049 · edge bets 129: won 51%, ROI -8%

**All months:** 19934 windows · right 75% vs Kalshi 75% · logloss 0.4987 vs 0.4991 · edge bets 6: won 67%, ROI +15%

| Month | Result |
|---|---|
| 2026-09 | 822 windows · right 76% vs Kalshi 76% · logloss 0.4794 vs 0.4813 |
| 2026-10 | 8744 windows · right 76% vs Kalshi 75% · logloss 0.4949 vs 0.4954 · edge bets 5: won 60%, ROI +1% |
| 2026-11 | 10368 windows · right 75% vs Kalshi 75% · logloss 0.5034 vs 0.5037 · edge bets 1: won 100%, ROI +100% |

Strongest signals: `sgap` +0.051, `tleft` -0.044, `s_US` -0.027, `vcum` -0.026, `dmid5` +0.025

## Cheap-spike alerts
Contracts at 20¢ or less, 2-13 min left. Buy at the ask + fee, sell at 2x (at least +10¢) if the bid gets there before the close, otherwise hold to settlement. Alert when expected profit ≥ 3¢ per contract.

| Market | Weeks test | Months test | Proven |
|---|---|---|---|
| DOGE | setups 2,311, target reached normally 22% | setups 9,950, target reached normally 22% | — |
| XRP | setups 2,284, target reached normally 21% | setups 9,828, target reached normally 22% | — |
| ETH | setups 2,252, target reached normally 22% | setups 9,218, target reached normally 23% | — |
| BTC | setups 2,320, target reached normally 20% | setups 9,021, target reached normally 22% | — |
| SOL | setups 2,261, target reached normally 22% | setups 9,565, target reached normally 22% | — |
| NEAR | setups 2,392, target reached normally 23% | setups 9,468, target reached normally 21% | — |
| HYPE | setups 2,281, target reached normally 20% | setups 9,511, target reached normally 23% | — |
| BNB | setups 2,325, target reached normally 21% | setups 9,245, target reached normally 21% | — |
| ZEC | setups 2,479, target reached normally 21% | setups 9,007, target reached normally 22% | — |

**All weeks:** setups 20,905, target reached normally 21%

**All months:** setups 84,813, target reached normally 22%

## Wave alerts (buy near the low, cash out before the close)
Either side at 12-60¢ with 4-13 min left. Buy at the ask + fee, sell when the bid is 12¢ higher, otherwise hold to settlement. Alert when expected profit ≥ 3¢.

| Market | Weeks test | Months test | Proven |
|---|---|---|---|
| DOGE | setups 5,917, target reached normally 57% | setups 20,883, target reached normally 55% | — |
| XRP | setups 5,812, target reached normally 56% | setups 20,955, target reached normally 55% | — |
| ETH | setups 5,862, target reached normally 56% | setups 21,665, target reached normally 56% | — |
| BTC | setups 5,953, target reached normally 57% | setups 22,303, target reached normally 56% | — |
| SOL | setups 5,878, target reached normally 56% | setups 21,244, target reached normally 56% | — |
| NEAR | setups 5,748, target reached normally 58% | setups 21,271, target reached normally 56% | — |
| HYPE | setups 5,891, target reached normally 57% | setups 21,022, target reached normally 56% | — |
| BNB | setups 5,802, target reached normally 55% | setups 21,070, target reached normally 55% | — |
| ZEC | setups 5,677, target reached normally 56% | setups 19,554, target reached normally 56% | — |
