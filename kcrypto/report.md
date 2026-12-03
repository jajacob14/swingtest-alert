# Kalshi crypto 15-min model report
Trained 2026-12-03 07:21 ET

Model = Kalshi's own price + what it misses (quote changes, spread, volume, order flow, big-money flow, time left, session, market).
**Weeks** = trained on the older 70% of the last 3 weeks, tested on the newest 30%. **Months** = trained on the 3 weeks, tested on older months it never saw. Edge bets buy at the ask + fee when the model beats it by 4+ pts (≤70¢), held to settlement.
Order-flow coverage: 0% of rows · commodity whale events on file: 564080

| Market | Weeks test | Months test | Proven |
|---|---|---|---|
| DOGE | 598 windows · right 72% vs Kalshi 72% · logloss 0.5285 vs 0.5294 · edge bets 1: won 100%, ROI +89% | 4148 windows · right 76% vs Kalshi 76% · logloss 0.4813 vs 0.4818 · edge bets 1: won 0%, ROI -100% | — |
| XRP | 598 windows · right 72% vs Kalshi 72% · logloss 0.53 vs 0.5279 · edge bets 3: won 33%, ROI -33% | 4146 windows · right 76% vs Kalshi 76% · logloss 0.4896 vs 0.4902 | — |
| ETH | 597 windows · right 74% vs Kalshi 74% · logloss 0.5046 vs 0.503 · edge bets 9: won 22%, ROI -55% | 4148 windows · right 76% vs Kalshi 76% · logloss 0.4875 vs 0.4865 · edge bets 6: won 50%, ROI -15% | — |
| BTC | 598 windows · right 72% vs Kalshi 72% · logloss 0.5272 vs 0.525 · edge bets 17: won 59%, ROI -0% | 4152 windows · right 74% vs Kalshi 74% · logloss 0.5059 vs 0.5056 · edge bets 5: won 40%, ROI -39% | — |
| SOL | 597 windows · right 73% vs Kalshi 73% · logloss 0.5249 vs 0.525 · edge bets 7: won 86%, ROI +51% | 4150 windows · right 76% vs Kalshi 76% · logloss 0.4921 vs 0.4917 | — |

**All weeks:** 2988 windows · right 72% vs Kalshi 73% · logloss 0.5231 vs 0.5221 · edge bets 37: won 54%, ROI -2%

**All months:** 20744 windows · right 76% vs Kalshi 76% · logloss 0.4914 vs 0.4912 · edge bets 12: won 42%, ROI -32%

| Month | Result |
|---|---|
| 2026-08 | 1022 windows · right 77% vs Kalshi 77% · logloss 0.4744 vs 0.4736 |
| 2026-09 | 4743 windows · right 77% vs Kalshi 77% · logloss 0.4721 vs 0.4719 · edge bets 3: won 0%, ROI -100% |
| 2026-10 | 9530 windows · right 75% vs Kalshi 75% · logloss 0.497 vs 0.4969 · edge bets 8: won 50%, ROI -19% |
| 2026-11 | 5449 windows · right 75% vs Kalshi 75% · logloss 0.5021 vs 0.5021 · edge bets 1: won 100%, ROI +52% |

Strongest signals: `sgap` +0.054, `dmid5` +0.037, `tleft` -0.030, `kvol` -0.024, `s_US` -0.023

## Cheap-spike alerts
Contracts at 20¢ or less, 2-13 min left. Buy at the ask + fee, sell at 2x (at least +10¢) if the bid gets there before the close, otherwise hold to settlement. Alert when expected profit ≥ 3¢ per contract.

| Market | Weeks test | Months test | Proven |
|---|---|---|---|
| DOGE | setups 2,288, target reached normally 22% | setups 18,061, target reached normally 20% | — |
| XRP | setups 2,322, target reached normally 22% | setups 17,954, target reached normally 21% | — |
| ETH | setups 2,262, target reached normally 22% | setups 17,446, target reached normally 21% | — |
| BTC | setups 2,277, target reached normally 22% | setups 16,743, target reached normally 20% | — |
| SOL | setups 2,319, target reached normally 23% | setups 17,738, target reached normally 21% | — |

**All weeks:** setups 11,468, target reached normally 22%

**All months:** setups 87,942, target reached normally 21%

## Wave alerts (buy near the low, cash out before the close)
Either side at 12-60¢ with 4-13 min left. Buy at the ask + fee, sell when the bid is 12¢ higher, otherwise hold to settlement. Alert when expected profit ≥ 3¢.

| Market | Weeks test | Months test | Proven |
|---|---|---|---|
| DOGE | setups 6,027, target reached normally 57% | setups 39,360, target reached normally 55% | — |
| XRP | setups 5,922, target reached normally 58% | setups 39,717, target reached normally 56% | — |
| ETH | setups 5,985, target reached normally 56% | setups 40,138, target reached normally 55% | — |
| BTC | setups 6,294, target reached normally 59% | setups 42,467, target reached normally 56% | — |
| SOL | setups 5,946, target reached normally 57% | setups 39,554, target reached normally 56% | — |
