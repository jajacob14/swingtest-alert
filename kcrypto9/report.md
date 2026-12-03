# Kalshi crypto 15-min model report
Trained 2026-12-03 01:34 ET

Model = Kalshi's own price + what it misses (quote changes, spread, volume, order flow, big-money flow, time left, session, market).
**Weeks** = trained on the older 70% of the last 3 weeks, tested on the newest 30%. **Months** = trained on the 3 weeks, tested on older months it never saw. Edge bets buy at the ask + fee when the model beats it by 4+ pts (≤70¢), held to settlement.
Order-flow coverage: 0% of rows · commodity whale events on file: 213213

| Market | Weeks test | Months test | Proven |
|---|---|---|---|
| DOGE | 598 windows · right 72% vs Kalshi 72% · logloss 0.5283 vs 0.5286 · edge bets 27: won 48%, ROI -13% | 2000 windows · right 76% vs Kalshi 76% · logloss 0.48 vs 0.4812 · edge bets 2: won 100%, ROI +82% | — |
| XRP | 598 windows · right 72% vs Kalshi 72% · logloss 0.5283 vs 0.5263 · edge bets 18: won 39%, ROI -28% | 2001 windows · right 76% vs Kalshi 76% · logloss 0.4936 vs 0.4935 | — |
| ETH | 598 windows · right 74% vs Kalshi 74% · logloss 0.5041 vs 0.5038 · edge bets 26: won 50%, ROI -8% | 2004 windows · right 76% vs Kalshi 76% · logloss 0.4986 vs 0.4975 · edge bets 1: won 100%, ROI +61% | — |
| BTC | 598 windows · right 72% vs Kalshi 72% · logloss 0.5292 vs 0.5261 · edge bets 67: won 52%, ROI -4% | 2004 windows · right 74% vs Kalshi 74% · logloss 0.5141 vs 0.5151 · edge bets 15: won 67%, ROI +10% | — |
| SOL | 597 windows · right 74% vs Kalshi 73% · logloss 0.5225 vs 0.5235 · edge bets 20: won 75%, ROI +29% | 2005 windows · right 76% vs Kalshi 76% · logloss 0.4951 vs 0.4953 | — |
| NEAR | 598 windows · right 75% vs Kalshi 75% · logloss 0.4971 vs 0.4972 · edge bets 25: won 56%, ROI -3% | 2002 windows · right 75% vs Kalshi 75% · logloss 0.4999 vs 0.5014 · edge bets 1: won 100%, ROI +67% | — |
| HYPE | 597 windows · right 74% vs Kalshi 74% · logloss 0.5201 vs 0.5202 · edge bets 20: won 45%, ROI -19% | 2001 windows · right 75% vs Kalshi 75% · logloss 0.5031 vs 0.5044 | — |
| BNB | 598 windows · right 75% vs Kalshi 75% · logloss 0.503 vs 0.5011 · edge bets 29: won 59%, ROI +6% | 1999 windows · right 75% vs Kalshi 75% · logloss 0.4934 vs 0.4947 · edge bets 10: won 70%, ROI +31% | — |
| ZEC | 597 windows · right 76% vs Kalshi 76% · logloss 0.495 vs 0.4937 · edge bets 10: won 40%, ROI -35% | 1848 windows · right 75% vs Kalshi 75% · logloss 0.5053 vs 0.5057 | — |

**All weeks:** 5379 windows · right 74% vs Kalshi 74% · logloss 0.5142 vs 0.5134 · edge bets 242: won 52%, ROI -5%

**All months:** 17864 windows · right 75% vs Kalshi 75% · logloss 0.4981 vs 0.4987 · edge bets 29: won 72%, ROI +25%

| Month | Result |
|---|---|
| 2026-09 | 822 windows · right 76% vs Kalshi 76% · logloss 0.4791 vs 0.4813 · edge bets 1: won 100%, ROI +61% |
| 2026-10 | 8744 windows · right 76% vs Kalshi 75% · logloss 0.4948 vs 0.4954 · edge bets 13: won 69%, ROI +20% |
| 2026-11 | 8298 windows · right 75% vs Kalshi 75% · logloss 0.5035 vs 0.504 · edge bets 15: won 73%, ROI +27% |

Strongest signals: `sgap` +0.065, `tleft` -0.044, `s_US` -0.033, `kvol` -0.028, `dmid5` +0.028

## Cheap-spike alerts
Contracts at 20¢ or less, 2-13 min left. Buy at the ask + fee, sell at 2x (at least +10¢) if the bid gets there before the close, otherwise hold to settlement. Alert when expected profit ≥ 3¢ per contract.

| Market | Weeks test | Months test | Proven |
|---|---|---|---|
| DOGE | setups 2,298, target reached normally 23% | setups 9,000, target reached normally 21% | — |
| XRP | setups 2,333, target reached normally 22% | setups 8,825, target reached normally 22% | — |
| ETH | setups 2,276, target reached normally 22% | setups 8,299, target reached normally 23% | — |
| BTC | setups 2,288, target reached normally 22% | setups 8,099, target reached normally 22% | — |
| SOL | setups 2,325, target reached normally 24% | setups 8,599, target reached normally 22% | — |
| NEAR | setups 2,475, target reached normally 24% | setups 8,529, target reached normally 22% | — |
| HYPE | setups 2,280, target reached normally 21% | setups 8,553, target reached normally 24% | — |
| BNB | setups 2,389, target reached normally 22% | setups 8,298, target reached normally 21% | — |
| ZEC | setups 2,434, target reached normally 22% | setups 8,007, target reached normally 21% | — |

**All weeks:** setups 21,098, target reached normally 22%

**All months:** setups 76,209, target reached normally 22%

## Wave alerts (buy near the low, cash out before the close)
Either side at 12-60¢ with 4-13 min left. Buy at the ask + fee, sell when the bid is 12¢ higher, otherwise hold to settlement. Alert when expected profit ≥ 3¢.

| Market | Weeks test | Months test | Proven |
|---|---|---|---|
| DOGE | setups 6,022, target reached normally 57% | setups 18,716, target reached normally 55% | — |
| XRP | setups 5,903, target reached normally 59% | setups 18,822, target reached normally 55% | — |
| ETH | setups 5,978, target reached normally 56% | setups 19,474, target reached normally 56% | — |
| BTC | setups 6,297, target reached normally 59% | setups 20,070, target reached normally 56% | — |
| SOL | setups 5,967, target reached normally 57% | setups 19,031, target reached normally 56% | — |
| NEAR | setups 5,813, target reached normally 58% | setups 19,017, target reached normally 56% | — |
| HYPE | setups 6,022, target reached normally 57% | setups 18,871, target reached normally 56% | — |
| BNB | setups 5,967, target reached normally 57% | setups 18,953, target reached normally 55% | — |
| ZEC | setups 5,757, target reached normally 57% | setups 17,382, target reached normally 56% | — |
