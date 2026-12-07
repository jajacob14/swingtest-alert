# Kalshi crypto 15-min model report
Trained 2026-12-07 07:34 ET

Model = Kalshi's own price + what it misses (quote changes, spread, volume, order flow, big-money flow, time left, session, market).
**Weeks** = trained on the older 70% of the last 3 weeks, tested on the newest 30%. **Months** = trained on the 3 weeks, tested on older months it never saw. Edge bets buy at the ask + fee when the model beats it by 4+ pts (≤70¢), held to settlement.
Order-flow coverage: 0% of rows · commodity whale events on file: 671032

| Market | Weeks test | Months test | Proven |
|---|---|---|---|
| DOGE | 598 windows · right 73% vs Kalshi 73% · logloss 0.528 vs 0.5264 · edge bets 1: won 0%, ROI -100% | 4407 windows · right 76% vs Kalshi 76% · logloss 0.4875 vs 0.4872 | — |
| XRP | 598 windows · right 73% vs Kalshi 73% · logloss 0.5142 vs 0.5121 · edge bets 3: won 67%, ROI +25% | 4408 windows · right 76% vs Kalshi 76% · logloss 0.4902 vs 0.4903 | — |
| ETH | 598 windows · right 75% vs Kalshi 75% · logloss 0.4938 vs 0.4891 · edge bets 15: won 33%, ROI -37% | 4407 windows · right 76% vs Kalshi 76% · logloss 0.4887 vs 0.4888 | — |
| BTC | 597 windows · right 73% vs Kalshi 74% · logloss 0.5105 vs 0.5104 · edge bets 1: won 100%, ROI +70% | 4411 windows · right 74% vs Kalshi 75% · logloss 0.5046 vs 0.5042 | — |
| SOL | 597 windows · right 74% vs Kalshi 74% · logloss 0.5181 vs 0.5181 | 4409 windows · right 76% vs Kalshi 76% · logloss 0.4941 vs 0.4939 | — |

**All weeks:** 2988 windows · right 74% vs Kalshi 74% · logloss 0.513 vs 0.5113 · edge bets 20: won 40%, ROI -25%

**All months:** 22042 windows · right 76% vs Kalshi 76% · logloss 0.4931 vs 0.4929

| Month | Result |
|---|---|
| 2026-08 | 395 windows · right 76% vs Kalshi 77% · logloss 0.4867 vs 0.4839 |
| 2026-09 | 4743 windows · right 77% vs Kalshi 77% · logloss 0.4722 vs 0.4719 |
| 2026-10 | 9530 windows · right 75% vs Kalshi 75% · logloss 0.4969 vs 0.4969 |
| 2026-11 | 7374 windows · right 75% vs Kalshi 75% · logloss 0.5022 vs 0.5022 |

Strongest signals: `dmid5` +0.034, `sgap` +0.032, `s_US` -0.030, `tleft` -0.028, `s_ASIA` +0.018

## Cheap-spike alerts
Contracts at 20¢ or less, 2-13 min left. Buy at the ask + fee, sell at 2x (at least +10¢) if the bid gets there before the close, otherwise hold to settlement. Alert when expected profit ≥ 3¢ per contract.

| Market | Weeks test | Months test | Proven |
|---|---|---|---|
| DOGE | setups 2,307, target reached normally 24% | setups 19,200, target reached normally 21% | — |
| XRP | setups 2,261, target reached normally 21% | setups 19,098, target reached normally 21% | — |
| ETH | setups 2,309, target reached normally 21% | setups 18,453, target reached normally 22% | — |
| BTC | setups 2,346, target reached normally 20% | setups 17,815, target reached normally 20% | — |
| SOL | setups 2,235, target reached normally 22% | setups 18,809, target reached normally 21% | — |

**All weeks:** setups 11,458, target reached normally 22%

**All months:** setups 93,375, target reached normally 21%

## Wave alerts (buy near the low, cash out before the close)
Either side at 12-60¢ with 4-13 min left. Buy at the ask + fee, sell when the bid is 12¢ higher, otherwise hold to settlement. Alert when expected profit ≥ 3¢.

| Market | Weeks test | Months test | Proven |
|---|---|---|---|
| DOGE | setups 5,970, target reached normally 57% | setups 41,752, target reached normally 56% | — |
| XRP | setups 5,881, target reached normally 56% | setups 42,102, target reached normally 55% | — |
| ETH | setups 5,865, target reached normally 55% | setups 42,619, target reached normally 55% | — |
| BTC | setups 5,936, target reached normally 56% | setups 44,916, target reached normally 56% | — |
| SOL | setups 5,949, target reached normally 56% | setups 42,090, target reached normally 56% | — |
