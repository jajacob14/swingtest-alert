# Kalshi crypto 15-min model report
Trained 2026-12-17 11:40 ET

Model = Kalshi's own price + what it misses (quote changes, spread, volume, order flow, big-money flow, time left, session, market).
**Weeks** = trained on the older 70% of the last 3 weeks, tested on the newest 30%. **Months** = trained on the 3 weeks, tested on older months it never saw. Edge bets buy at the ask + fee when the model beats it by 4+ pts (≤70¢), held to settlement.
Order-flow coverage: 0% of rows · commodity whale events on file: 586835

| Market | Weeks test | Months test | Proven |
|---|---|---|---|
| DOGE | 598 windows · right 73% vs Kalshi 73% · logloss 0.5389 vs 0.5386 | 3360 windows · right 75% vs Kalshi 75% · logloss 0.4983 vs 0.4969 | — |
| XRP | 597 windows · right 76% vs Kalshi 75% · logloss 0.4907 vs 0.4918 | 3361 windows · right 76% vs Kalshi 76% · logloss 0.4989 vs 0.4988 | — |
| ETH | 596 windows · right 76% vs Kalshi 77% · logloss 0.4894 vs 0.4887 | 3364 windows · right 75% vs Kalshi 75% · logloss 0.5048 vs 0.5045 | — |
| BTC | 597 windows · right 76% vs Kalshi 76% · logloss 0.4897 vs 0.49 · edge bets 1: won 0%, ROI -100% | 3364 windows · right 74% vs Kalshi 74% · logloss 0.5155 vs 0.5131 · edge bets 7: won 43%, ROI -20% | — |
| SOL | 598 windows · right 74% vs Kalshi 74% · logloss 0.5148 vs 0.5141 | 3365 windows · right 75% vs Kalshi 75% · logloss 0.4997 vs 0.4992 | — |
| NEAR | 598 windows · right 72% vs Kalshi 72% · logloss 0.53 vs 0.5311 | 3362 windows · right 75% vs Kalshi 75% · logloss 0.5001 vs 0.5 · edge bets 1: won 0%, ROI -100% | — |
| HYPE | 598 windows · right 74% vs Kalshi 74% · logloss 0.5082 vs 0.5073 | 3361 windows · right 75% vs Kalshi 74% · logloss 0.5118 vs 0.511 | — |
| BNB | 598 windows · right 76% vs Kalshi 76% · logloss 0.4973 vs 0.4975 | 3359 windows · right 75% vs Kalshi 75% · logloss 0.5039 vs 0.5028 | — |
| ZEC | 598 windows · right 76% vs Kalshi 76% · logloss 0.4818 vs 0.483 | 3208 windows · right 74% vs Kalshi 74% · logloss 0.5071 vs 0.5073 | — |

**All weeks:** 5378 windows · right 75% vs Kalshi 75% · logloss 0.5046 vs 0.5048 · edge bets 1: won 0%, ROI -100%

**All months:** 30104 windows · right 75% vs Kalshi 75% · logloss 0.5045 vs 0.5037 · edge bets 8: won 38%, ROI -30%

| Month | Result |
|---|---|
| 2026-09 | 822 windows · right 77% vs Kalshi 76% · logloss 0.4803 vs 0.4813 |
| 2026-10 | 8744 windows · right 76% vs Kalshi 75% · logloss 0.4958 vs 0.4954 · edge bets 5: won 40%, ROI -28% |
| 2026-11 | 20538 windows · right 74% vs Kalshi 75% · logloss 0.5091 vs 0.5082 · edge bets 3: won 33%, ROI -33% |

Strongest signals: `svz` -0.025, `s_US` -0.022, `s_ASIA` +0.020, `tleft` -0.018, `m_NEAR` -0.015

## Cheap-spike alerts
Contracts at 20¢ or less, 2-13 min left. Buy at the ask + fee, sell at 2x (at least +10¢) if the bid gets there before the close, otherwise hold to settlement. Alert when expected profit ≥ 3¢ per contract.

| Market | Weeks test | Months test | Proven |
|---|---|---|---|
| DOGE | setups 2,227, target reached normally 25% | setups 14,512, target reached normally 22% | — |
| XRP | setups 2,260, target reached normally 23% | setups 14,595, target reached normally 23% | — |
| ETH | setups 2,352, target reached normally 20% | setups 13,781, target reached normally 24% | — |
| BTC | setups 2,213, target reached normally 20% | setups 13,564, target reached normally 22% | — |
| SOL | setups 2,277, target reached normally 22% | setups 14,187, target reached normally 22% | — |
| NEAR | setups 2,056, target reached normally 21% | setups 14,305, target reached normally 22% | — |
| HYPE | setups 2,323, target reached normally 22% | setups 14,046, target reached normally 23% | — |
| BNB | setups 2,390, target reached normally 23% | setups 13,870, target reached normally 22% | — |
| ZEC | setups 2,377, target reached normally 21% | setups 13,547, target reached normally 22% | — |

**All weeks:** setups 20,475, target reached normally 22%

**All months:** setups 126,407, target reached normally 22%

## Wave alerts (buy near the low, cash out before the close)
Either side at 12-60¢ with 4-13 min left. Buy at the ask + fee, sell when the bid is 12¢ higher, otherwise hold to settlement. Alert when expected profit ≥ 3¢.

| Market | Weeks test | Months test | Proven |
|---|---|---|---|
| DOGE | setups 6,170, target reached normally 58% | setups 32,000, target reached normally 56% | — |
| XRP | setups 6,119, target reached normally 57% | setups 31,595, target reached normally 56% | — |
| ETH | setups 5,865, target reached normally 54% | setups 32,719, target reached normally 57% | — |
| BTC | setups 6,206, target reached normally 57% | setups 33,535, target reached normally 57% | — |
| SOL | setups 6,182, target reached normally 59% | setups 32,292, target reached normally 56% | — |
| NEAR | setups 6,259, target reached normally 59% | setups 31,988, target reached normally 56% | — |
| HYPE | setups 6,006, target reached normally 57% | setups 32,033, target reached normally 57% | — |
| BNB | setups 5,837, target reached normally 56% | setups 31,970, target reached normally 56% | — |
| ZEC | setups 5,896, target reached normally 55% | setups 30,582, target reached normally 56% | — |
