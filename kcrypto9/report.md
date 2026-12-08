# Kalshi crypto 15-min model report
Trained 2026-12-07 19:08 ET

Model = Kalshi's own price + what it misses (quote changes, spread, volume, order flow, big-money flow, time left, session, market).
**Weeks** = trained on the older 70% of the last 3 weeks, tested on the newest 30%. **Months** = trained on the 3 weeks, tested on older months it never saw. Edge bets buy at the ask + fee when the model beats it by 4+ pts (≤70¢), held to settlement.
Order-flow coverage: 0% of rows · commodity whale events on file: 340715

| Market | Weeks test | Months test | Proven |
|---|---|---|---|
| DOGE | 598 windows · right 73% vs Kalshi 73% · logloss 0.5277 vs 0.526 · edge bets 31: won 52%, ROI -7% | 2446 windows · right 76% vs Kalshi 76% · logloss 0.4911 vs 0.4908 · edge bets 1: won 100%, ROI +108% | — |
| XRP | 597 windows · right 74% vs Kalshi 73% · logloss 0.5155 vs 0.5119 · edge bets 13: won 62%, ROI +6% | 2447 windows · right 76% vs Kalshi 76% · logloss 0.4905 vs 0.4904 | — |
| ETH | 598 windows · right 76% vs Kalshi 76% · logloss 0.4907 vs 0.4851 · edge bets 55: won 51%, ROI -9% | 2450 windows · right 75% vs Kalshi 76% · logloss 0.4977 vs 0.4974 | — |
| BTC | 598 windows · right 74% vs Kalshi 74% · logloss 0.5079 vs 0.5075 · edge bets 11: won 36%, ROI -36% | 2450 windows · right 74% vs Kalshi 74% · logloss 0.5119 vs 0.5123 · edge bets 1: won 100%, ROI +96% | — |
| SOL | 597 windows · right 74% vs Kalshi 74% · logloss 0.5108 vs 0.5114 · edge bets 17: won 65%, ROI +19% | 2451 windows · right 76% vs Kalshi 75% · logloss 0.4948 vs 0.495 | — |
| NEAR | 598 windows · right 74% vs Kalshi 75% · logloss 0.4997 vs 0.4976 · edge bets 10: won 90%, ROI +58% | 2448 windows · right 75% vs Kalshi 75% · logloss 0.5007 vs 0.5015 | — |
| HYPE | 597 windows · right 74% vs Kalshi 74% · logloss 0.5075 vs 0.5066 · edge bets 9: won 44%, ROI -19% | 2447 windows · right 75% vs Kalshi 75% · logloss 0.5074 vs 0.5074 | — |
| BNB | 598 windows · right 76% vs Kalshi 76% · logloss 0.4934 vs 0.4887 · edge bets 24: won 33%, ROI -41% | 2445 windows · right 75% vs Kalshi 75% · logloss 0.5022 vs 0.5023 | — |
| ZEC | 598 windows · right 75% vs Kalshi 75% · logloss 0.4933 vs 0.4898 · edge bets 4: won 75%, ROI +27% | 2294 windows · right 74% vs Kalshi 75% · logloss 0.5092 vs 0.5097 | — |

**All weeks:** 5379 windows · right 74% vs Kalshi 74% · logloss 0.5052 vs 0.5028 · edge bets 174: won 52%, ROI -7%

**All months:** 21878 windows · right 75% vs Kalshi 75% · logloss 0.5006 vs 0.5007 · edge bets 2: won 100%, ROI +102%

| Month | Result |
|---|---|
| 2026-09 | 822 windows · right 76% vs Kalshi 76% · logloss 0.4795 vs 0.4813 · edge bets 1: won 100%, ROI +108% |
| 2026-10 | 8744 windows · right 76% vs Kalshi 75% · logloss 0.4949 vs 0.4954 · edge bets 1: won 100%, ROI +96% |
| 2026-11 | 12312 windows · right 75% vs Kalshi 75% · logloss 0.506 vs 0.5058 |

Strongest signals: `sgap` +0.040, `tleft` -0.040, `s_US` -0.024, `dmid5` +0.020, `s_ASIA` +0.020

## Cheap-spike alerts
Contracts at 20¢ or less, 2-13 min left. Buy at the ask + fee, sell at 2x (at least +10¢) if the bid gets there before the close, otherwise hold to settlement. Alert when expected profit ≥ 3¢ per contract.

| Market | Weeks test | Months test | Proven |
|---|---|---|---|
| DOGE | setups 2,307, target reached normally 23% | setups 10,905, target reached normally 22% | — |
| XRP | setups 2,200, target reached normally 22% | setups 10,754, target reached normally 22% | — |
| ETH | setups 2,276, target reached normally 21% | setups 10,128, target reached normally 24% | — |
| BTC | setups 2,292, target reached normally 20% | setups 9,927, target reached normally 22% | — |
| SOL | setups 2,235, target reached normally 22% | setups 10,480, target reached normally 22% | — |
| NEAR | setups 2,356, target reached normally 22% | setups 10,444, target reached normally 22% | — |
| HYPE | setups 2,246, target reached normally 17% | setups 10,427, target reached normally 24% | — |
| BNB | setups 2,334, target reached normally 22% | setups 10,170, target reached normally 21% | — |
| ZEC | setups 2,487, target reached normally 20% | setups 9,925, target reached normally 22% | — |

**All weeks:** setups 20,733, target reached normally 21%

**All months:** setups 93,160, target reached normally 22%

## Wave alerts (buy near the low, cash out before the close)
Either side at 12-60¢ with 4-13 min left. Buy at the ask + fee, sell when the bid is 12¢ higher, otherwise hold to settlement. Alert when expected profit ≥ 3¢.

| Market | Weeks test | Months test | Proven |
|---|---|---|---|
| DOGE | setups 5,955, target reached normally 58% | setups 22,858, target reached normally 56% | — |
| XRP | setups 5,878, target reached normally 57% | setups 22,941, target reached normally 55% | — |
| ETH | setups 5,891, target reached normally 55% | setups 23,685, target reached normally 56% | — |
| BTC | setups 5,975, target reached normally 56% | setups 24,408, target reached normally 56% | — |
| SOL | setups 5,931, target reached normally 56% | setups 23,281, target reached normally 56% | — |
| NEAR | setups 5,854, target reached normally 57% | setups 23,295, target reached normally 56% | — |
| HYPE | setups 5,937, target reached normally 55% | setups 23,074, target reached normally 56% | — |
| BNB | setups 5,769, target reached normally 55% | setups 23,153, target reached normally 55% | — |
| ZEC | setups 5,548, target reached normally 55% | setups 21,604, target reached normally 56% | — |
