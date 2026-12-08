# Kalshi crypto 15-min model report
Trained 2026-12-08 18:08 ET

Model = Kalshi's own price + what it misses (quote changes, spread, volume, order flow, big-money flow, time left, session, market).
**Weeks** = trained on the older 70% of the last 3 weeks, tested on the newest 30%. **Months** = trained on the 3 weeks, tested on older months it never saw. Edge bets buy at the ask + fee when the model beats it by 4+ pts (≤70¢), held to settlement.
Order-flow coverage: 0% of rows · commodity whale events on file: 709408

| Market | Weeks test | Months test | Proven |
|---|---|---|---|
| DOGE | 598 windows · right 73% vs Kalshi 73% · logloss 0.5257 vs 0.5248 · edge bets 12: won 42%, ROI -26% | 4499 windows · right 76% vs Kalshi 76% · logloss 0.4886 vs 0.4873 | — |
| XRP | 597 windows · right 72% vs Kalshi 71% · logloss 0.5342 vs 0.5327 · edge bets 3: won 100%, ROI +65% | 4500 windows · right 76% vs Kalshi 76% · logloss 0.4904 vs 0.49 | — |
| ETH | 597 windows · right 75% vs Kalshi 76% · logloss 0.4983 vs 0.4947 · edge bets 17: won 59%, ROI +4% | 4499 windows · right 76% vs Kalshi 76% · logloss 0.4892 vs 0.4891 | — |
| BTC | 598 windows · right 73% vs Kalshi 73% · logloss 0.5146 vs 0.5153 · edge bets 4: won 25%, ROI -55% | 4503 windows · right 74% vs Kalshi 74% · logloss 0.5059 vs 0.5048 | — |
| SOL | 598 windows · right 74% vs Kalshi 74% · logloss 0.5157 vs 0.5156 · edge bets 3: won 33%, ROI -38% | 4501 windows · right 76% vs Kalshi 76% · logloss 0.4942 vs 0.4937 | — |

**All weeks:** 2988 windows · right 73% vs Kalshi 73% · logloss 0.5177 vs 0.5166 · edge bets 39: won 51%, ROI -9%

**All months:** 22502 windows · right 76% vs Kalshi 76% · logloss 0.4937 vs 0.4931

| Month | Result |
|---|---|
| 2026-08 | 165 windows · right 78% vs Kalshi 78% · logloss 0.4631 vs 0.4598 |
| 2026-09 | 4743 windows · right 77% vs Kalshi 77% · logloss 0.4727 vs 0.4719 |
| 2026-10 | 9530 windows · right 75% vs Kalshi 75% · logloss 0.4972 vs 0.4969 |
| 2026-11 | 8064 windows · right 75% vs Kalshi 75% · logloss 0.5029 vs 0.502 |

Strongest signals: `dmid5` +0.037, `s_US` -0.028, `tleft` -0.026, `s_ASIA` +0.025, `sgap` +0.025

## Cheap-spike alerts
Contracts at 20¢ or less, 2-13 min left. Buy at the ask + fee, sell at 2x (at least +10¢) if the bid gets there before the close, otherwise hold to settlement. Alert when expected profit ≥ 3¢ per contract.

| Market | Weeks test | Months test | Proven |
|---|---|---|---|
| DOGE | setups 2,296, target reached normally 22% | setups 19,589, target reached normally 21% | — |
| XRP | setups 2,190, target reached normally 22% | setups 19,486, target reached normally 21% | — |
| ETH | setups 2,230, target reached normally 20% | setups 18,817, target reached normally 22% | — |
| BTC | setups 2,235, target reached normally 20% | setups 18,178, target reached normally 20% | — |
| SOL | setups 2,222, target reached normally 21% | setups 19,180, target reached normally 22% | — |

**All weeks:** setups 11,173, target reached normally 21%

**All months:** setups 95,250, target reached normally 21%

## Wave alerts (buy near the low, cash out before the close)
Either side at 12-60¢ with 4-13 min left. Buy at the ask + fee, sell when the bid is 12¢ higher, otherwise hold to settlement. Alert when expected profit ≥ 3¢.

| Market | Weeks test | Months test | Proven |
|---|---|---|---|
| DOGE | setups 5,971, target reached normally 58% | setups 42,543, target reached normally 56% | — |
| XRP | setups 5,927, target reached normally 58% | setups 42,864, target reached normally 55% | — |
| ETH | setups 5,965, target reached normally 56% | setups 43,402, target reached normally 55% | — |
| BTC | setups 6,086, target reached normally 56% | setups 45,747, target reached normally 56% | — |
| SOL | setups 5,938, target reached normally 56% | setups 42,949, target reached normally 56% | — |
