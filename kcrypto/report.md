# Kalshi crypto 15-min model report
Trained 2026-12-02 01:49 ET

Model = Kalshi's own price + what it misses (quote changes, spread, volume, order flow, big-money flow, time left, session, market).
**Weeks** = trained on the older 70% of the last 3 weeks, tested on the newest 30%. **Months** = trained on the 3 weeks, tested on older months it never saw. Edge bets buy at the ask + fee when the model beats it by 4+ pts (≤70¢), held to settlement.
Order-flow coverage: 0% of rows · commodity whale events on file: 535345

| Market | Weeks test | Months test | Proven |
|---|---|---|---|
| DOGE | 598 windows · right 73% vs Kalshi 73% · logloss 0.5197 vs 0.5203 · edge bets 15: won 47%, ROI -14% | 4077 windows · right 76% vs Kalshi 76% · logloss 0.4795 vs 0.4806 | — |
| XRP | 598 windows · right 71% vs Kalshi 72% · logloss 0.531 vs 0.5289 · edge bets 12: won 42%, ROI -19% | 4076 windows · right 76% vs Kalshi 76% · logloss 0.4897 vs 0.4901 · edge bets 1: won 100%, ROI +41% | — |
| ETH | 597 windows · right 74% vs Kalshi 74% · logloss 0.5031 vs 0.5011 · edge bets 13: won 23%, ROI -57% | 4077 windows · right 76% vs Kalshi 76% · logloss 0.4847 vs 0.4845 | — |
| BTC | 598 windows · right 72% vs Kalshi 73% · logloss 0.5308 vs 0.5274 · edge bets 43: won 46%, ROI -18% | 4081 windows · right 74% vs Kalshi 74% · logloss 0.5059 vs 0.5058 · edge bets 10: won 50%, ROI -19% | — |
| SOL | 597 windows · right 73% vs Kalshi 73% · logloss 0.53 vs 0.5298 · edge bets 14: won 86%, ROI +46% | 4079 windows · right 76% vs Kalshi 76% · logloss 0.4922 vs 0.4922 | — |

**All weeks:** 2988 windows · right 73% vs Kalshi 73% · logloss 0.523 vs 0.5216 · edge bets 97: won 48%, ROI -13%

**All months:** 20390 windows · right 76% vs Kalshi 76% · logloss 0.4905 vs 0.4907 · edge bets 11: won 55%, ROI -12%

| Month | Result |
|---|---|
| 2026-08 | 1218 windows · right 77% vs Kalshi 77% · logloss 0.4691 vs 0.4689 |
| 2026-09 | 4743 windows · right 77% vs Kalshi 77% · logloss 0.472 vs 0.4719 · edge bets 3: won 100%, ROI +54% |
| 2026-10 | 9530 windows · right 75% vs Kalshi 75% · logloss 0.4966 vs 0.4969 · edge bets 3: won 33%, ROI -39% |
| 2026-11 | 4899 windows · right 75% vs Kalshi 75% · logloss 0.5026 vs 0.503 · edge bets 5: won 40%, ROI -39% |

Strongest signals: `sgap` +0.051, `dmid5` +0.036, `s_US` -0.033, `tleft` -0.026, `svz` +0.023

## Cheap-spike alerts
Contracts at 20¢ or less, 2-13 min left. Buy at the ask + fee, sell at 2x (at least +10¢) if the bid gets there before the close, otherwise hold to settlement. Alert when expected profit ≥ 3¢ per contract.

| Market | Weeks test | Months test | Proven |
|---|---|---|---|
| DOGE | setups 2,274, target reached normally 22% | setups 17,723, target reached normally 20% | — |
| XRP | setups 2,414, target reached normally 23% | setups 17,644, target reached normally 21% | — |
| ETH | setups 2,267, target reached normally 21% | setups 17,196, target reached normally 21% | — |
| BTC | setups 2,297, target reached normally 22% | setups 16,435, target reached normally 20% | — |
| SOL | setups 2,383, target reached normally 23% | setups 17,413, target reached normally 21% | — |

**All weeks:** setups 11,635, target reached normally 22%

**All months:** setups 86,411, target reached normally 21%

## Wave alerts (buy near the low, cash out before the close)
Either side at 12-60¢ with 4-13 min left. Buy at the ask + fee, sell when the bid is 12¢ higher, otherwise hold to settlement. Alert when expected profit ≥ 3¢.

| Market | Weeks test | Months test | Proven |
|---|---|---|---|
| DOGE | setups 6,096, target reached normally 57% | setups 38,743, target reached normally 55% | — |
| XRP | setups 5,902, target reached normally 59% | setups 39,079, target reached normally 56% | — |
| ETH | setups 6,040, target reached normally 56% | setups 39,410, target reached normally 55% | — |
| BTC | setups 6,292, target reached normally 58% | setups 41,767, target reached normally 56% | — |
| SOL | setups 5,980, target reached normally 57% | setups 38,867, target reached normally 56% | — |
