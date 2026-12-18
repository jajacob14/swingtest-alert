# Kalshi crypto 15-min model report
Trained 2026-12-18 10:43 ET

Model = Kalshi's own price + what it misses (quote changes, spread, volume, order flow, big-money flow, time left, session, market).
**Weeks** = trained on the older 70% of the last 3 weeks, tested on the newest 30%. **Months** = trained on the 3 weeks, tested on older months it never saw. Edge bets buy at the ask + fee when the model beats it by 4+ pts (≤70¢), held to settlement.
Order-flow coverage: 0% of rows · commodity whale events on file: 612517

| Market | Weeks test | Months test | Proven |
|---|---|---|---|
| DOGE | 598 windows · right 74% vs Kalshi 74% · logloss 0.5282 vs 0.5282 | 3452 windows · right 75% vs Kalshi 75% · logloss 0.4984 vs 0.4972 | — |
| XRP | 597 windows · right 77% vs Kalshi 77% · logloss 0.4718 vs 0.4722 | 3453 windows · right 76% vs Kalshi 75% · logloss 0.5002 vs 0.5 | — |
| ETH | 597 windows · right 76% vs Kalshi 76% · logloss 0.4897 vs 0.4894 | 3456 windows · right 75% vs Kalshi 75% · logloss 0.5057 vs 0.5053 | — |
| BTC | 598 windows · right 75% vs Kalshi 75% · logloss 0.4985 vs 0.4971 · edge bets 2: won 0%, ROI -100% | 3456 windows · right 74% vs Kalshi 74% · logloss 0.5158 vs 0.514 · edge bets 2: won 50%, ROI -4% | — |
| SOL | 597 windows · right 75% vs Kalshi 75% · logloss 0.4978 vs 0.4977 | 3457 windows · right 75% vs Kalshi 75% · logloss 0.5007 vs 0.5001 | — |
| NEAR | 597 windows · right 72% vs Kalshi 72% · logloss 0.5205 vs 0.5217 · edge bets 1: won 0%, ROI -100% | 3454 windows · right 75% vs Kalshi 75% · logloss 0.5009 vs 0.5009 · edge bets 1: won 0%, ROI -100% | — |
| HYPE | 598 windows · right 73% vs Kalshi 73% · logloss 0.5244 vs 0.5236 | 3453 windows · right 74% vs Kalshi 74% · logloss 0.5128 vs 0.5118 | — |
| BNB | 598 windows · right 75% vs Kalshi 75% · logloss 0.5004 vs 0.4992 | 3451 windows · right 74% vs Kalshi 75% · logloss 0.5046 vs 0.5035 | — |
| ZEC | 598 windows · right 76% vs Kalshi 76% · logloss 0.4823 vs 0.4834 | 3300 windows · right 74% vs Kalshi 74% · logloss 0.5069 vs 0.5071 | — |

**All weeks:** 5378 windows · right 75% vs Kalshi 75% · logloss 0.5016 vs 0.5015 · edge bets 3: won 0%, ROI -100%

**All months:** 30932 windows · right 75% vs Kalshi 75% · logloss 0.5051 vs 0.5044 · edge bets 3: won 33%, ROI -37%

| Month | Result |
|---|---|
| 2026-09 | 822 windows · right 77% vs Kalshi 76% · logloss 0.4805 vs 0.4813 |
| 2026-10 | 8744 windows · right 76% vs Kalshi 75% · logloss 0.4957 vs 0.4954 · edge bets 2: won 50%, ROI -10% |
| 2026-11 | 21366 windows · right 74% vs Kalshi 74% · logloss 0.5099 vs 0.509 · edge bets 1: won 0%, ROI -100% |

Strongest signals: `tleft` -0.022, `svz` -0.020, `s_US` -0.018, `s_ASIA` +0.017, `m_NEAR` -0.016

## Cheap-spike alerts
Contracts at 20¢ or less, 2-13 min left. Buy at the ask + fee, sell at 2x (at least +10¢) if the bid gets there before the close, otherwise hold to settlement. Alert when expected profit ≥ 3¢ per contract.

| Market | Weeks test | Months test | Proven |
|---|---|---|---|
| DOGE | setups 2,236, target reached normally 23% | setups 14,865, target reached normally 22% | — |
| XRP | setups 2,295, target reached normally 20% | setups 14,953, target reached normally 23% | — |
| ETH | setups 2,384, target reached normally 21% | setups 14,095, target reached normally 24% | — |
| BTC | setups 2,216, target reached normally 19% | setups 13,888, target reached normally 22% | — |
| SOL | setups 2,237, target reached normally 20% | setups 14,553, target reached normally 22% | — |
| NEAR | setups 2,016, target reached normally 20% | setups 14,701, target reached normally 23% | — |
| HYPE | setups 2,206, target reached normally 22% | setups 14,373, target reached normally 23% | — |
| BNB | setups 2,379, target reached normally 22% | setups 14,215, target reached normally 22% | — |
| ZEC | setups 2,354, target reached normally 20% | setups 13,899, target reached normally 22% | — |

**All weeks:** setups 20,323, target reached normally 21%

**All months:** setups 129,542, target reached normally 22%

## Wave alerts (buy near the low, cash out before the close)
Either side at 12-60¢ with 4-13 min left. Buy at the ask + fee, sell when the bid is 12¢ higher, otherwise hold to settlement. Alert when expected profit ≥ 3¢.

| Market | Weeks test | Months test | Proven |
|---|---|---|---|
| DOGE | setups 6,108, target reached normally 57% | setups 32,942, target reached normally 56% | — |
| XRP | setups 6,026, target reached normally 55% | setups 32,494, target reached normally 56% | — |
| ETH | setups 5,833, target reached normally 54% | setups 33,680, target reached normally 57% | — |
| BTC | setups 6,153, target reached normally 57% | setups 34,507, target reached normally 57% | — |
| SOL | setups 6,185, target reached normally 57% | setups 33,210, target reached normally 56% | — |
| NEAR | setups 6,295, target reached normally 58% | setups 32,926, target reached normally 56% | — |
| HYPE | setups 6,118, target reached normally 58% | setups 33,003, target reached normally 57% | — |
| BNB | setups 5,814, target reached normally 56% | setups 32,931, target reached normally 56% | — |
| ZEC | setups 5,930, target reached normally 55% | setups 31,478, target reached normally 56% | — |
