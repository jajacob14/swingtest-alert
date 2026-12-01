# Kalshi crypto 15-min model report
Trained 2026-12-01 17:29 ET

Model = Kalshi's own price + what it misses (quote changes, spread, volume, order flow, big-money flow, time left, session, market).
**Weeks** = trained on the older 70% of the last 3 weeks, tested on the newest 30%. **Months** = trained on the 3 weeks, tested on older months it never saw. Edge bets buy at the ask + fee when the model beats it by 4+ pts (≤70¢), held to settlement.
Order-flow coverage: 0% of rows · commodity whale events on file: 527143

| Market | Weeks test | Months test | Proven |
|---|---|---|---|
| DOGE | 598 windows · right 73% vs Kalshi 73% · logloss 0.5145 vs 0.515 · edge bets 18: won 39%, ROI -29% | 4054 windows · right 76% vs Kalshi 76% · logloss 0.4797 vs 0.4806 | — |
| XRP | 598 windows · right 72% vs Kalshi 72% · logloss 0.5212 vs 0.5187 · edge bets 14: won 29%, ROI -44% | 4053 windows · right 76% vs Kalshi 76% · logloss 0.4902 vs 0.4905 · edge bets 1: won 100%, ROI +41% | — |
| ETH | 597 windows · right 74% vs Kalshi 74% · logloss 0.5039 vs 0.5012 · edge bets 17: won 24%, ROI -57% | 4054 windows · right 76% vs Kalshi 76% · logloss 0.484 vs 0.4837 | — |
| BTC | 597 windows · right 72% vs Kalshi 73% · logloss 0.5299 vs 0.5262 · edge bets 60: won 43%, ROI -22% | 4059 windows · right 75% vs Kalshi 74% · logloss 0.5056 vs 0.5056 · edge bets 12: won 58%, ROI -5% | — |
| SOL | 598 windows · right 73% vs Kalshi 73% · logloss 0.5279 vs 0.5274 · edge bets 16: won 75%, ROI +33% | 4057 windows · right 76% vs Kalshi 76% · logloss 0.4924 vs 0.4926 | — |

**All weeks:** 2988 windows · right 73% vs Kalshi 73% · logloss 0.5195 vs 0.5177 · edge bets 125: won 42%, ROI -23%

**All months:** 20277 windows · right 76% vs Kalshi 76% · logloss 0.4904 vs 0.4907 · edge bets 13: won 62%, ROI -1%

| Month | Result |
|---|---|
| 2026-08 | 1275 windows · right 77% vs Kalshi 77% · logloss 0.4705 vs 0.4702 |
| 2026-09 | 4743 windows · right 77% vs Kalshi 77% · logloss 0.4719 vs 0.4719 · edge bets 3: won 100%, ROI +54% |
| 2026-10 | 9530 windows · right 75% vs Kalshi 75% · logloss 0.4966 vs 0.4969 · edge bets 4: won 50%, ROI -10% |
| 2026-11 | 4729 windows · right 75% vs Kalshi 75% · logloss 0.5027 vs 0.5033 · edge bets 6: won 50%, ROI -23% |

Strongest signals: `sgap` +0.050, `dmid5` +0.038, `s_US` -0.030, `tleft` -0.026, `s_EU` +0.021

## Cheap-spike alerts
Contracts at 20¢ or less, 2-13 min left. Buy at the ask + fee, sell at 2x (at least +10¢) if the bid gets there before the close, otherwise hold to settlement. Alert when expected profit ≥ 3¢ per contract.

| Market | Weeks test | Months test | Proven |
|---|---|---|---|
| DOGE | setups 2,306, target reached normally 22% | setups 17,624, target reached normally 20% | — |
| XRP | setups 2,448, target reached normally 23% | setups 17,553, target reached normally 21% | — |
| ETH | setups 2,260, target reached normally 21% | setups 17,092, target reached normally 21% | — |
| BTC | setups 2,280, target reached normally 22% | setups 16,358, target reached normally 20% | — |
| SOL | setups 2,387, target reached normally 23% | setups 17,340, target reached normally 21% | — |

**All weeks:** setups 11,681, target reached normally 22%

**All months:** setups 85,967, target reached normally 21%

## Wave alerts (buy near the low, cash out before the close)
Either side at 12-60¢ with 4-13 min left. Buy at the ask + fee, sell when the bid is 12¢ higher, otherwise hold to settlement. Alert when expected profit ≥ 3¢.

| Market | Weeks test | Months test | Proven |
|---|---|---|---|
| DOGE | setups 6,062, target reached normally 58% | setups 38,524, target reached normally 55% | — |
| XRP | setups 5,823, target reached normally 59% | setups 38,865, target reached normally 56% | — |
| ETH | setups 6,024, target reached normally 56% | setups 39,196, target reached normally 55% | — |
| BTC | setups 6,306, target reached normally 58% | setups 41,543, target reached normally 56% | — |
| SOL | setups 5,938, target reached normally 57% | setups 38,660, target reached normally 56% | — |
