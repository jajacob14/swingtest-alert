# Kalshi crypto 15-min model report
Trained 2026-12-08 06:37 ET

Model = Kalshi's own price + what it misses (quote changes, spread, volume, order flow, big-money flow, time left, session, market).
**Weeks** = trained on the older 70% of the last 3 weeks, tested on the newest 30%. **Months** = trained on the 3 weeks, tested on older months it never saw. Edge bets buy at the ask + fee when the model beats it by 4+ pts (≤70¢), held to settlement.
Order-flow coverage: 0% of rows · commodity whale events on file: 697034

| Market | Weeks test | Months test | Proven |
|---|---|---|---|
| DOGE | 597 windows · right 73% vs Kalshi 74% · logloss 0.5233 vs 0.5221 · edge bets 6: won 50%, ROI -7% | 4468 windows · right 76% vs Kalshi 76% · logloss 0.4878 vs 0.4871 | — |
| XRP | 598 windows · right 72% vs Kalshi 72% · logloss 0.5232 vs 0.5207 · edge bets 3: won 67%, ROI +24% | 4469 windows · right 76% vs Kalshi 76% · logloss 0.4905 vs 0.4903 | — |
| ETH | 598 windows · right 76% vs Kalshi 76% · logloss 0.4918 vs 0.4871 · edge bets 17: won 41%, ROI -23% | 4468 windows · right 76% vs Kalshi 76% · logloss 0.4884 vs 0.4883 | — |
| BTC | 598 windows · right 73% vs Kalshi 74% · logloss 0.5108 vs 0.5106 · edge bets 3: won 33%, ROI -45% | 4473 windows · right 74% vs Kalshi 75% · logloss 0.5049 vs 0.5041 | — |
| SOL | 597 windows · right 74% vs Kalshi 74% · logloss 0.5144 vs 0.5148 | 4471 windows · right 76% vs Kalshi 76% · logloss 0.4934 vs 0.4932 | — |

**All weeks:** 2988 windows · right 74% vs Kalshi 74% · logloss 0.5127 vs 0.5111 · edge bets 29: won 45%, ROI -18%

**All months:** 22349 windows · right 76% vs Kalshi 76% · logloss 0.4931 vs 0.4927

| Month | Result |
|---|---|
| 2026-08 | 242 windows · right 77% vs Kalshi 77% · logloss 0.4735 vs 0.4702 |
| 2026-09 | 4743 windows · right 77% vs Kalshi 77% · logloss 0.4724 vs 0.4719 |
| 2026-10 | 9530 windows · right 75% vs Kalshi 75% · logloss 0.4971 vs 0.4969 |
| 2026-11 | 7834 windows · right 75% vs Kalshi 75% · logloss 0.5016 vs 0.5012 |

Strongest signals: `dmid5` +0.032, `sgap` +0.031, `tleft` -0.029, `s_US` -0.028, `s_ASIA` +0.023

## Cheap-spike alerts
Contracts at 20¢ or less, 2-13 min left. Buy at the ask + fee, sell at 2x (at least +10¢) if the bid gets there before the close, otherwise hold to settlement. Alert when expected profit ≥ 3¢ per contract.

| Market | Weeks test | Months test | Proven |
|---|---|---|---|
| DOGE | setups 2,309, target reached normally 23% | setups 19,471, target reached normally 21% | — |
| XRP | setups 2,190, target reached normally 22% | setups 19,343, target reached normally 21% | — |
| ETH | setups 2,240, target reached normally 20% | setups 18,700, target reached normally 22% | — |
| BTC | setups 2,270, target reached normally 20% | setups 18,042, target reached normally 20% | — |
| SOL | setups 2,229, target reached normally 22% | setups 19,078, target reached normally 22% | — |

**All weeks:** setups 11,238, target reached normally 21%

**All months:** setups 94,634, target reached normally 21%

## Wave alerts (buy near the low, cash out before the close)
Either side at 12-60¢ with 4-13 min left. Buy at the ask + fee, sell when the bid is 12¢ higher, otherwise hold to settlement. Alert when expected profit ≥ 3¢.

| Market | Weeks test | Months test | Proven |
|---|---|---|---|
| DOGE | setups 5,962, target reached normally 58% | setups 42,258, target reached normally 56% | — |
| XRP | setups 5,919, target reached normally 57% | setups 42,594, target reached normally 55% | — |
| ETH | setups 5,947, target reached normally 55% | setups 43,135, target reached normally 55% | — |
| BTC | setups 6,031, target reached normally 56% | setups 45,479, target reached normally 56% | — |
| SOL | setups 5,939, target reached normally 56% | setups 42,651, target reached normally 56% | — |
