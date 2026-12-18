# Kalshi crypto 15-min model report
Trained 2026-12-18 05:29 ET

Model = Kalshi's own price + what it misses (quote changes, spread, volume, order flow, big-money flow, time left, session, market).
**Weeks** = trained on the older 70% of the last 3 weeks, tested on the newest 30%. **Months** = trained on the 3 weeks, tested on older months it never saw. Edge bets buy at the ask + fee when the model beats it by 4+ pts (≤70¢), held to settlement.
Order-flow coverage: 0% of rows · commodity whale events on file: 946016

| Market | Weeks test | Months test | Proven |
|---|---|---|---|
| DOGE | 598 windows · right 74% vs Kalshi 74% · logloss 0.5277 vs 0.5276 · edge bets 8: won 38%, ROI -29% | 5092 windows · right 75% vs Kalshi 75% · logloss 0.496 vs 0.4941 · edge bets 1: won 100%, ROI +89% | — |
| XRP | 598 windows · right 76% vs Kalshi 76% · logloss 0.4783 vs 0.4793 · edge bets 13: won 54%, ROI +5% | 5092 windows · right 75% vs Kalshi 75% · logloss 0.4973 vs 0.4969 | — |
| ETH | 597 windows · right 76% vs Kalshi 76% · logloss 0.4888 vs 0.4882 · edge bets 60: won 47%, ROI -12% | 5092 windows · right 75% vs Kalshi 76% · logloss 0.4961 vs 0.4959 · edge bets 1: won 100%, ROI +79% | — |
| BTC | 598 windows · right 75% vs Kalshi 75% · logloss 0.4963 vs 0.4947 · edge bets 6: won 50%, ROI -21% | 5096 windows · right 74% vs Kalshi 74% · logloss 0.5113 vs 0.5093 · edge bets 11: won 46%, ROI -23% | — |
| SOL | 597 windows · right 75% vs Kalshi 75% · logloss 0.5003 vs 0.4997 · edge bets 2: won 100%, ROI +72% | 5094 windows · right 75% vs Kalshi 75% · logloss 0.4974 vs 0.4962 | — |

**All weeks:** 2988 windows · right 75% vs Kalshi 75% · logloss 0.4983 vs 0.4979 · edge bets 89: won 48%, ROI -10%

**All months:** 25466 windows · right 75% vs Kalshi 75% · logloss 0.4997 vs 0.4985 · edge bets 13: won 54%, ROI -7%

| Month | Result |
|---|---|
| 2026-09 | 3407 windows · right 78% vs Kalshi 77% · logloss 0.4673 vs 0.4667 · edge bets 3: won 67%, ROI +6% |
| 2026-10 | 9530 windows · right 75% vs Kalshi 75% · logloss 0.4976 vs 0.4969 · edge bets 6: won 50%, ROI -12% |
| 2026-11 | 12529 windows · right 74% vs Kalshi 75% · logloss 0.5103 vs 0.5086 · edge bets 4: won 50%, ROI -12% |

Strongest signals: `s_ASIA` +0.025, `ext` +0.022, `s_US` -0.021, `dmid5` +0.018, `svz` -0.018

## Cheap-spike alerts
Contracts at 20¢ or less, 2-13 min left. Buy at the ask + fee, sell at 2x (at least +10¢) if the bid gets there before the close, otherwise hold to settlement. Alert when expected profit ≥ 3¢ per contract.

| Market | Weeks test | Months test | Proven |
|---|---|---|---|
| DOGE | setups 2,229, target reached normally 24% | setups 21,791, target reached normally 22% | — |
| XRP | setups 2,258, target reached normally 21% | setups 21,935, target reached normally 22% | — |
| ETH | setups 2,365, target reached normally 21% | setups 21,123, target reached normally 22% | — |
| BTC | setups 2,211, target reached normally 19% | setups 20,438, target reached normally 21% | — |
| SOL | setups 2,254, target reached normally 20% | setups 21,491, target reached normally 22% | — |

**All weeks:** setups 11,317, target reached normally 21%

**All months:** setups 106,778, target reached normally 22%

## Wave alerts (buy near the low, cash out before the close)
Either side at 12-60¢ with 4-13 min left. Buy at the ask + fee, sell when the bid is 12¢ higher, otherwise hold to settlement. Alert when expected profit ≥ 3¢.

| Market | Weeks test | Months test | Proven |
|---|---|---|---|
| DOGE | setups 6,112, target reached normally 57% | setups 48,651, target reached normally 56% | — |
| XRP | setups 6,069, target reached normally 56% | setups 48,220, target reached normally 56% | — |
| ETH | setups 5,850, target reached normally 55% | setups 49,320, target reached normally 56% | — |
| BTC | setups 6,174, target reached normally 57% | setups 51,599, target reached normally 56% | — |
| SOL | setups 6,162, target reached normally 58% | setups 48,813, target reached normally 56% | — |
