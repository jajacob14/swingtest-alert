# Kalshi crypto 15-min model report
Trained 2026-12-01 05:59 ET

Model = Kalshi's own price + what it misses (quote changes, spread, volume, order flow, big-money flow, time left, session, market).
**Weeks** = trained on the older 70% of the last 3 weeks, tested on the newest 30%. **Months** = trained on the 3 weeks, tested on older months it never saw. Edge bets buy at the ask + fee when the model beats it by 4+ pts (≤70¢), held to settlement.
Order-flow coverage: 0% of rows · commodity whale events on file: 514614

| Market | Weeks test | Months test | Proven |
|---|---|---|---|
| DOGE | 598 windows · right 73% vs Kalshi 73% · logloss 0.5194 vs 0.5206 · edge bets 16: won 31%, ROI -42% | 4024 windows · right 76% vs Kalshi 76% · logloss 0.4792 vs 0.4805 · edge bets 1: won 100%, ROI +89% | — |
| XRP | 597 windows · right 72% vs Kalshi 72% · logloss 0.5233 vs 0.5209 · edge bets 14: won 36%, ROI -32% | 4022 windows · right 76% vs Kalshi 76% · logloss 0.4895 vs 0.4898 · edge bets 1: won 100%, ROI +41% | — |
| ETH | 597 windows · right 74% vs Kalshi 74% · logloss 0.5084 vs 0.5073 · edge bets 13: won 46%, ROI -14% | 4024 windows · right 76% vs Kalshi 76% · logloss 0.4837 vs 0.4833 · edge bets 2: won 50%, ROI -29% | — |
| BTC | 598 windows · right 72% vs Kalshi 73% · logloss 0.5271 vs 0.5241 · edge bets 52: won 38%, ROI -31% | 4028 windows · right 75% vs Kalshi 74% · logloss 0.5049 vs 0.5051 · edge bets 11: won 46%, ROI -23% | — |
| SOL | 598 windows · right 73% vs Kalshi 73% · logloss 0.5262 vs 0.5262 · edge bets 20: won 65%, ROI +14% | 4025 windows · right 76% vs Kalshi 76% · logloss 0.4918 vs 0.492 | — |

**All weeks:** 2988 windows · right 73% vs Kalshi 73% · logloss 0.5209 vs 0.5198 · edge bets 115: won 43%, ROI -22%

**All months:** 20123 windows · right 76% vs Kalshi 76% · logloss 0.4899 vs 0.4902 · edge bets 15: won 53%, ROI -12%

| Month | Result |
|---|---|
| 2026-08 | 1351 windows · right 77% vs Kalshi 78% · logloss 0.468 vs 0.4676 |
| 2026-09 | 4743 windows · right 77% vs Kalshi 77% · logloss 0.4717 vs 0.4719 · edge bets 4: won 75%, ROI +13% |
| 2026-10 | 9530 windows · right 75% vs Kalshi 75% · logloss 0.4965 vs 0.4969 · edge bets 7: won 57%, ROI +4% |
| 2026-11 | 4499 windows · right 75% vs Kalshi 75% · logloss 0.5023 vs 0.503 · edge bets 4: won 25%, ROI -62% |

Strongest signals: `sgap` +0.054, `dmid5` +0.046, `s_US` -0.033, `s_EU` +0.026, `tleft` -0.023

## Cheap-spike alerts
Contracts at 20¢ or less, 2-13 min left. Buy at the ask + fee, sell at 2x (at least +10¢) if the bid gets there before the close, otherwise hold to settlement. Alert when expected profit ≥ 3¢ per contract.

| Market | Weeks test | Months test | Proven |
|---|---|---|---|
| DOGE | setups 2,343, target reached normally 23% | setups 17,443, target reached normally 20% | — |
| XRP | setups 2,478, target reached normally 24% | setups 17,423, target reached normally 21% | — |
| ETH | setups 2,262, target reached normally 22% | setups 16,943, target reached normally 20% | — |
| BTC | setups 2,293, target reached normally 22% | setups 16,213, target reached normally 20% | — |
| SOL | setups 2,435, target reached normally 24% | setups 17,188, target reached normally 21% | — |

**All weeks:** setups 11,811, target reached normally 23%

**All months:** setups 85,210, target reached normally 21%

## Wave alerts (buy near the low, cash out before the close)
Either side at 12-60¢ with 4-13 min left. Buy at the ask + fee, sell when the bid is 12¢ higher, otherwise hold to settlement. Alert when expected profit ≥ 3¢.

| Market | Weeks test | Months test | Proven |
|---|---|---|---|
| DOGE | setups 6,104, target reached normally 58% | setups 38,291, target reached normally 55% | — |
| XRP | setups 5,824, target reached normally 59% | setups 38,545, target reached normally 56% | — |
| ETH | setups 6,035, target reached normally 57% | setups 38,941, target reached normally 55% | — |
| BTC | setups 6,285, target reached normally 58% | setups 41,303, target reached normally 56% | — |
| SOL | setups 5,926, target reached normally 57% | setups 38,375, target reached normally 56% | — |
