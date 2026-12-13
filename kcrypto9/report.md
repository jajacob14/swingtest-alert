# Kalshi crypto 15-min model report
Trained 2026-12-13 09:16 ET

Model = Kalshi's own price + what it misses (quote changes, spread, volume, order flow, big-money flow, time left, session, market).
**Weeks** = trained on the older 70% of the last 3 weeks, tested on the newest 30%. **Months** = trained on the 3 weeks, tested on older months it never saw. Edge bets buy at the ask + fee when the model beats it by 4+ pts (≤70¢), held to settlement.
Order-flow coverage: 0% of rows · commodity whale events on file: 486270

| Market | Weeks test | Months test | Proven |
|---|---|---|---|
| DOGE | 597 windows · right 71% vs Kalshi 71% · logloss 0.5445 vs 0.5435 · edge bets 8: won 88%, ROI +43% | 2975 windows · right 76% vs Kalshi 76% · logloss 0.4912 vs 0.49 | — |
| XRP | 597 windows · right 69% vs Kalshi 69% · logloss 0.5672 vs 0.5674 · edge bets 2: won 100%, ROI +60% | 2976 windows · right 76% vs Kalshi 76% · logloss 0.4945 vs 0.4945 | — |
| ETH | 597 windows · right 74% vs Kalshi 74% · logloss 0.5187 vs 0.5189 · edge bets 1: won 0%, ROI -100% | 2979 windows · right 75% vs Kalshi 75% · logloss 0.5003 vs 0.5 | — |
| BTC | 597 windows · right 74% vs Kalshi 73% · logloss 0.5197 vs 0.5214 | 2979 windows · right 74% vs Kalshi 74% · logloss 0.514 vs 0.5113 · edge bets 21: won 48%, ROI -13% | — |
| SOL | 598 windows · right 71% vs Kalshi 71% · logloss 0.5523 vs 0.5508 · edge bets 1: won 0%, ROI -100% | 2980 windows · right 75% vs Kalshi 75% · logloss 0.498 vs 0.4978 | — |
| NEAR | 597 windows · right 72% vs Kalshi 73% · logloss 0.5232 vs 0.5233 · edge bets 1: won 0%, ROI -100% | 2977 windows · right 75% vs Kalshi 75% · logloss 0.5007 vs 0.5009 | — |
| HYPE | 598 windows · right 75% vs Kalshi 75% · logloss 0.5053 vs 0.503 · edge bets 1: won 0%, ROI -100% | 2976 windows · right 75% vs Kalshi 75% · logloss 0.5097 vs 0.509 | — |
| BNB | 597 windows · right 74% vs Kalshi 74% · logloss 0.5145 vs 0.5119 · edge bets 5: won 20%, ROI -59% | 2974 windows · right 75% vs Kalshi 75% · logloss 0.5002 vs 0.4996 | — |
| ZEC | 598 windows · right 75% vs Kalshi 75% · logloss 0.5014 vs 0.5005 · edge bets 6: won 33%, ROI -36% | 2823 windows · right 74% vs Kalshi 74% · logloss 0.5084 vs 0.5085 | — |

**All weeks:** 5376 windows · right 73% vs Kalshi 73% · logloss 0.5275 vs 0.5268 · edge bets 25: won 48%, ROI -13%

**All months:** 26639 windows · right 75% vs Kalshi 75% · logloss 0.5019 vs 0.5013 · edge bets 21: won 48%, ROI -13%

| Month | Result |
|---|---|
| 2026-09 | 822 windows · right 76% vs Kalshi 76% · logloss 0.4802 vs 0.4813 |
| 2026-10 | 8744 windows · right 76% vs Kalshi 75% · logloss 0.4957 vs 0.4954 · edge bets 7: won 71%, ROI +34% |
| 2026-11 | 17073 windows · right 75% vs Kalshi 75% · logloss 0.5061 vs 0.5052 · edge bets 14: won 36%, ROI -36% |

Strongest signals: `tleft` -0.028, `svz` -0.024, `s_ASIA` +0.024, `s_US` -0.024, `dmid5` +0.015

## Cheap-spike alerts
Contracts at 20¢ or less, 2-13 min left. Buy at the ask + fee, sell at 2x (at least +10¢) if the bid gets there before the close, otherwise hold to settlement. Alert when expected profit ≥ 3¢ per contract.

| Market | Weeks test | Months test | Proven |
|---|---|---|---|
| DOGE | setups 2,077, target reached normally 20% | setups 13,082, target reached normally 22% | — |
| XRP | setups 1,988, target reached normally 23% | setups 13,007, target reached normally 22% | — |
| ETH | setups 2,076, target reached normally 22% | setups 12,301, target reached normally 24% | — |
| BTC | setups 2,018, target reached normally 22% | setups 12,134, target reached normally 22% | — |
| SOL | setups 2,154, target reached normally 25% | setups 12,672, target reached normally 22% | — |
| NEAR | setups 2,168, target reached normally 22% | setups 12,728, target reached normally 22% | — |
| HYPE | setups 2,187, target reached normally 22% | setups 12,568, target reached normally 24% | — |
| BNB | setups 2,165, target reached normally 22% | setups 12,388, target reached normally 21% | — |
| ZEC | setups 2,290, target reached normally 20% | setups 12,005, target reached normally 22% | — |

**All weeks:** setups 19,123, target reached normally 22%

**All months:** setups 112,885, target reached normally 22%

## Wave alerts (buy near the low, cash out before the close)
Either side at 12-60¢ with 4-13 min left. Buy at the ask + fee, sell when the bid is 12¢ higher, otherwise hold to settlement. Alert when expected profit ≥ 3¢.

| Market | Weeks test | Months test | Proven |
|---|---|---|---|
| DOGE | setups 6,350, target reached normally 59% | setups 27,907, target reached normally 56% | — |
| XRP | setups 6,454, target reached normally 60% | setups 27,774, target reached normally 55% | — |
| ETH | setups 6,232, target reached normally 57% | setups 28,774, target reached normally 56% | — |
| BTC | setups 6,536, target reached normally 58% | setups 29,582, target reached normally 57% | — |
| SOL | setups 6,283, target reached normally 60% | setups 28,387, target reached normally 56% | — |
| NEAR | setups 6,244, target reached normally 58% | setups 28,239, target reached normally 56% | — |
| HYPE | setups 6,228, target reached normally 55% | setups 28,138, target reached normally 56% | — |
| BNB | setups 6,102, target reached normally 57% | setups 28,159, target reached normally 55% | — |
| ZEC | setups 5,940, target reached normally 56% | setups 26,832, target reached normally 57% | — |
