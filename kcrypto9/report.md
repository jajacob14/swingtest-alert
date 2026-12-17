# Kalshi crypto 15-min model report
Trained 2026-12-17 00:09 ET

Model = Kalshi's own price + what it misses (quote changes, spread, volume, order flow, big-money flow, time left, session, market).
**Weeks** = trained on the older 70% of the last 3 weeks, tested on the newest 30%. **Months** = trained on the 3 weeks, tested on older months it never saw. Edge bets buy at the ask + fee when the model beats it by 4+ pts (≤70¢), held to settlement.
Order-flow coverage: 0% of rows · commodity whale events on file: 577689

| Market | Weeks test | Months test | Proven |
|---|---|---|---|
| DOGE | 597 windows · right 73% vs Kalshi 73% · logloss 0.5337 vs 0.5338 · edge bets 1: won 0%, ROI -100% | 3322 windows · right 75% vs Kalshi 75% · logloss 0.4986 vs 0.4974 | — |
| XRP | 598 windows · right 75% vs Kalshi 75% · logloss 0.4995 vs 0.4997 | 3323 windows · right 76% vs Kalshi 76% · logloss 0.4991 vs 0.4991 | — |
| ETH | 597 windows · right 76% vs Kalshi 76% · logloss 0.4938 vs 0.4935 | 3326 windows · right 75% vs Kalshi 75% · logloss 0.5049 vs 0.5046 | — |
| BTC | 598 windows · right 77% vs Kalshi 76% · logloss 0.4841 vs 0.4853 · edge bets 1: won 0%, ROI -100% | 3326 windows · right 74% vs Kalshi 74% · logloss 0.515 vs 0.5129 · edge bets 6: won 50%, ROI -6% | — |
| SOL | 597 windows · right 73% vs Kalshi 73% · logloss 0.5247 vs 0.5235 | 3327 windows · right 75% vs Kalshi 75% · logloss 0.4991 vs 0.4988 | — |
| NEAR | 598 windows · right 72% vs Kalshi 72% · logloss 0.5302 vs 0.53 | 3324 windows · right 75% vs Kalshi 75% · logloss 0.5 vs 0.5 | — |
| HYPE | 598 windows · right 75% vs Kalshi 75% · logloss 0.4983 vs 0.497 | 3323 windows · right 74% vs Kalshi 74% · logloss 0.5123 vs 0.5114 | — |
| BNB | 597 windows · right 75% vs Kalshi 75% · logloss 0.5007 vs 0.5003 | 3321 windows · right 75% vs Kalshi 75% · logloss 0.5035 vs 0.5025 | — |
| ZEC | 598 windows · right 77% vs Kalshi 77% · logloss 0.4749 vs 0.4762 | 3170 windows · right 74% vs Kalshi 74% · logloss 0.5086 vs 0.5087 | — |

**All weeks:** 5378 windows · right 75% vs Kalshi 75% · logloss 0.5045 vs 0.5044 · edge bets 2: won 0%, ROI -100%

**All months:** 29762 windows · right 75% vs Kalshi 75% · logloss 0.5046 vs 0.5039 · edge bets 6: won 50%, ROI -6%

| Month | Result |
|---|---|
| 2026-09 | 822 windows · right 76% vs Kalshi 76% · logloss 0.4806 vs 0.4813 |
| 2026-10 | 8744 windows · right 76% vs Kalshi 75% · logloss 0.4958 vs 0.4954 · edge bets 4: won 50%, ROI -10% |
| 2026-11 | 20196 windows · right 74% vs Kalshi 75% · logloss 0.5094 vs 0.5086 · edge bets 2: won 50%, ROI -0% |

Strongest signals: `svz` -0.024, `s_US` -0.024, `s_ASIA` +0.020, `tleft` -0.019, `ext` +0.015

## Cheap-spike alerts
Contracts at 20¢ or less, 2-13 min left. Buy at the ask + fee, sell at 2x (at least +10¢) if the bid gets there before the close, otherwise hold to settlement. Alert when expected profit ≥ 3¢ per contract.

| Market | Weeks test | Months test | Proven |
|---|---|---|---|
| DOGE | setups 2,238, target reached normally 25% | setups 14,368, target reached normally 22% | — |
| XRP | setups 2,232, target reached normally 23% | setups 14,422, target reached normally 23% | — |
| ETH | setups 2,337, target reached normally 21% | setups 13,652, target reached normally 24% | — |
| BTC | setups 2,225, target reached normally 20% | setups 13,425, target reached normally 22% | — |
| SOL | setups 2,269, target reached normally 23% | setups 14,037, target reached normally 22% | — |
| NEAR | setups 2,076, target reached normally 21% | setups 14,156, target reached normally 22% | — |
| HYPE | setups 2,331, target reached normally 22% | setups 13,913, target reached normally 23% | — |
| BNB | setups 2,361, target reached normally 24% | setups 13,730, target reached normally 22% | — |
| ZEC | setups 2,387, target reached normally 21% | setups 13,375, target reached normally 22% | — |

**All weeks:** setups 20,456, target reached normally 22%

**All months:** setups 125,078, target reached normally 22%

## Wave alerts (buy near the low, cash out before the close)
Either side at 12-60¢ with 4-13 min left. Buy at the ask + fee, sell when the bid is 12¢ higher, otherwise hold to settlement. Alert when expected profit ≥ 3¢.

| Market | Weeks test | Months test | Proven |
|---|---|---|---|
| DOGE | setups 6,143, target reached normally 58% | setups 31,601, target reached normally 56% | — |
| XRP | setups 6,165, target reached normally 57% | setups 31,236, target reached normally 56% | — |
| ETH | setups 5,862, target reached normally 55% | setups 32,317, target reached normally 57% | — |
| BTC | setups 6,182, target reached normally 56% | setups 33,127, target reached normally 57% | — |
| SOL | setups 6,148, target reached normally 59% | setups 31,917, target reached normally 56% | — |
| NEAR | setups 6,260, target reached normally 59% | setups 31,642, target reached normally 56% | — |
| HYPE | setups 5,984, target reached normally 56% | setups 31,671, target reached normally 57% | — |
| BNB | setups 5,830, target reached normally 56% | setups 31,583, target reached normally 56% | — |
| ZEC | setups 5,812, target reached normally 55% | setups 30,243, target reached normally 56% | — |
