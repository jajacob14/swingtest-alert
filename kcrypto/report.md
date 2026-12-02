# Kalshi crypto 15-min model report
Trained 2026-12-02 13:21 ET

Model = Kalshi's own price + what it misses (quote changes, spread, volume, order flow, big-money flow, time left, session, market).
**Weeks** = trained on the older 70% of the last 3 weeks, tested on the newest 30%. **Months** = trained on the 3 weeks, tested on older months it never saw. Edge bets buy at the ask + fee when the model beats it by 4+ pts (≤70¢), held to settlement.
Order-flow coverage: 0% of rows · commodity whale events on file: 546751

| Market | Weeks test | Months test | Proven |
|---|---|---|---|
| DOGE | 598 windows · right 73% vs Kalshi 73% · logloss 0.5218 vs 0.523 · edge bets 7: won 57%, ROI +6% | 4108 windows · right 76% vs Kalshi 76% · logloss 0.4805 vs 0.4813 | — |
| XRP | 598 windows · right 72% vs Kalshi 72% · logloss 0.5243 vs 0.5227 · edge bets 5: won 60%, ROI +8% | 4106 windows · right 76% vs Kalshi 76% · logloss 0.4904 vs 0.4907 | — |
| ETH | 598 windows · right 75% vs Kalshi 75% · logloss 0.4954 vs 0.4931 · edge bets 12: won 17%, ROI -67% | 4108 windows · right 76% vs Kalshi 76% · logloss 0.4861 vs 0.4858 | — |
| BTC | 598 windows · right 72% vs Kalshi 73% · logloss 0.5282 vs 0.5249 · edge bets 24: won 50%, ROI -13% | 4112 windows · right 74% vs Kalshi 74% · logloss 0.5071 vs 0.507 · edge bets 6: won 50%, ROI -16% | — |
| SOL | 596 windows · right 73% vs Kalshi 73% · logloss 0.5239 vs 0.524 · edge bets 13: won 69%, ROI +24% | 4110 windows · right 76% vs Kalshi 76% · logloss 0.4929 vs 0.4929 | — |

**All weeks:** 2988 windows · right 73% vs Kalshi 73% · logloss 0.5188 vs 0.5176 · edge bets 61: won 49%, ROI -11%

**All months:** 20544 windows · right 76% vs Kalshi 76% · logloss 0.4915 vs 0.4916 · edge bets 6: won 50%, ROI -16%

| Month | Result |
|---|---|
| 2026-08 | 1142 windows · right 77% vs Kalshi 77% · logloss 0.475 vs 0.4748 |
| 2026-09 | 4743 windows · right 77% vs Kalshi 77% · logloss 0.472 vs 0.4719 · edge bets 1: won 100%, ROI +59% |
| 2026-10 | 9530 windows · right 75% vs Kalshi 75% · logloss 0.4967 vs 0.4969 · edge bets 3: won 33%, ROI -39% |
| 2026-11 | 5129 windows · right 75% vs Kalshi 75% · logloss 0.5043 vs 0.5045 · edge bets 2: won 50%, ROI -22% |

Strongest signals: `sgap` +0.050, `dmid5` +0.037, `s_US` -0.029, `tleft` -0.028, `svz` +0.021

## Cheap-spike alerts
Contracts at 20¢ or less, 2-13 min left. Buy at the ask + fee, sell at 2x (at least +10¢) if the bid gets there before the close, otherwise hold to settlement. Alert when expected profit ≥ 3¢ per contract.

| Market | Weeks test | Months test | Proven |
|---|---|---|---|
| DOGE | setups 2,310, target reached normally 22% | setups 17,870, target reached normally 20% | — |
| XRP | setups 2,379, target reached normally 22% | setups 17,776, target reached normally 21% | — |
| ETH | setups 2,261, target reached normally 21% | setups 17,306, target reached normally 21% | — |
| BTC | setups 2,284, target reached normally 22% | setups 16,548, target reached normally 20% | — |
| SOL | setups 2,337, target reached normally 23% | setups 17,547, target reached normally 21% | — |

**All weeks:** setups 11,571, target reached normally 22%

**All months:** setups 87,047, target reached normally 21%

## Wave alerts (buy near the low, cash out before the close)
Either side at 12-60¢ with 4-13 min left. Buy at the ask + fee, sell when the bid is 12¢ higher, otherwise hold to settlement. Alert when expected profit ≥ 3¢.

| Market | Weeks test | Months test | Proven |
|---|---|---|---|
| DOGE | setups 6,047, target reached normally 57% | setups 39,020, target reached normally 55% | — |
| XRP | setups 5,916, target reached normally 58% | setups 39,343, target reached normally 56% | — |
| ETH | setups 6,015, target reached normally 56% | setups 39,752, target reached normally 55% | — |
| BTC | setups 6,300, target reached normally 58% | setups 42,077, target reached normally 56% | — |
| SOL | setups 5,993, target reached normally 57% | setups 39,172, target reached normally 56% | — |
