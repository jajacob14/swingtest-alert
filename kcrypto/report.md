# Kalshi crypto 15-min model report
Trained 2026-12-10 00:36 ET

Model = Kalshi's own price + what it misses (quote changes, spread, volume, order flow, big-money flow, time left, session, market).
**Weeks** = trained on the older 70% of the last 3 weeks, tested on the newest 30%. **Months** = trained on the 3 weeks, tested on older months it never saw. Edge bets buy at the ask + fee when the model beats it by 4+ pts (≤70¢), held to settlement.
Order-flow coverage: 0% of rows · commodity whale events on file: 743308

| Market | Weeks test | Months test | Proven |
|---|---|---|---|
| DOGE | 598 windows · right 73% vs Kalshi 73% · logloss 0.521 vs 0.5211 | 4580 windows · right 76% vs Kalshi 76% · logloss 0.4891 vs 0.4881 | — |
| XRP | 598 windows · right 71% vs Kalshi 71% · logloss 0.5381 vs 0.5382 · edge bets 1: won 100%, ROI +72% | 4581 windows · right 76% vs Kalshi 76% · logloss 0.4939 vs 0.4939 | — |
| ETH | 598 windows · right 76% vs Kalshi 76% · logloss 0.4916 vs 0.4905 | 4580 windows · right 76% vs Kalshi 76% · logloss 0.4887 vs 0.4888 | — |
| BTC | 597 windows · right 73% vs Kalshi 73% · logloss 0.5216 vs 0.5211 · edge bets 1: won 100%, ROI +117% | 4585 windows · right 74% vs Kalshi 74% · logloss 0.5058 vs 0.5051 | — |
| SOL | 597 windows · right 73% vs Kalshi 73% · logloss 0.5282 vs 0.5281 · edge bets 1: won 0%, ROI -100% | 4583 windows · right 76% vs Kalshi 76% · logloss 0.4955 vs 0.495 | — |

**All weeks:** 2988 windows · right 73% vs Kalshi 73% · logloss 0.5201 vs 0.5198 · edge bets 3: won 67%, ROI +29%

**All months:** 22909 windows · right 76% vs Kalshi 76% · logloss 0.4947 vs 0.4942

| Month | Result |
|---|---|
| 2026-09 | 4705 windows · right 77% vs Kalshi 77% · logloss 0.4714 vs 0.4708 |
| 2026-10 | 9530 windows · right 75% vs Kalshi 75% · logloss 0.4972 vs 0.4969 |
| 2026-11 | 8674 windows · right 75% vs Kalshi 75% · logloss 0.5049 vs 0.5045 |

Strongest signals: `dmid5` +0.033, `s_US` -0.025, `tleft` -0.024, `s_ASIA` +0.021, `ext` +0.021

## Cheap-spike alerts
Contracts at 20¢ or less, 2-13 min left. Buy at the ask + fee, sell at 2x (at least +10¢) if the bid gets there before the close, otherwise hold to settlement. Alert when expected profit ≥ 3¢ per contract.

| Market | Weeks test | Months test | Proven |
|---|---|---|---|
| DOGE | setups 2,232, target reached normally 20% | setups 19,911, target reached normally 21% | — |
| XRP | setups 2,125, target reached normally 21% | setups 19,799, target reached normally 22% | — |
| ETH | setups 2,199, target reached normally 20% | setups 19,191, target reached normally 22% | — |
| BTC | setups 2,162, target reached normally 20% | setups 18,518, target reached normally 20% | — |
| SOL | setups 2,157, target reached normally 21% | setups 19,567, target reached normally 22% | — |

**All weeks:** setups 10,875, target reached normally 20%

**All months:** setups 96,986, target reached normally 21%

## Wave alerts (buy near the low, cash out before the close)
Either side at 12-60¢ with 4-13 min left. Buy at the ask + fee, sell when the bid is 12¢ higher, otherwise hold to settlement. Alert when expected profit ≥ 3¢.

| Market | Weeks test | Months test | Proven |
|---|---|---|---|
| DOGE | setups 6,098, target reached normally 57% | setups 43,291, target reached normally 56% | — |
| XRP | setups 6,060, target reached normally 58% | setups 43,544, target reached normally 56% | — |
| ETH | setups 5,942, target reached normally 55% | setups 44,067, target reached normally 55% | — |
| BTC | setups 6,160, target reached normally 56% | setups 46,525, target reached normally 56% | — |
| SOL | setups 6,074, target reached normally 57% | setups 43,683, target reached normally 56% | — |
