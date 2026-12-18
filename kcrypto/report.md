# Kalshi crypto 15-min model report
Trained 2026-12-18 15:35 ET

Model = Kalshi's own price + what it misses (quote changes, spread, volume, order flow, big-money flow, time left, session, market).
**Weeks** = trained on the older 70% of the last 3 weeks, tested on the newest 30%. **Months** = trained on the 3 weeks, tested on older months it never saw. Edge bets buy at the ask + fee when the model beats it by 4+ pts (≤70¢), held to settlement.
Order-flow coverage: 0% of rows · commodity whale events on file: 955496

| Market | Weeks test | Months test | Proven |
|---|---|---|---|
| DOGE | 598 windows · right 73% vs Kalshi 74% · logloss 0.532 vs 0.532 · edge bets 16: won 25%, ROI -53% | 5119 windows · right 75% vs Kalshi 76% · logloss 0.4959 vs 0.4938 · edge bets 3: won 33%, ROI -36% | — |
| XRP | 597 windows · right 78% vs Kalshi 77% · logloss 0.4728 vs 0.4732 · edge bets 9: won 33%, ROI -38% | 5120 windows · right 75% vs Kalshi 75% · logloss 0.4975 vs 0.497 · edge bets 2: won 50%, ROI -2% | — |
| ETH | 597 windows · right 76% vs Kalshi 76% · logloss 0.4941 vs 0.4928 · edge bets 69: won 46%, ROI -13% | 5119 windows · right 75% vs Kalshi 76% · logloss 0.4964 vs 0.4961 · edge bets 1: won 100%, ROI +79% | — |
| BTC | 598 windows · right 76% vs Kalshi 75% · logloss 0.498 vs 0.4963 · edge bets 12: won 67%, ROI +5% | 5123 windows · right 74% vs Kalshi 74% · logloss 0.511 vs 0.509 · edge bets 4: won 25%, ROI -56% | — |
| SOL | 598 windows · right 75% vs Kalshi 75% · logloss 0.4983 vs 0.4978 · edge bets 4: won 100%, ROI +79% | 5121 windows · right 75% vs Kalshi 75% · logloss 0.497 vs 0.4956 · edge bets 3: won 33%, ROI -37% | — |

**All weeks:** 2988 windows · right 76% vs Kalshi 76% · logloss 0.4991 vs 0.4985 · edge bets 110: won 46%, ROI -15%

**All months:** 25602 windows · right 75% vs Kalshi 75% · logloss 0.4996 vs 0.4983 · edge bets 13: won 38%, ROI -29%

| Month | Result |
|---|---|
| 2026-09 | 3338 windows · right 78% vs Kalshi 78% · logloss 0.4659 vs 0.4654 · edge bets 7: won 43%, ROI -22% |
| 2026-10 | 9530 windows · right 75% vs Kalshi 75% · logloss 0.4976 vs 0.4969 · edge bets 2: won 50%, ROI -9% |
| 2026-11 | 12734 windows · right 74% vs Kalshi 75% · logloss 0.5101 vs 0.5083 · edge bets 4: won 25%, ROI -52% |

Strongest signals: `s_ASIA` +0.025, `ext` +0.024, `s_US` -0.020, `dmid5` +0.017, `svz` -0.016

## Cheap-spike alerts
Contracts at 20¢ or less, 2-13 min left. Buy at the ask + fee, sell at 2x (at least +10¢) if the bid gets there before the close, otherwise hold to settlement. Alert when expected profit ≥ 3¢ per contract.

| Market | Weeks test | Months test | Proven |
|---|---|---|---|
| DOGE | setups 2,229, target reached normally 24% | setups 21,878, target reached normally 22% | — |
| XRP | setups 2,291, target reached normally 21% | setups 22,021, target reached normally 22% | — |
| ETH | setups 2,376, target reached normally 21% | setups 21,218, target reached normally 22% | — |
| BTC | setups 2,218, target reached normally 19% | setups 20,542, target reached normally 21% | — |
| SOL | setups 2,224, target reached normally 20% | setups 21,572, target reached normally 22% | — |

**All weeks:** setups 11,338, target reached normally 21%

**All months:** setups 107,231, target reached normally 22%

## Wave alerts (buy near the low, cash out before the close)
Either side at 12-60¢ with 4-13 min left. Buy at the ask + fee, sell when the bid is 12¢ higher, otherwise hold to settlement. Alert when expected profit ≥ 3¢.

| Market | Weeks test | Months test | Proven |
|---|---|---|---|
| DOGE | setups 6,111, target reached normally 57% | setups 48,937, target reached normally 56% | — |
| XRP | setups 6,016, target reached normally 55% | setups 48,499, target reached normally 56% | — |
| ETH | setups 5,833, target reached normally 54% | setups 49,586, target reached normally 56% | — |
| BTC | setups 6,131, target reached normally 56% | setups 51,856, target reached normally 56% | — |
| SOL | setups 6,182, target reached normally 57% | setups 49,094, target reached normally 56% | — |
