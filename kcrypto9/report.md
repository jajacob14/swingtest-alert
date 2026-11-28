# Kalshi crypto 15-min model report
Trained 2026-11-28 14:24 ET

Model = Kalshi's own price + what it misses (quote changes, spread, volume, order flow, big-money flow, time left, session, market).
**Weeks** = trained on the older 70% of the last 3 weeks, tested on the newest 30%. **Months** = trained on the 3 weeks, tested on older months it never saw. Edge bets buy at the ask + fee when the model beats it by 4+ pts (≤70¢), held to settlement.
Order-flow coverage: 0% of rows · commodity whale events on file: 101816

| Market | Weeks test | Months test | Proven |
|---|---|---|---|
| DOGE | 598 windows · right 73% vs Kalshi 73% · logloss 0.5264 vs 0.527 · edge bets 35: won 49%, ROI -14% | 1571 windows · right 76% vs Kalshi 76% · logloss 0.4783 vs 0.4805 · edge bets 11: won 91%, ROI +72% | — |
| XRP | 597 windows · right 73% vs Kalshi 73% · logloss 0.5214 vs 0.5206 · edge bets 21: won 38%, ROI -27% | 1572 windows · right 76% vs Kalshi 76% · logloss 0.4883 vs 0.4882 | — |
| ETH | 598 windows · right 74% vs Kalshi 74% · logloss 0.5227 vs 0.5217 · edge bets 24: won 54%, ROI +1% | 1576 windows · right 76% vs Kalshi 76% · logloss 0.4947 vs 0.4935 · edge bets 1: won 100%, ROI +96% | — |
| BTC | 598 windows · right 73% vs Kalshi 74% · logloss 0.525 vs 0.5227 · edge bets 35: won 54%, ROI -3% | 1575 windows · right 73% vs Kalshi 73% · logloss 0.5221 vs 0.5237 · edge bets 24: won 67%, ROI +18% | — |
| SOL | 598 windows · right 75% vs Kalshi 75% · logloss 0.5093 vs 0.5096 · edge bets 22: won 64%, ROI +15% | 1576 windows · right 76% vs Kalshi 76% · logloss 0.4916 vs 0.4917 · edge bets 1: won 0%, ROI -100% | — |
| NEAR | 597 windows · right 75% vs Kalshi 75% · logloss 0.5 vs 0.501 · edge bets 24: won 62%, ROI +18% | 1573 windows · right 75% vs Kalshi 74% · logloss 0.5028 vs 0.5043 · edge bets 5: won 80%, ROI +46% | — |
| HYPE | 598 windows · right 74% vs Kalshi 74% · logloss 0.5177 vs 0.5184 · edge bets 26: won 50%, ROI -10% | 1573 windows · right 75% vs Kalshi 75% · logloss 0.5037 vs 0.5054 · edge bets 4: won 100%, ROI +70% | — |
| BNB | 597 windows · right 74% vs Kalshi 74% · logloss 0.5218 vs 0.5217 · edge bets 41: won 63%, ROI +15% | 1570 windows · right 76% vs Kalshi 76% · logloss 0.4906 vs 0.4931 · edge bets 30: won 57%, ROI +5% | — |
| ZEC | 597 windows · right 75% vs Kalshi 75% · logloss 0.501 vs 0.4998 · edge bets 28: won 57%, ROI +2% | 1419 windows · right 75% vs Kalshi 75% · logloss 0.5024 vs 0.5036 | — |

**All weeks:** 5378 windows · right 74% vs Kalshi 74% · logloss 0.5162 vs 0.5159 · edge bets 256: won 55%, ROI +0%

**All months:** 14005 windows · right 75% vs Kalshi 75% · logloss 0.4972 vs 0.4982 · edge bets 76: won 68%, ROI +25%

| Month | Result |
|---|---|
| 2026-09 | 822 windows · right 76% vs Kalshi 76% · logloss 0.4799 vs 0.4813 · edge bets 4: won 50%, ROI +4% |
| 2026-10 | 8744 windows · right 76% vs Kalshi 75% · logloss 0.4946 vs 0.4954 · edge bets 42: won 69%, ROI +25% |
| 2026-11 | 4439 windows · right 75% vs Kalshi 75% · logloss 0.5055 vs 0.507 · edge bets 30: won 70%, ROI +26% |

Strongest signals: `sgap` +0.066, `sr1` +0.035, `tleft` -0.034, `dmid5` +0.033, `s_US` -0.033

## Cheap-spike alerts
Contracts at 20¢ or less, 2-13 min left. Buy at the ask + fee, sell at 2x (at least +10¢) if the bid gets there before the close, otherwise hold to settlement. Alert when expected profit ≥ 3¢ per contract.

| Market | Weeks test | Months test | Proven |
|---|---|---|---|
| DOGE | setups 2,228, target reached normally 25% | setups 7,053, target reached normally 21% | — |
| XRP | setups 2,461, target reached normally 25% | setups 6,982, target reached normally 21% | — |
| ETH | setups 2,307, target reached normally 23% | setups 6,510, target reached normally 23% | — |
| BTC | setups 2,246, target reached normally 22% | setups 6,261, target reached normally 21% | — |
| SOL | setups 2,382, target reached normally 24% | setups 6,749, target reached normally 22% | — |
| NEAR | setups 2,436, target reached normally 24% | setups 6,723, target reached normally 22% | — |
| HYPE | setups 2,273, target reached normally 21% | setups 6,676, target reached normally 24% | — |
| BNB | setups 2,319, target reached normally 23% | setups 6,570, target reached normally 22% | — |
| ZEC | setups 2,405, target reached normally 19% | setups 6,253, target reached normally 21% | — |

**All weeks:** setups 21,057, target reached normally 23%

**All months:** setups 59,777, target reached normally 22%

## Wave alerts (buy near the low, cash out before the close)
Either side at 12-60¢ with 4-13 min left. Buy at the ask + fee, sell when the bid is 12¢ higher, otherwise hold to settlement. Alert when expected profit ≥ 3¢.

| Market | Weeks test | Months test | Proven |
|---|---|---|---|
| DOGE | setups 6,273, target reached normally 59% | setups 14,784, target reached normally 55% | — |
| XRP | setups 5,888, target reached normally 58% | setups 14,878, target reached normally 55% | — |
| ETH | setups 6,151, target reached normally 57% | setups 15,388, target reached normally 56% | — |
| BTC | setups 6,263, target reached normally 57% | setups 16,014, target reached normally 57% | — |
| SOL | setups 6,053, target reached normally 56% | setups 15,035, target reached normally 56% | — |
| NEAR | setups 5,932, target reached normally 57% | setups 14,997, target reached normally 56% | — |
| HYPE | setups 6,070, target reached normally 57% | setups 14,848, target reached normally 56% | — |
| BNB | setups 6,016, target reached normally 59% | setups 14,905, target reached normally 55% | — |
| ZEC | setups 5,841, target reached normally 56% | setups 13,264, target reached normally 56% | — |
