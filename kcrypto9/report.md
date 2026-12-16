# Kalshi crypto 15-min model report
Trained 2026-12-16 01:06 ET

Model = Kalshi's own price + what it misses (quote changes, spread, volume, order flow, big-money flow, time left, session, market).
**Weeks** = trained on the older 70% of the last 3 weeks, tested on the newest 30%. **Months** = trained on the 3 weeks, tested on older months it never saw. Edge bets buy at the ask + fee when the model beats it by 4+ pts (≤70¢), held to settlement.
Order-flow coverage: 0% of rows · commodity whale events on file: 553288

| Market | Weeks test | Months test | Proven |
|---|---|---|---|
| DOGE | 598 windows · right 72% vs Kalshi 73% · logloss 0.54 vs 0.539 · edge bets 5: won 40%, ROI -36% | 3230 windows · right 75% vs Kalshi 76% · logloss 0.4964 vs 0.4952 | — |
| XRP | 597 windows · right 73% vs Kalshi 72% · logloss 0.5226 vs 0.5217 · edge bets 3: won 33%, ROI -46% | 3231 windows · right 76% vs Kalshi 76% · logloss 0.4998 vs 0.4998 | — |
| ETH | 598 windows · right 77% vs Kalshi 77% · logloss 0.4852 vs 0.4865 | 3234 windows · right 75% vs Kalshi 75% · logloss 0.5025 vs 0.5022 | — |
| BTC | 597 windows · right 77% vs Kalshi 76% · logloss 0.4885 vs 0.488 · edge bets 7: won 86%, ROI +58% | 3234 windows · right 74% vs Kalshi 74% · logloss 0.5144 vs 0.5123 · edge bets 7: won 43%, ROI -16% | — |
| SOL | 598 windows · right 73% vs Kalshi 73% · logloss 0.5367 vs 0.534 · edge bets 2: won 0%, ROI -100% | 3235 windows · right 75% vs Kalshi 75% · logloss 0.4976 vs 0.4972 | — |
| NEAR | 597 windows · right 72% vs Kalshi 72% · logloss 0.5262 vs 0.525 · edge bets 1: won 100%, ROI +96% | 3232 windows · right 75% vs Kalshi 75% · logloss 0.4995 vs 0.4996 | — |
| HYPE | 598 windows · right 74% vs Kalshi 74% · logloss 0.5063 vs 0.5027 · edge bets 5: won 80%, ROI +57% | 3231 windows · right 74% vs Kalshi 74% · logloss 0.5124 vs 0.5117 | — |
| BNB | 598 windows · right 76% vs Kalshi 76% · logloss 0.4943 vs 0.4929 · edge bets 9: won 56%, ROI -1% | 3229 windows · right 75% vs Kalshi 75% · logloss 0.502 vs 0.5011 · edge bets 1: won 100%, ROI +82% | — |
| ZEC | 598 windows · right 77% vs Kalshi 77% · logloss 0.4721 vs 0.4734 | 3078 windows · right 74% vs Kalshi 74% · logloss 0.509 vs 0.5092 | — |

**All weeks:** 5379 windows · right 74% vs Kalshi 75% · logloss 0.5081 vs 0.5071 · edge bets 32: won 59%, ROI +6%

**All months:** 28934 windows · right 75% vs Kalshi 75% · logloss 0.5037 vs 0.5031 · edge bets 8: won 50%, ROI -3%

| Month | Result |
|---|---|
| 2026-09 | 822 windows · right 76% vs Kalshi 76% · logloss 0.4805 vs 0.4813 |
| 2026-10 | 8744 windows · right 76% vs Kalshi 75% · logloss 0.4958 vs 0.4954 · edge bets 4: won 50%, ROI -8% |
| 2026-11 | 19368 windows · right 75% vs Kalshi 75% · logloss 0.5084 vs 0.5076 · edge bets 4: won 50%, ROI +2% |

Strongest signals: `svz` -0.026, `s_US` -0.024, `tleft` -0.022, `s_ASIA` +0.019, `sr5` +0.013

## Cheap-spike alerts
Contracts at 20¢ or less, 2-13 min left. Buy at the ask + fee, sell at 2x (at least +10¢) if the bid gets there before the close, otherwise hold to settlement. Alert when expected profit ≥ 3¢ per contract.

| Market | Weeks test | Months test | Proven |
|---|---|---|---|
| DOGE | setups 2,209, target reached normally 25% | setups 14,052, target reached normally 22% | — |
| XRP | setups 2,224, target reached normally 24% | setups 14,021, target reached normally 23% | — |
| ETH | setups 2,275, target reached normally 21% | setups 13,318, target reached normally 24% | — |
| BTC | setups 2,207, target reached normally 22% | setups 13,085, target reached normally 22% | — |
| SOL | setups 2,263, target reached normally 25% | setups 13,698, target reached normally 22% | — |
| NEAR | setups 2,122, target reached normally 21% | setups 13,783, target reached normally 22% | — |
| HYPE | setups 2,339, target reached normally 22% | setups 13,569, target reached normally 24% | — |
| BNB | setups 2,368, target reached normally 24% | setups 13,411, target reached normally 22% | — |
| ZEC | setups 2,429, target reached normally 21% | setups 13,012, target reached normally 22% | — |

**All weeks:** setups 20,436, target reached normally 23%

**All months:** setups 121,949, target reached normally 22%

## Wave alerts (buy near the low, cash out before the close)
Either side at 12-60¢ with 4-13 min left. Buy at the ask + fee, sell when the bid is 12¢ higher, otherwise hold to settlement. Alert when expected profit ≥ 3¢.

| Market | Weeks test | Months test | Proven |
|---|---|---|---|
| DOGE | setups 6,180, target reached normally 58% | setups 30,588, target reached normally 56% | — |
| XRP | setups 6,245, target reached normally 59% | setups 30,367, target reached normally 56% | — |
| ETH | setups 5,950, target reached normally 55% | setups 31,357, target reached normally 56% | — |
| BTC | setups 6,258, target reached normally 56% | setups 32,192, target reached normally 57% | — |
| SOL | setups 6,179, target reached normally 59% | setups 30,984, target reached normally 56% | — |
| NEAR | setups 6,168, target reached normally 58% | setups 30,729, target reached normally 56% | — |
| HYPE | setups 5,980, target reached normally 57% | setups 30,741, target reached normally 57% | — |
| BNB | setups 5,872, target reached normally 55% | setups 30,658, target reached normally 55% | — |
| ZEC | setups 5,757, target reached normally 54% | setups 29,329, target reached normally 56% | — |
