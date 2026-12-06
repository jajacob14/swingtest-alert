# Kalshi crypto 15-min model report
Trained 2026-12-06 00:38 ET

Model = Kalshi's own price + what it misses (quote changes, spread, volume, order flow, big-money flow, time left, session, market).
**Weeks** = trained on the older 70% of the last 3 weeks, tested on the newest 30%. **Months** = trained on the 3 weeks, tested on older months it never saw. Edge bets buy at the ask + fee when the model beats it by 4+ pts (≤70¢), held to settlement.
Order-flow coverage: 0% of rows · commodity whale events on file: 292636

| Market | Weeks test | Months test | Proven |
|---|---|---|---|
| DOGE | 597 windows · right 72% vs Kalshi 72% · logloss 0.5298 vs 0.5293 · edge bets 5: won 100%, ROI +84% | 2276 windows · right 76% vs Kalshi 76% · logloss 0.4864 vs 0.4871 | — |
| XRP | 598 windows · right 72% vs Kalshi 72% · logloss 0.5217 vs 0.5201 · edge bets 6: won 67%, ROI +21% | 2277 windows · right 76% vs Kalshi 76% · logloss 0.4903 vs 0.4906 | — |
| ETH | 598 windows · right 75% vs Kalshi 75% · logloss 0.4925 vs 0.49 · edge bets 14: won 50%, ROI -10% | 2280 windows · right 76% vs Kalshi 76% · logloss 0.496 vs 0.4957 | — |
| BTC | 598 windows · right 73% vs Kalshi 73% · logloss 0.5159 vs 0.5162 · edge bets 7: won 57%, ROI -2% | 2280 windows · right 74% vs Kalshi 74% · logloss 0.5126 vs 0.5134 · edge bets 3: won 67%, ROI +13% | — |
| SOL | 597 windows · right 74% vs Kalshi 74% · logloss 0.5144 vs 0.5146 · edge bets 6: won 67%, ROI +29% | 2281 windows · right 76% vs Kalshi 76% · logloss 0.4941 vs 0.4946 | — |
| NEAR | 598 windows · right 74% vs Kalshi 74% · logloss 0.5099 vs 0.5101 · edge bets 3: won 100%, ROI +61% | 2278 windows · right 75% vs Kalshi 75% · logloss 0.5012 vs 0.5025 | — |
| HYPE | 597 windows · right 73% vs Kalshi 73% · logloss 0.5264 vs 0.5269 · edge bets 5: won 40%, ROI -24% | 2277 windows · right 75% vs Kalshi 75% · logloss 0.5047 vs 0.5054 | — |
| BNB | 598 windows · right 76% vs Kalshi 76% · logloss 0.4872 vs 0.486 · edge bets 6: won 17%, ROI -69% | 2275 windows · right 75% vs Kalshi 75% · logloss 0.4967 vs 0.4978 · edge bets 2: won 50%, ROI -6% | — |
| ZEC | 598 windows · right 76% vs Kalshi 76% · logloss 0.4837 vs 0.4827 · edge bets 2: won 50%, ROI -24% | 2124 windows · right 75% vs Kalshi 75% · logloss 0.5077 vs 0.5081 | — |

**All weeks:** 5379 windows · right 74% vs Kalshi 74% · logloss 0.5091 vs 0.5085 · edge bets 54: won 57%, ROI +3%

**All months:** 20348 windows · right 75% vs Kalshi 75% · logloss 0.4988 vs 0.4994 · edge bets 5: won 60%, ROI +6%

| Month | Result |
|---|---|
| 2026-09 | 822 windows · right 76% vs Kalshi 76% · logloss 0.4794 vs 0.4813 |
| 2026-10 | 8744 windows · right 76% vs Kalshi 75% · logloss 0.4949 vs 0.4954 · edge bets 4: won 50%, ROI -14% |
| 2026-11 | 10782 windows · right 75% vs Kalshi 75% · logloss 0.5035 vs 0.5041 · edge bets 1: won 100%, ROI +100% |

Strongest signals: `sgap` +0.051, `tleft` -0.042, `s_US` -0.027, `dmid5` +0.023, `vcum` -0.021

## Cheap-spike alerts
Contracts at 20¢ or less, 2-13 min left. Buy at the ask + fee, sell at 2x (at least +10¢) if the bid gets there before the close, otherwise hold to settlement. Alert when expected profit ≥ 3¢ per contract.

| Market | Weeks test | Months test | Proven |
|---|---|---|---|
| DOGE | setups 2,307, target reached normally 23% | setups 10,149, target reached normally 22% | — |
| XRP | setups 2,263, target reached normally 20% | setups 10,018, target reached normally 22% | — |
| ETH | setups 2,270, target reached normally 22% | setups 9,422, target reached normally 23% | — |
| BTC | setups 2,324, target reached normally 21% | setups 9,231, target reached normally 22% | — |
| SOL | setups 2,242, target reached normally 22% | setups 9,758, target reached normally 22% | — |
| NEAR | setups 2,377, target reached normally 23% | setups 9,665, target reached normally 22% | — |
| HYPE | setups 2,303, target reached normally 20% | setups 9,705, target reached normally 24% | — |
| BNB | setups 2,334, target reached normally 22% | setups 9,457, target reached normally 21% | — |
| ZEC | setups 2,475, target reached normally 21% | setups 9,217, target reached normally 22% | — |

**All weeks:** setups 20,895, target reached normally 22%

**All months:** setups 86,622, target reached normally 22%

## Wave alerts (buy near the low, cash out before the close)
Either side at 12-60¢ with 4-13 min left. Buy at the ask + fee, sell when the bid is 12¢ higher, otherwise hold to settlement. Alert when expected profit ≥ 3¢.

| Market | Weeks test | Months test | Proven |
|---|---|---|---|
| DOGE | setups 5,918, target reached normally 57% | setups 21,310, target reached normally 55% | — |
| XRP | setups 5,860, target reached normally 57% | setups 21,424, target reached normally 55% | — |
| ETH | setups 5,804, target reached normally 56% | setups 22,090, target reached normally 56% | — |
| BTC | setups 5,908, target reached normally 57% | setups 22,737, target reached normally 56% | — |
| SOL | setups 5,892, target reached normally 56% | setups 21,692, target reached normally 56% | — |
| NEAR | setups 5,752, target reached normally 58% | setups 21,723, target reached normally 56% | — |
| HYPE | setups 5,895, target reached normally 57% | setups 21,469, target reached normally 56% | — |
| BNB | setups 5,790, target reached normally 55% | setups 21,520, target reached normally 55% | — |
| ZEC | setups 5,678, target reached normally 55% | setups 19,983, target reached normally 56% | — |
