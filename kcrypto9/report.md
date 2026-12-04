# Kalshi crypto 15-min model report
Trained 2026-12-04 07:51 ET

Model = Kalshi's own price + what it misses (quote changes, spread, volume, order flow, big-money flow, time left, session, market).
**Weeks** = trained on the older 70% of the last 3 weeks, tested on the newest 30%. **Months** = trained on the 3 weeks, tested on older months it never saw. Edge bets buy at the ask + fee when the model beats it by 4+ pts (≤70¢), held to settlement.
Order-flow coverage: 0% of rows · commodity whale events on file: 244738

| Market | Weeks test | Months test | Proven |
|---|---|---|---|
| DOGE | 598 windows · right 72% vs Kalshi 72% · logloss 0.5381 vs 0.5367 · edge bets 13: won 62%, ROI +6% | 2113 windows · right 76% vs Kalshi 76% · logloss 0.4844 vs 0.485 | — |
| XRP | 598 windows · right 72% vs Kalshi 72% · logloss 0.5224 vs 0.5201 · edge bets 12: won 42%, ROI -19% | 2114 windows · right 76% vs Kalshi 76% · logloss 0.493 vs 0.493 | — |
| ETH | 598 windows · right 75% vs Kalshi 75% · logloss 0.4955 vs 0.4945 · edge bets 24: won 42%, ROI -23% | 2117 windows · right 76% vs Kalshi 76% · logloss 0.4981 vs 0.4968 | — |
| BTC | 598 windows · right 72% vs Kalshi 72% · logloss 0.5225 vs 0.5215 · edge bets 36: won 61%, ROI +11% | 2117 windows · right 74% vs Kalshi 74% · logloss 0.5139 vs 0.5142 · edge bets 8: won 75%, ROI +20% | — |
| SOL | 597 windows · right 75% vs Kalshi 75% · logloss 0.5094 vs 0.5093 · edge bets 14: won 64%, ROI +15% | 2118 windows · right 76% vs Kalshi 76% · logloss 0.4937 vs 0.494 | — |
| NEAR | 597 windows · right 74% vs Kalshi 74% · logloss 0.5058 vs 0.5058 · edge bets 17: won 53%, ROI -6% | 2115 windows · right 75% vs Kalshi 75% · logloss 0.5008 vs 0.5019 | — |
| HYPE | 598 windows · right 73% vs Kalshi 73% · logloss 0.5284 vs 0.5274 · edge bets 18: won 33%, ROI -39% | 2114 windows · right 75% vs Kalshi 75% · logloss 0.5047 vs 0.5055 | — |
| BNB | 597 windows · right 75% vs Kalshi 75% · logloss 0.4965 vs 0.494 · edge bets 21: won 48%, ROI -7% | 2112 windows · right 75% vs Kalshi 75% · logloss 0.4963 vs 0.4974 · edge bets 8: won 62%, ROI +17% | — |
| ZEC | 598 windows · right 75% vs Kalshi 76% · logloss 0.4923 vs 0.4899 · edge bets 9: won 44%, ROI -24% | 1961 windows · right 75% vs Kalshi 75% · logloss 0.5077 vs 0.5074 | — |

**All weeks:** 5379 windows · right 74% vs Kalshi 74% · logloss 0.5124 vs 0.5111 · edge bets 164: won 51%, ROI -8%

**All months:** 18881 windows · right 75% vs Kalshi 75% · logloss 0.4992 vs 0.4995 · edge bets 16: won 69%, ROI +18%

| Month | Result |
|---|---|
| 2026-09 | 822 windows · right 76% vs Kalshi 76% · logloss 0.4791 vs 0.4813 |
| 2026-10 | 8744 windows · right 76% vs Kalshi 75% · logloss 0.495 vs 0.4954 · edge bets 9: won 56%, ROI -7% |
| 2026-11 | 9315 windows · right 75% vs Kalshi 75% · logloss 0.5049 vs 0.5049 · edge bets 7: won 86%, ROI +54% |

Strongest signals: `sgap` +0.054, `tleft` -0.044, `vcum` -0.027, `kvol` -0.026, `s_US` -0.023

## Cheap-spike alerts
Contracts at 20¢ or less, 2-13 min left. Buy at the ask + fee, sell at 2x (at least +10¢) if the bid gets there before the close, otherwise hold to settlement. Alert when expected profit ≥ 3¢ per contract.

| Market | Weeks test | Months test | Proven |
|---|---|---|---|
| DOGE | setups 2,297, target reached normally 24% | setups 9,458, target reached normally 22% | — |
| XRP | setups 2,304, target reached normally 22% | setups 9,337, target reached normally 22% | — |
| ETH | setups 2,257, target reached normally 22% | setups 8,737, target reached normally 23% | — |
| BTC | setups 2,301, target reached normally 22% | setups 8,549, target reached normally 22% | — |
| SOL | setups 2,302, target reached normally 23% | setups 9,096, target reached normally 22% | — |
| NEAR | setups 2,372, target reached normally 24% | setups 8,988, target reached normally 21% | — |
| HYPE | setups 2,241, target reached normally 21% | setups 9,025, target reached normally 24% | — |
| BNB | setups 2,380, target reached normally 23% | setups 8,784, target reached normally 21% | — |
| ZEC | setups 2,444, target reached normally 22% | setups 8,487, target reached normally 22% | — |

**All weeks:** setups 20,898, target reached normally 22%

**All months:** setups 80,461, target reached normally 22%

## Wave alerts (buy near the low, cash out before the close)
Either side at 12-60¢ with 4-13 min left. Buy at the ask + fee, sell when the bid is 12¢ higher, otherwise hold to settlement. Alert when expected profit ≥ 3¢.

| Market | Weeks test | Months test | Proven |
|---|---|---|---|
| DOGE | setups 6,004, target reached normally 58% | setups 19,791, target reached normally 55% | — |
| XRP | setups 5,895, target reached normally 59% | setups 19,849, target reached normally 55% | — |
| ETH | setups 5,929, target reached normally 56% | setups 20,567, target reached normally 56% | — |
| BTC | setups 6,173, target reached normally 58% | setups 21,156, target reached normally 56% | — |
| SOL | setups 5,895, target reached normally 56% | setups 20,109, target reached normally 56% | — |
| NEAR | setups 5,826, target reached normally 59% | setups 20,132, target reached normally 56% | — |
| HYPE | setups 5,968, target reached normally 58% | setups 19,913, target reached normally 56% | — |
| BNB | setups 5,864, target reached normally 57% | setups 19,994, target reached normally 55% | — |
| ZEC | setups 5,738, target reached normally 56% | setups 18,449, target reached normally 56% | — |
