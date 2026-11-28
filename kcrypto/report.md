# Kalshi crypto 15-min model report
Trained 2026-11-28 14:22 ET

Model = Kalshi's own price + what it misses (quote changes, spread, volume, order flow, big-money flow, time left, session, market).
**Weeks** = trained on the older 70% of the last 3 weeks, tested on the newest 30%. **Months** = trained on the 3 weeks, tested on older months it never saw. Edge bets buy at the ask + fee when the model beats it by 4+ pts (≤70¢), held to settlement.
Order-flow coverage: 0% of rows · commodity whale events on file: 449410

| Market | Weeks test | Months test | Proven |
|---|---|---|---|
| DOGE | 598 windows · right 73% vs Kalshi 73% · logloss 0.5269 vs 0.527 · edge bets 27: won 44%, ROI -20% | 3792 windows · right 76% vs Kalshi 76% · logloss 0.479 vs 0.4804 · edge bets 4: won 75%, ROI +39% | — |
| XRP | 597 windows · right 73% vs Kalshi 73% · logloss 0.5215 vs 0.5206 · edge bets 12: won 50%, ROI -10% | 3791 windows · right 76% vs Kalshi 76% · logloss 0.4869 vs 0.4869 · edge bets 1: won 100%, ROI +41% | — |
| ETH | 597 windows · right 74% vs Kalshi 74% · logloss 0.5231 vs 0.522 · edge bets 21: won 52%, ROI -4% | 3794 windows · right 76% vs Kalshi 76% · logloss 0.4829 vs 0.4821 · edge bets 4: won 25%, ROI -52% | — |
| BTC | 598 windows · right 73% vs Kalshi 74% · logloss 0.5243 vs 0.5227 · edge bets 25: won 48%, ROI -16% | 3859 windows · right 74% vs Kalshi 74% · logloss 0.5062 vs 0.5065 · edge bets 7: won 43%, ROI -27% | — |
| SOL | 598 windows · right 75% vs Kalshi 75% · logloss 0.5088 vs 0.5096 · edge bets 22: won 59%, ROI +13% | 3794 windows · right 76% vs Kalshi 76% · logloss 0.4894 vs 0.4897 | — |

**All weeks:** 2988 windows · right 74% vs Kalshi 74% · logloss 0.5209 vs 0.5204 · edge bets 107: won 50%, ROI -8%

**All months:** 19030 windows · right 76% vs Kalshi 76% · logloss 0.489 vs 0.4893 · edge bets 16: won 50%, ROI -11%

| Month | Result |
|---|---|
| 2026-08 | 1527 windows · right 78% vs Kalshi 78% · logloss 0.463 vs 0.463 · edge bets 2: won 50%, ROI -3% |
| 2026-09 | 4743 windows · right 77% vs Kalshi 77% · logloss 0.4717 vs 0.4719 · edge bets 6: won 50%, ROI -15% |
| 2026-10 | 9530 windows · right 75% vs Kalshi 75% · logloss 0.4968 vs 0.4969 · edge bets 7: won 57%, ROI +4% |
| 2026-11 | 3230 windows · right 75% vs Kalshi 75% · logloss 0.5049 vs 0.5058 · edge bets 1: won 0%, ROI -100% |

Strongest signals: `sgap` +0.049, `dmid5` +0.037, `s_EU` +0.033, `s_US` -0.025, `sr1` +0.024

## Cheap-spike alerts
Contracts at 20¢ or less, 2-13 min left. Buy at the ask + fee, sell at 2x (at least +10¢) if the bid gets there before the close, otherwise hold to settlement. Alert when expected profit ≥ 3¢ per contract.

| Market | Weeks test | Months test | Proven |
|---|---|---|---|
| DOGE | setups 2,233, target reached normally 24% | setups 16,405, target reached normally 20% | — |
| XRP | setups 2,469, target reached normally 25% | setups 16,445, target reached normally 20% | — |
| ETH | setups 2,313, target reached normally 23% | setups 15,999, target reached normally 20% | — |
| BTC | setups 2,250, target reached normally 22% | setups 15,458, target reached normally 20% | — |
| SOL | setups 2,382, target reached normally 24% | setups 16,197, target reached normally 21% | — |

**All weeks:** setups 11,647, target reached normally 24%

**All months:** setups 80,504, target reached normally 20%

## Wave alerts (buy near the low, cash out before the close)
Either side at 12-60¢ with 4-13 min left. Buy at the ask + fee, sell when the bid is 12¢ higher, otherwise hold to settlement. Alert when expected profit ≥ 3¢.

| Market | Weeks test | Months test | Proven |
|---|---|---|---|
| DOGE | setups 6,273, target reached normally 59% | setups 36,183, target reached normally 56% | — |
| XRP | setups 5,888, target reached normally 58% | setups 36,473, target reached normally 56% | — |
| ETH | setups 6,159, target reached normally 57% | setups 36,737, target reached normally 55% | — |
| BTC | setups 6,263, target reached normally 57% | setups 39,780, target reached normally 56% | — |
| SOL | setups 6,038, target reached normally 56% | setups 36,285, target reached normally 56% | — |
