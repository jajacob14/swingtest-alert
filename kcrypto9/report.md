# Kalshi crypto 15-min model report
Trained 2026-12-06 12:09 ET

Model = Kalshi's own price + what it misses (quote changes, spread, volume, order flow, big-money flow, time left, session, market).
**Weeks** = trained on the older 70% of the last 3 weeks, tested on the newest 30%. **Months** = trained on the 3 weeks, tested on older months it never saw. Edge bets buy at the ask + fee when the model beats it by 4+ pts (≤70¢), held to settlement.
Order-flow coverage: 0% of rows · commodity whale events on file: 305366

| Market | Weeks test | Months test | Proven |
|---|---|---|---|
| DOGE | 598 windows · right 72% vs Kalshi 73% · logloss 0.5273 vs 0.5264 · edge bets 8: won 75%, ROI +38% | 2322 windows · right 76% vs Kalshi 76% · logloss 0.4867 vs 0.4872 | — |
| XRP | 598 windows · right 72% vs Kalshi 72% · logloss 0.5275 vs 0.5259 · edge bets 9: won 78%, ROI +42% | 2323 windows · right 76% vs Kalshi 76% · logloss 0.4892 vs 0.4894 | — |
| ETH | 598 windows · right 75% vs Kalshi 75% · logloss 0.4953 vs 0.491 · edge bets 36: won 42%, ROI -23% | 2326 windows · right 76% vs Kalshi 76% · logloss 0.4968 vs 0.4964 | — |
| BTC | 597 windows · right 73% vs Kalshi 73% · logloss 0.5184 vs 0.5186 · edge bets 7: won 29%, ROI -51% | 2326 windows · right 74% vs Kalshi 74% · logloss 0.512 vs 0.5126 · edge bets 3: won 67%, ROI +13% | — |
| SOL | 596 windows · right 74% vs Kalshi 74% · logloss 0.5153 vs 0.5154 · edge bets 17: won 65%, ROI +21% | 2327 windows · right 76% vs Kalshi 75% · logloss 0.4943 vs 0.4946 | — |
| NEAR | 598 windows · right 74% vs Kalshi 74% · logloss 0.5056 vs 0.5055 · edge bets 4: won 100%, ROI +67% | 2324 windows · right 75% vs Kalshi 75% · logloss 0.5012 vs 0.5024 | — |
| HYPE | 598 windows · right 73% vs Kalshi 73% · logloss 0.5204 vs 0.521 · edge bets 12: won 42%, ROI -26% | 2323 windows · right 75% vs Kalshi 75% · logloss 0.5053 vs 0.5059 | — |
| BNB | 598 windows · right 76% vs Kalshi 76% · logloss 0.49 vs 0.4878 · edge bets 13: won 31%, ROI -44% | 2321 windows · right 75% vs Kalshi 75% · logloss 0.499 vs 0.4997 · edge bets 2: won 50%, ROI -6% | — |
| ZEC | 598 windows · right 75% vs Kalshi 76% · logloss 0.4892 vs 0.4873 · edge bets 2: won 50%, ROI -24% | 2170 windows · right 75% vs Kalshi 75% · logloss 0.5073 vs 0.5078 | — |

**All weeks:** 5379 windows · right 74% vs Kalshi 74% · logloss 0.5099 vs 0.5088 · edge bets 108: won 51%, ROI -8%

**All months:** 20762 windows · right 75% vs Kalshi 75% · logloss 0.4991 vs 0.4995 · edge bets 5: won 60%, ROI +6%

| Month | Result |
|---|---|
| 2026-09 | 822 windows · right 76% vs Kalshi 76% · logloss 0.4795 vs 0.4813 |
| 2026-10 | 8744 windows · right 76% vs Kalshi 75% · logloss 0.4949 vs 0.4954 · edge bets 4: won 50%, ROI -14% |
| 2026-11 | 11196 windows · right 75% vs Kalshi 75% · logloss 0.5038 vs 0.5041 · edge bets 1: won 100%, ROI +100% |

Strongest signals: `sgap` +0.049, `tleft` -0.041, `s_US` -0.027, `dmid5` +0.026, `m_BTC` +0.020

## Cheap-spike alerts
Contracts at 20¢ or less, 2-13 min left. Buy at the ask + fee, sell at 2x (at least +10¢) if the bid gets there before the close, otherwise hold to settlement. Alert when expected profit ≥ 3¢ per contract.

| Market | Weeks test | Months test | Proven |
|---|---|---|---|
| DOGE | setups 2,307, target reached normally 24% | setups 10,353, target reached normally 22% | — |
| XRP | setups 2,263, target reached normally 22% | setups 10,212, target reached normally 22% | — |
| ETH | setups 2,294, target reached normally 22% | setups 9,624, target reached normally 23% | — |
| BTC | setups 2,332, target reached normally 20% | setups 9,421, target reached normally 22% | — |
| SOL | setups 2,231, target reached normally 22% | setups 9,939, target reached normally 22% | — |
| NEAR | setups 2,389, target reached normally 22% | setups 9,879, target reached normally 22% | — |
| HYPE | setups 2,300, target reached normally 19% | setups 9,908, target reached normally 24% | — |
| BNB | setups 2,314, target reached normally 23% | setups 9,637, target reached normally 21% | — |
| ZEC | setups 2,482, target reached normally 22% | setups 9,396, target reached normally 22% | — |

**All weeks:** setups 20,912, target reached normally 22%

**All months:** setups 88,369, target reached normally 22%

## Wave alerts (buy near the low, cash out before the close)
Either side at 12-60¢ with 4-13 min left. Buy at the ask + fee, sell when the bid is 12¢ higher, otherwise hold to settlement. Alert when expected profit ≥ 3¢.

| Market | Weeks test | Months test | Proven |
|---|---|---|---|
| DOGE | setups 5,912, target reached normally 57% | setups 21,752, target reached normally 55% | — |
| XRP | setups 5,837, target reached normally 58% | setups 21,846, target reached normally 55% | — |
| ETH | setups 5,826, target reached normally 55% | setups 22,528, target reached normally 56% | — |
| BTC | setups 5,888, target reached normally 57% | setups 23,196, target reached normally 56% | — |
| SOL | setups 5,856, target reached normally 56% | setups 22,144, target reached normally 56% | — |
| NEAR | setups 5,731, target reached normally 58% | setups 22,154, target reached normally 56% | — |
| HYPE | setups 5,855, target reached normally 56% | setups 21,890, target reached normally 56% | — |
| BNB | setups 5,789, target reached normally 55% | setups 21,983, target reached normally 55% | — |
| ZEC | setups 5,617, target reached normally 56% | setups 20,433, target reached normally 56% | — |
