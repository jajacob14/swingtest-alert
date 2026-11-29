# Kalshi crypto 15-min model report
Trained 2026-11-29 13:20 ET

Model = Kalshi's own price + what it misses (quote changes, spread, volume, order flow, big-money flow, time left, session, market).
**Weeks** = trained on the older 70% of the last 3 weeks, tested on the newest 30%. **Months** = trained on the 3 weeks, tested on older months it never saw. Edge bets buy at the ask + fee when the model beats it by 4+ pts (≤70¢), held to settlement.
Order-flow coverage: 0% of rows · commodity whale events on file: 471416

| Market | Weeks test | Months test | Proven |
|---|---|---|---|
| DOGE | 598 windows · right 73% vs Kalshi 73% · logloss 0.5318 vs 0.5325 · edge bets 18: won 44%, ROI -20% | 3884 windows · right 76% vs Kalshi 76% · logloss 0.4794 vs 0.4806 | — |
| XRP | 597 windows · right 73% vs Kalshi 73% · logloss 0.5238 vs 0.5227 · edge bets 9: won 44%, ROI -24% | 3883 windows · right 76% vs Kalshi 76% · logloss 0.4879 vs 0.4882 | — |
| ETH | 598 windows · right 74% vs Kalshi 74% · logloss 0.5218 vs 0.52 · edge bets 14: won 43%, ROI -20% | 3886 windows · right 76% vs Kalshi 77% · logloss 0.4827 vs 0.482 | — |
| BTC | 597 windows · right 73% vs Kalshi 74% · logloss 0.5259 vs 0.5231 · edge bets 32: won 44%, ROI -23% | 3920 windows · right 74% vs Kalshi 74% · logloss 0.5069 vs 0.5074 · edge bets 4: won 50%, ROI -13% | — |
| SOL | 598 windows · right 75% vs Kalshi 75% · logloss 0.5018 vs 0.5027 · edge bets 15: won 67%, ROI +25% | 3886 windows · right 76% vs Kalshi 76% · logloss 0.4898 vs 0.4902 | — |

**All weeks:** 2988 windows · right 74% vs Kalshi 74% · logloss 0.521 vs 0.5202 · edge bets 88: won 48%, ROI -14%

**All months:** 19459 windows · right 76% vs Kalshi 76% · logloss 0.4895 vs 0.4898 · edge bets 4: won 50%, ROI -13%

| Month | Result |
|---|---|
| 2026-08 | 1496 windows · right 78% vs Kalshi 78% · logloss 0.4647 vs 0.4652 · edge bets 1: won 100%, ROI +82% |
| 2026-09 | 4743 windows · right 77% vs Kalshi 77% · logloss 0.4716 vs 0.4719 |
| 2026-10 | 9530 windows · right 75% vs Kalshi 75% · logloss 0.4967 vs 0.4969 · edge bets 3: won 33%, ROI -43% |
| 2026-11 | 3690 windows · right 75% vs Kalshi 75% · logloss 0.5046 vs 0.5055 |

Strongest signals: `sgap` +0.049, `dmid5` +0.035, `s_EU` +0.030, `s_US` -0.021, `sr1` +0.021

## Cheap-spike alerts
Contracts at 20¢ or less, 2-13 min left. Buy at the ask + fee, sell at 2x (at least +10¢) if the bid gets there before the close, otherwise hold to settlement. Alert when expected profit ≥ 3¢ per contract.

| Market | Weeks test | Months test | Proven |
|---|---|---|---|
| DOGE | setups 2,285, target reached normally 25% | setups 16,786, target reached normally 20% | — |
| XRP | setups 2,472, target reached normally 25% | setups 16,801, target reached normally 21% | — |
| ETH | setups 2,290, target reached normally 22% | setups 16,366, target reached normally 20% | — |
| BTC | setups 2,260, target reached normally 22% | setups 15,652, target reached normally 20% | — |
| SOL | setups 2,460, target reached normally 22% | setups 16,543, target reached normally 21% | — |

**All weeks:** setups 11,767, target reached normally 23%

**All months:** setups 82,148, target reached normally 20%

## Wave alerts (buy near the low, cash out before the close)
Either side at 12-60¢ with 4-13 min left. Buy at the ask + fee, sell when the bid is 12¢ higher, otherwise hold to settlement. Alert when expected profit ≥ 3¢.

| Market | Weeks test | Months test | Proven |
|---|---|---|---|
| DOGE | setups 6,225, target reached normally 58% | setups 37,052, target reached normally 56% | — |
| XRP | setups 5,876, target reached normally 59% | setups 37,404, target reached normally 56% | — |
| ETH | setups 6,084, target reached normally 56% | setups 37,650, target reached normally 55% | — |
| BTC | setups 6,290, target reached normally 57% | setups 40,482, target reached normally 56% | — |
| SOL | setups 5,974, target reached normally 55% | setups 37,197, target reached normally 56% | — |
