# Kalshi crypto 15-min model report
Trained 2026-11-30 12:24 ET

Model = Kalshi's own price + what it misses (quote changes, spread, volume, order flow, big-money flow, time left, session, market).
**Weeks** = trained on the older 70% of the last 3 weeks, tested on the newest 30%. **Months** = trained on the 3 weeks, tested on older months it never saw. Edge bets buy at the ask + fee when the model beats it by 4+ pts (≤70¢), held to settlement.
Order-flow coverage: 0% of rows · commodity whale events on file: 147303

| Market | Weeks test | Months test | Proven |
|---|---|---|---|
| DOGE | 598 windows · right 72% vs Kalshi 72% · logloss 0.5343 vs 0.5352 · edge bets 47: won 38%, ROI -32% | 1755 windows · right 76% vs Kalshi 76% · logloss 0.4796 vs 0.4813 · edge bets 14: won 79%, ROI +44% | — |
| XRP | 597 windows · right 72% vs Kalshi 73% · logloss 0.5214 vs 0.5194 · edge bets 34: won 53%, ROI +0% | 1756 windows · right 76% vs Kalshi 76% · logloss 0.4913 vs 0.491 · edge bets 2: won 50%, ROI -6% | — |
| ETH | 598 windows · right 73% vs Kalshi 73% · logloss 0.5237 vs 0.5221 · edge bets 43: won 49%, ROI -7% | 1759 windows · right 76% vs Kalshi 76% · logloss 0.4951 vs 0.4941 · edge bets 1: won 100%, ROI +96% | — |
| BTC | 597 windows · right 72% vs Kalshi 73% · logloss 0.5287 vs 0.5247 · edge bets 78: won 45%, ROI -18% | 1759 windows · right 74% vs Kalshi 74% · logloss 0.5149 vs 0.5166 · edge bets 44: won 68%, ROI +20% | — |
| SOL | 598 windows · right 75% vs Kalshi 74% · logloss 0.5044 vs 0.504 · edge bets 30: won 60%, ROI +8% | 1760 windows · right 76% vs Kalshi 76% · logloss 0.4961 vs 0.496 · edge bets 3: won 67%, ROI +27% | — |
| NEAR | 598 windows · right 74% vs Kalshi 74% · logloss 0.5118 vs 0.5117 · edge bets 41: won 61%, ROI +10% | 1757 windows · right 75% vs Kalshi 75% · logloss 0.5007 vs 0.5019 · edge bets 7: won 71%, ROI +23% | — |
| HYPE | 597 windows · right 75% vs Kalshi 74% · logloss 0.5117 vs 0.5117 · edge bets 28: won 61%, ROI +12% | 1756 windows · right 75% vs Kalshi 75% · logloss 0.5002 vs 0.5021 · edge bets 4: won 100%, ROI +70% | — |
| BNB | 598 windows · right 73% vs Kalshi 73% · logloss 0.5264 vs 0.5258 · edge bets 67: won 61%, ROI +14% | 1754 windows · right 75% vs Kalshi 75% · logloss 0.4929 vs 0.4942 · edge bets 36: won 56%, ROI +2% | — |
| ZEC | 598 windows · right 76% vs Kalshi 76% · logloss 0.4943 vs 0.4932 · edge bets 30: won 60%, ROI +2% | 1603 windows · right 75% vs Kalshi 75% · logloss 0.5027 vs 0.5033 · edge bets 1: won 0%, ROI -100% | — |

**All weeks:** 5379 windows · right 74% vs Kalshi 74% · logloss 0.5175 vs 0.5165 · edge bets 398: won 53%, ROI -3%

**All months:** 15659 windows · right 75% vs Kalshi 75% · logloss 0.4971 vs 0.4978 · edge bets 112: won 66%, ROI +19%

| Month | Result |
|---|---|
| 2026-09 | 822 windows · right 76% vs Kalshi 76% · logloss 0.4797 vs 0.4813 · edge bets 4: won 50%, ROI +0% |
| 2026-10 | 8744 windows · right 76% vs Kalshi 75% · logloss 0.4947 vs 0.4954 · edge bets 53: won 68%, ROI +23% |
| 2026-11 | 6093 windows · right 75% vs Kalshi 75% · logloss 0.5027 vs 0.5036 · edge bets 55: won 66%, ROI +17% |

Strongest signals: `sgap` +0.066, `s_US` -0.036, `tleft` -0.035, `dmid5` +0.034, `sr1` +0.029

## Cheap-spike alerts
Contracts at 20¢ or less, 2-13 min left. Buy at the ask + fee, sell at 2x (at least +10¢) if the bid gets there before the close, otherwise hold to settlement. Alert when expected profit ≥ 3¢ per contract.

| Market | Weeks test | Months test | Proven |
|---|---|---|---|
| DOGE | setups 2,279, target reached normally 22% | setups 7,861, target reached normally 21% | — |
| XRP | setups 2,455, target reached normally 24% | setups 7,762, target reached normally 21% | — |
| ETH | setups 2,235, target reached normally 22% | setups 7,263, target reached normally 22% | — |
| BTC | setups 2,246, target reached normally 21% | setups 7,026, target reached normally 21% | — |
| SOL | setups 2,414, target reached normally 22% | setups 7,498, target reached normally 22% | — |
| NEAR | setups 2,431, target reached normally 25% | setups 7,514, target reached normally 22% | — |
| HYPE | setups 2,219, target reached normally 19% | setups 7,498, target reached normally 23% | — |
| BNB | setups 2,314, target reached normally 23% | setups 7,321, target reached normally 21% | — |
| ZEC | setups 2,443, target reached normally 20% | setups 7,030, target reached normally 21% | — |

**All weeks:** setups 21,036, target reached normally 22%

**All months:** setups 66,773, target reached normally 22%

## Wave alerts (buy near the low, cash out before the close)
Either side at 12-60¢ with 4-13 min left. Buy at the ask + fee, sell when the bid is 12¢ higher, otherwise hold to settlement. Alert when expected profit ≥ 3¢.

| Market | Weeks test | Months test | Proven |
|---|---|---|---|
| DOGE | setups 6,226, target reached normally 59% | setups 16,483, target reached normally 55% | — |
| XRP | setups 5,879, target reached normally 59% | setups 16,582, target reached normally 55% | — |
| ETH | setups 6,116, target reached normally 58% | setups 17,189, target reached normally 56% | — |
| BTC | setups 6,371, target reached normally 57% | setups 17,806, target reached normally 56% | — |
| SOL | setups 5,994, target reached normally 56% | setups 16,790, target reached normally 56% | — |
| NEAR | setups 5,923, target reached normally 58% | setups 16,723, target reached normally 56% | — |
| HYPE | setups 6,115, target reached normally 57% | setups 16,593, target reached normally 56% | — |
| BNB | setups 6,090, target reached normally 59% | setups 16,664, target reached normally 55% | — |
| ZEC | setups 5,838, target reached normally 56% | setups 15,021, target reached normally 56% | — |
