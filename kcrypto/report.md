# Kalshi crypto 15-min model report
Trained 2026-12-04 17:49 ET

Model = Kalshi's own price + what it misses (quote changes, spread, volume, order flow, big-money flow, time left, session, market).
**Weeks** = trained on the older 70% of the last 3 weeks, tested on the newest 30%. **Months** = trained on the 3 weeks, tested on older months it never saw. Edge bets buy at the ask + fee when the model beats it by 4+ pts (≤70¢), held to settlement.
Order-flow coverage: 0% of rows · commodity whale events on file: 601372

| Market | Weeks test | Months test | Proven |
|---|---|---|---|
| DOGE | 598 windows · right 72% vs Kalshi 72% · logloss 0.531 vs 0.5306 · edge bets 2: won 100%, ROI +92% | 4240 windows · right 76% vs Kalshi 76% · logloss 0.4848 vs 0.4848 · edge bets 2: won 50%, ROI -1% | — |
| XRP | 598 windows · right 73% vs Kalshi 73% · logloss 0.5162 vs 0.5143 · edge bets 4: won 75%, ROI +50% | 4238 windows · right 76% vs Kalshi 76% · logloss 0.4908 vs 0.491 | — |
| ETH | 597 windows · right 76% vs Kalshi 76% · logloss 0.488 vs 0.485 · edge bets 13: won 15%, ROI -70% | 4240 windows · right 76% vs Kalshi 76% · logloss 0.4875 vs 0.4862 · edge bets 20: won 40%, ROI -33% | — |
| BTC | 598 windows · right 73% vs Kalshi 73% · logloss 0.5152 vs 0.5146 · edge bets 4: won 50%, ROI -14% | 4244 windows · right 74% vs Kalshi 74% · logloss 0.5061 vs 0.505 · edge bets 7: won 71%, ROI +16% | — |
| SOL | 597 windows · right 75% vs Kalshi 75% · logloss 0.5096 vs 0.5089 · edge bets 4: won 100%, ROI +75% | 4242 windows · right 76% vs Kalshi 76% · logloss 0.4931 vs 0.4924 | — |

**All weeks:** 2988 windows · right 74% vs Kalshi 74% · logloss 0.5121 vs 0.5108 · edge bets 27: won 48%, ROI -9%

**All months:** 21204 windows · right 76% vs Kalshi 76% · logloss 0.4926 vs 0.4919 · edge bets 29: won 48%, ROI -19%

| Month | Result |
|---|---|
| 2026-08 | 792 windows · right 77% vs Kalshi 77% · logloss 0.4772 vs 0.4748 |
| 2026-09 | 4743 windows · right 77% vs Kalshi 77% · logloss 0.4724 vs 0.4719 · edge bets 8: won 38%, ROI -39% |
| 2026-10 | 9530 windows · right 75% vs Kalshi 75% · logloss 0.4975 vs 0.4969 · edge bets 15: won 60%, ROI +4% |
| 2026-11 | 6139 windows · right 75% vs Kalshi 75% · logloss 0.503 vs 0.5025 · edge bets 6: won 33%, ROI -47% |

Strongest signals: `sgap` +0.038, `tleft` -0.032, `dmid5` +0.031, `svz` -0.031, `kvol` -0.028

## Cheap-spike alerts
Contracts at 20¢ or less, 2-13 min left. Buy at the ask + fee, sell at 2x (at least +10¢) if the bid gets there before the close, otherwise hold to settlement. Alert when expected profit ≥ 3¢ per contract.

| Market | Weeks test | Months test | Proven |
|---|---|---|---|
| DOGE | setups 2,309, target reached normally 23% | setups 18,406, target reached normally 21% | — |
| XRP | setups 2,282, target reached normally 21% | setups 18,367, target reached normally 21% | — |
| ETH | setups 2,262, target reached normally 21% | setups 17,755, target reached normally 21% | — |
| BTC | setups 2,304, target reached normally 21% | setups 17,108, target reached normally 20% | — |
| SOL | setups 2,291, target reached normally 22% | setups 18,100, target reached normally 21% | — |

**All weeks:** setups 11,448, target reached normally 22%

**All months:** setups 89,736, target reached normally 21%

## Wave alerts (buy near the low, cash out before the close)
Either side at 12-60¢ with 4-13 min left. Buy at the ask + fee, sell when the bid is 12¢ higher, otherwise hold to settlement. Alert when expected profit ≥ 3¢.

| Market | Weeks test | Months test | Proven |
|---|---|---|---|
| DOGE | setups 5,977, target reached normally 57% | setups 40,263, target reached normally 56% | — |
| XRP | setups 5,907, target reached normally 58% | setups 40,529, target reached normally 56% | — |
| ETH | setups 5,910, target reached normally 55% | setups 41,069, target reached normally 55% | — |
| BTC | setups 6,127, target reached normally 57% | setups 43,293, target reached normally 56% | — |
| SOL | setups 5,900, target reached normally 56% | setups 40,444, target reached normally 56% | — |
