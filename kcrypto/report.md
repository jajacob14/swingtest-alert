# Kalshi crypto 15-min model report
Trained 2026-11-30 00:51 ET

Model = Kalshi's own price + what it misses (quote changes, spread, volume, order flow, big-money flow, time left, session, market).
**Weeks** = trained on the older 70% of the last 3 weeks, tested on the newest 30%. **Months** = trained on the 3 weeks, tested on older months it never saw. Edge bets buy at the ask + fee when the model beats it by 4+ pts (≤70¢), held to settlement.
Order-flow coverage: 0% of rows · commodity whale events on file: 483372

| Market | Weeks test | Months test | Proven |
|---|---|---|---|
| DOGE | 597 windows · right 73% vs Kalshi 73% · logloss 0.5269 vs 0.5279 · edge bets 24: won 54%, ROI -6% | 3930 windows · right 76% vs Kalshi 76% · logloss 0.4797 vs 0.4812 | — |
| XRP | 597 windows · right 73% vs Kalshi 73% · logloss 0.5174 vs 0.5155 · edge bets 12: won 33%, ROI -37% | 3929 windows · right 76% vs Kalshi 76% · logloss 0.4886 vs 0.4888 · edge bets 1: won 100%, ROI +41% | — |
| ETH | 598 windows · right 73% vs Kalshi 73% · logloss 0.5239 vs 0.5221 · edge bets 16: won 44%, ROI -21% | 3932 windows · right 76% vs Kalshi 76% · logloss 0.4838 vs 0.4834 | — |
| BTC | 598 windows · right 73% vs Kalshi 74% · logloss 0.5251 vs 0.5213 · edge bets 54: won 39%, ROI -31% | 3951 windows · right 74% vs Kalshi 74% · logloss 0.5065 vs 0.5069 · edge bets 6: won 33%, ROI -46% | — |
| SOL | 598 windows · right 75% vs Kalshi 75% · logloss 0.4976 vs 0.498 · edge bets 18: won 67%, ROI +24% | 3932 windows · right 76% vs Kalshi 76% · logloss 0.4907 vs 0.4911 | — |

**All weeks:** 2988 windows · right 73% vs Kalshi 74% · logloss 0.5182 vs 0.517 · edge bets 124: won 46%, ROI -17%

**All months:** 19674 windows · right 76% vs Kalshi 76% · logloss 0.49 vs 0.4904 · edge bets 7: won 43%, ROI -32%

| Month | Result |
|---|---|
| 2026-08 | 1481 windows · right 78% vs Kalshi 78% · logloss 0.4648 vs 0.4651 |
| 2026-09 | 4743 windows · right 77% vs Kalshi 77% · logloss 0.4716 vs 0.4719 · edge bets 2: won 100%, ROI +49% |
| 2026-10 | 9530 windows · right 75% vs Kalshi 75% · logloss 0.4966 vs 0.4969 · edge bets 3: won 33%, ROI -43% |
| 2026-11 | 3920 windows · right 75% vs Kalshi 75% · logloss 0.5065 vs 0.5074 · edge bets 2: won 0%, ROI -100% |

Strongest signals: `sgap` +0.048, `dmid5` +0.040, `s_EU` +0.029, `s_US` -0.028, `tleft` -0.021

## Cheap-spike alerts
Contracts at 20¢ or less, 2-13 min left. Buy at the ask + fee, sell at 2x (at least +10¢) if the bid gets there before the close, otherwise hold to settlement. Alert when expected profit ≥ 3¢ per contract.

| Market | Weeks test | Months test | Proven |
|---|---|---|---|
| DOGE | setups 2,304, target reached normally 23% | setups 16,985, target reached normally 20% | — |
| XRP | setups 2,470, target reached normally 24% | setups 17,012, target reached normally 21% | — |
| ETH | setups 2,296, target reached normally 22% | setups 16,550, target reached normally 20% | — |
| BTC | setups 2,291, target reached normally 21% | setups 15,824, target reached normally 20% | — |
| SOL | setups 2,444, target reached normally 21% | setups 16,752, target reached normally 21% | — |

**All weeks:** setups 11,805, target reached normally 22%

**All months:** setups 83,123, target reached normally 20%

## Wave alerts (buy near the low, cash out before the close)
Either side at 12-60¢ with 4-13 min left. Buy at the ask + fee, sell when the bid is 12¢ higher, otherwise hold to settlement. Alert when expected profit ≥ 3¢.

| Market | Weeks test | Months test | Proven |
|---|---|---|---|
| DOGE | setups 6,205, target reached normally 58% | setups 37,497, target reached normally 56% | — |
| XRP | setups 5,877, target reached normally 59% | setups 37,820, target reached normally 56% | — |
| ETH | setups 6,085, target reached normally 57% | setups 38,122, target reached normally 55% | — |
| BTC | setups 6,328, target reached normally 57% | setups 40,728, target reached normally 56% | — |
| SOL | setups 5,997, target reached normally 55% | setups 37,614, target reached normally 56% | — |
