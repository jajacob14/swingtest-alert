# Kalshi crypto 15-min model report
Trained 2026-12-16 12:37 ET

Model = Kalshi's own price + what it misses (quote changes, spread, volume, order flow, big-money flow, time left, session, market).
**Weeks** = trained on the older 70% of the last 3 weeks, tested on the newest 30%. **Months** = trained on the 3 weeks, tested on older months it never saw. Edge bets buy at the ask + fee when the model beats it by 4+ pts (≤70¢), held to settlement.
Order-flow coverage: 0% of rows · commodity whale events on file: 563802

| Market | Weeks test | Months test | Proven |
|---|---|---|---|
| DOGE | 598 windows · right 72% vs Kalshi 72% · logloss 0.5393 vs 0.5394 · edge bets 1: won 0%, ROI -100% | 3276 windows · right 75% vs Kalshi 75% · logloss 0.4976 vs 0.4962 | — |
| XRP | 597 windows · right 73% vs Kalshi 73% · logloss 0.5222 vs 0.5223 | 3277 windows · right 76% vs Kalshi 76% · logloss 0.4996 vs 0.4995 | — |
| ETH | 597 windows · right 76% vs Kalshi 76% · logloss 0.4915 vs 0.4928 | 3280 windows · right 75% vs Kalshi 75% · logloss 0.504 vs 0.5036 | — |
| BTC | 598 windows · right 77% vs Kalshi 76% · logloss 0.484 vs 0.4854 | 3280 windows · right 74% vs Kalshi 74% · logloss 0.5142 vs 0.5122 · edge bets 6: won 50%, ROI -6% | — |
| SOL | 597 windows · right 73% vs Kalshi 73% · logloss 0.5371 vs 0.5363 | 3281 windows · right 75% vs Kalshi 75% · logloss 0.4979 vs 0.4975 | — |
| NEAR | 598 windows · right 71% vs Kalshi 71% · logloss 0.5309 vs 0.5311 | 3278 windows · right 75% vs Kalshi 75% · logloss 0.4985 vs 0.4986 | — |
| HYPE | 598 windows · right 75% vs Kalshi 75% · logloss 0.5005 vs 0.4991 | 3277 windows · right 74% vs Kalshi 74% · logloss 0.5131 vs 0.5123 | — |
| BNB | 597 windows · right 75% vs Kalshi 75% · logloss 0.5028 vs 0.5028 | 3275 windows · right 75% vs Kalshi 75% · logloss 0.5031 vs 0.5021 · edge bets 1: won 100%, ROI +82% | — |
| ZEC | 598 windows · right 77% vs Kalshi 77% · logloss 0.4765 vs 0.4776 | 3124 windows · right 74% vs Kalshi 74% · logloss 0.5094 vs 0.5094 | — |

**All weeks:** 5378 windows · right 74% vs Kalshi 74% · logloss 0.5095 vs 0.5097 · edge bets 1: won 0%, ROI -100%

**All months:** 29348 windows · right 75% vs Kalshi 75% · logloss 0.5041 vs 0.5035 · edge bets 7: won 57%, ROI +6%

| Month | Result |
|---|---|
| 2026-09 | 822 windows · right 76% vs Kalshi 76% · logloss 0.4804 vs 0.4813 |
| 2026-10 | 8744 windows · right 76% vs Kalshi 75% · logloss 0.4959 vs 0.4954 · edge bets 4: won 50%, ROI -10% |
| 2026-11 | 19782 windows · right 74% vs Kalshi 75% · logloss 0.5088 vs 0.508 · edge bets 3: won 67%, ROI +29% |

Strongest signals: `s_US` -0.026, `svz` -0.026, `tleft` -0.023, `s_ASIA` +0.021, `ext` +0.016

## Cheap-spike alerts
Contracts at 20¢ or less, 2-13 min left. Buy at the ask + fee, sell at 2x (at least +10¢) if the bid gets there before the close, otherwise hold to settlement. Alert when expected profit ≥ 3¢ per contract.

| Market | Weeks test | Months test | Proven |
|---|---|---|---|
| DOGE | setups 2,212, target reached normally 25% | setups 14,226, target reached normally 22% | — |
| XRP | setups 2,185, target reached normally 25% | setups 14,215, target reached normally 23% | — |
| ETH | setups 2,308, target reached normally 22% | setups 13,479, target reached normally 24% | — |
| BTC | setups 2,231, target reached normally 21% | setups 13,257, target reached normally 22% | — |
| SOL | setups 2,261, target reached normally 24% | setups 13,860, target reached normally 22% | — |
| NEAR | setups 2,087, target reached normally 22% | setups 13,976, target reached normally 22% | — |
| HYPE | setups 2,341, target reached normally 22% | setups 13,729, target reached normally 24% | — |
| BNB | setups 2,351, target reached normally 25% | setups 13,571, target reached normally 22% | — |
| ZEC | setups 2,411, target reached normally 21% | setups 13,209, target reached normally 22% | — |

**All weeks:** setups 20,387, target reached normally 23%

**All months:** setups 123,522, target reached normally 22%

## Wave alerts (buy near the low, cash out before the close)
Either side at 12-60¢ with 4-13 min left. Buy at the ask + fee, sell when the bid is 12¢ higher, otherwise hold to settlement. Alert when expected profit ≥ 3¢.

| Market | Weeks test | Months test | Proven |
|---|---|---|---|
| DOGE | setups 6,178, target reached normally 58% | setups 31,069, target reached normally 56% | — |
| XRP | setups 6,292, target reached normally 59% | setups 30,797, target reached normally 56% | — |
| ETH | setups 5,883, target reached normally 55% | setups 31,819, target reached normally 57% | — |
| BTC | setups 6,201, target reached normally 56% | setups 32,632, target reached normally 57% | — |
| SOL | setups 6,189, target reached normally 59% | setups 31,448, target reached normally 56% | — |
| NEAR | setups 6,234, target reached normally 59% | setups 31,184, target reached normally 56% | — |
| HYPE | setups 6,012, target reached normally 56% | setups 31,220, target reached normally 57% | — |
| BNB | setups 5,876, target reached normally 56% | setups 31,109, target reached normally 56% | — |
| ZEC | setups 5,776, target reached normally 55% | setups 29,781, target reached normally 56% | — |
