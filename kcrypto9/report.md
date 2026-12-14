# Kalshi crypto 15-min model report
Trained 2026-12-14 03:21 ET

Model = Kalshi's own price + what it misses (quote changes, spread, volume, order flow, big-money flow, time left, session, market).
**Weeks** = trained on the older 70% of the last 3 weeks, tested on the newest 30%. **Months** = trained on the 3 weeks, tested on older months it never saw. Edge bets buy at the ask + fee when the model beats it by 4+ pts (≤70¢), held to settlement.
Order-flow coverage: 0% of rows · commodity whale events on file: 504096

| Market | Weeks test | Months test | Proven |
|---|---|---|---|
| DOGE | 598 windows · right 72% vs Kalshi 72% · logloss 0.5348 vs 0.5346 | 3047 windows · right 76% vs Kalshi 76% · logloss 0.4912 vs 0.49 | — |
| XRP | 597 windows · right 70% vs Kalshi 69% · logloss 0.5533 vs 0.5543 · edge bets 1: won 100%, ROI +72% | 3048 windows · right 76% vs Kalshi 76% · logloss 0.4952 vs 0.4952 | — |
| ETH | 598 windows · right 75% vs Kalshi 75% · logloss 0.5106 vs 0.5104 | 3051 windows · right 75% vs Kalshi 75% · logloss 0.4999 vs 0.4995 | — |
| BTC | 598 windows · right 74% vs Kalshi 74% · logloss 0.5149 vs 0.5158 | 3051 windows · right 74% vs Kalshi 74% · logloss 0.514 vs 0.5111 · edge bets 12: won 50%, ROI -6% | — |
| SOL | 597 windows · right 72% vs Kalshi 72% · logloss 0.5376 vs 0.5365 · edge bets 1: won 0%, ROI -100% | 3052 windows · right 75% vs Kalshi 75% · logloss 0.4981 vs 0.498 | — |
| NEAR | 598 windows · right 73% vs Kalshi 73% · logloss 0.5192 vs 0.5191 | 3049 windows · right 75% vs Kalshi 75% · logloss 0.5009 vs 0.5009 | — |
| HYPE | 598 windows · right 74% vs Kalshi 74% · logloss 0.516 vs 0.5129 | 3048 windows · right 75% vs Kalshi 75% · logloss 0.5104 vs 0.5097 | — |
| BNB | 597 windows · right 75% vs Kalshi 74% · logloss 0.5091 vs 0.5071 · edge bets 2: won 50%, ROI +3% | 3046 windows · right 75% vs Kalshi 75% · logloss 0.4993 vs 0.4985 | — |
| ZEC | 598 windows · right 76% vs Kalshi 75% · logloss 0.4945 vs 0.4949 · edge bets 1: won 0%, ROI -100% | 2895 windows · right 74% vs Kalshi 74% · logloss 0.5104 vs 0.5104 | — |

**All weeks:** 5379 windows · right 73% vs Kalshi 73% · logloss 0.5212 vs 0.5207 · edge bets 5: won 40%, ROI -22%

**All months:** 27287 windows · right 75% vs Kalshi 75% · logloss 0.5021 vs 0.5015 · edge bets 12: won 50%, ROI -6%

| Month | Result |
|---|---|
| 2026-09 | 822 windows · right 76% vs Kalshi 76% · logloss 0.4801 vs 0.4813 |
| 2026-10 | 8744 windows · right 76% vs Kalshi 75% · logloss 0.4958 vs 0.4954 · edge bets 5: won 60%, ROI +8% |
| 2026-11 | 17721 windows · right 75% vs Kalshi 75% · logloss 0.5063 vs 0.5054 · edge bets 7: won 43%, ROI -17% |

Strongest signals: `tleft` -0.024, `svz` -0.023, `s_ASIA` +0.022, `s_US` -0.022, `m_NEAR` -0.015

## Cheap-spike alerts
Contracts at 20¢ or less, 2-13 min left. Buy at the ask + fee, sell at 2x (at least +10¢) if the bid gets there before the close, otherwise hold to settlement. Alert when expected profit ≥ 3¢ per contract.

| Market | Weeks test | Months test | Proven |
|---|---|---|---|
| DOGE | setups 2,088, target reached normally 21% | setups 13,358, target reached normally 22% | — |
| XRP | setups 2,070, target reached normally 22% | setups 13,291, target reached normally 22% | — |
| ETH | setups 2,123, target reached normally 22% | setups 12,577, target reached normally 24% | — |
| BTC | setups 2,032, target reached normally 21% | setups 12,393, target reached normally 22% | — |
| SOL | setups 2,152, target reached normally 23% | setups 12,930, target reached normally 22% | — |
| NEAR | setups 2,166, target reached normally 21% | setups 13,017, target reached normally 22% | — |
| HYPE | setups 2,220, target reached normally 22% | setups 12,848, target reached normally 24% | — |
| BNB | setups 2,231, target reached normally 22% | setups 12,691, target reached normally 21% | — |
| ZEC | setups 2,335, target reached normally 20% | setups 12,278, target reached normally 22% | — |

**All weeks:** setups 19,417, target reached normally 22%

**All months:** setups 115,383, target reached normally 22%

## Wave alerts (buy near the low, cash out before the close)
Either side at 12-60¢ with 4-13 min left. Buy at the ask + fee, sell when the bid is 12¢ higher, otherwise hold to settlement. Alert when expected profit ≥ 3¢.

| Market | Weeks test | Months test | Proven |
|---|---|---|---|
| DOGE | setups 6,317, target reached normally 58% | setups 28,644, target reached normally 56% | — |
| XRP | setups 6,414, target reached normally 60% | setups 28,497, target reached normally 55% | — |
| ETH | setups 6,144, target reached normally 56% | setups 29,528, target reached normally 56% | — |
| BTC | setups 6,516, target reached normally 57% | setups 30,349, target reached normally 57% | — |
| SOL | setups 6,260, target reached normally 59% | setups 29,125, target reached normally 56% | — |
| NEAR | setups 6,168, target reached normally 57% | setups 28,987, target reached normally 56% | — |
| HYPE | setups 6,198, target reached normally 56% | setups 28,887, target reached normally 56% | — |
| BNB | setups 6,052, target reached normally 56% | setups 28,855, target reached normally 55% | — |
| ZEC | setups 5,889, target reached normally 56% | setups 27,553, target reached normally 57% | — |
