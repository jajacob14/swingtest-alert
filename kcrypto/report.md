# Kalshi crypto 15-min model report
Trained 2026-12-06 00:36 ET

Model = Kalshi's own price + what it misses (quote changes, spread, volume, order flow, big-money flow, time left, session, market).
**Weeks** = trained on the older 70% of the last 3 weeks, tested on the newest 30%. **Months** = trained on the 3 weeks, tested on older months it never saw. Edge bets buy at the ask + fee when the model beats it by 4+ pts (≤70¢), held to settlement.
Order-flow coverage: 0% of rows · commodity whale events on file: 637143

| Market | Weeks test | Months test | Proven |
|---|---|---|---|
| DOGE | 598 windows · right 72% vs Kalshi 72% · logloss 0.5298 vs 0.5295 | 4324 windows · right 76% vs Kalshi 76% · logloss 0.4863 vs 0.4865 | — |
| XRP | 597 windows · right 72% vs Kalshi 72% · logloss 0.5213 vs 0.52 | 4324 windows · right 76% vs Kalshi 76% · logloss 0.4897 vs 0.4901 | — |
| ETH | 598 windows · right 75% vs Kalshi 75% · logloss 0.4925 vs 0.49 | 4324 windows · right 76% vs Kalshi 76% · logloss 0.4866 vs 0.4864 | — |
| BTC | 598 windows · right 73% vs Kalshi 73% · logloss 0.5162 vs 0.5162 | 4329 windows · right 74% vs Kalshi 74% · logloss 0.505 vs 0.5049 | — |
| SOL | 597 windows · right 74% vs Kalshi 74% · logloss 0.5151 vs 0.5146 | 4327 windows · right 76% vs Kalshi 76% · logloss 0.4938 vs 0.4938 | — |

**All weeks:** 2988 windows · right 73% vs Kalshi 73% · logloss 0.5151 vs 0.5141

**All months:** 21628 windows · right 76% vs Kalshi 76% · logloss 0.4924 vs 0.4924

| Month | Result |
|---|---|
| 2026-08 | 601 windows · right 76% vs Kalshi 76% · logloss 0.4853 vs 0.4844 |
| 2026-09 | 4743 windows · right 77% vs Kalshi 77% · logloss 0.4719 vs 0.4719 |
| 2026-10 | 9530 windows · right 75% vs Kalshi 75% · logloss 0.4969 vs 0.4969 |
| 2026-11 | 6754 windows · right 75% vs Kalshi 75% · logloss 0.5014 vs 0.5017 |

Strongest signals: `sgap` +0.040, `dmid5` +0.034, `tleft` -0.029, `s_US` -0.026, `kvol` -0.019

## Cheap-spike alerts
Contracts at 20¢ or less, 2-13 min left. Buy at the ask + fee, sell at 2x (at least +10¢) if the bid gets there before the close, otherwise hold to settlement. Alert when expected profit ≥ 3¢ per contract.

| Market | Weeks test | Months test | Proven |
|---|---|---|---|
| DOGE | setups 2,307, target reached normally 23% | setups 18,779, target reached normally 21% | — |
| XRP | setups 2,263, target reached normally 20% | setups 18,744, target reached normally 21% | — |
| ETH | setups 2,276, target reached normally 22% | setups 18,124, target reached normally 21% | — |
| BTC | setups 2,330, target reached normally 20% | setups 17,485, target reached normally 20% | — |
| SOL | setups 2,245, target reached normally 22% | setups 18,461, target reached normally 21% | — |

**All weeks:** setups 11,421, target reached normally 22%

**All months:** setups 91,593, target reached normally 21%

## Wave alerts (buy near the low, cash out before the close)
Either side at 12-60¢ with 4-13 min left. Buy at the ask + fee, sell when the bid is 12¢ higher, otherwise hold to settlement. Alert when expected profit ≥ 3¢.

| Market | Weeks test | Months test | Proven |
|---|---|---|---|
| DOGE | setups 5,930, target reached normally 57% | setups 41,045, target reached normally 56% | — |
| XRP | setups 5,860, target reached normally 57% | setups 41,360, target reached normally 55% | — |
| ETH | setups 5,804, target reached normally 56% | setups 41,836, target reached normally 55% | — |
| BTC | setups 5,919, target reached normally 57% | setups 44,089, target reached normally 56% | — |
| SOL | setups 5,892, target reached normally 56% | setups 41,312, target reached normally 56% | — |
