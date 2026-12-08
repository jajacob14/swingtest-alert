# Kalshi crypto 15-min model report
Trained 2026-12-08 18:10 ET

Model = Kalshi's own price + what it misses (quote changes, spread, volume, order flow, big-money flow, time left, session, market).
**Weeks** = trained on the older 70% of the last 3 weeks, tested on the newest 30%. **Months** = trained on the 3 weeks, tested on older months it never saw. Edge bets buy at the ask + fee when the model beats it by 4+ pts (≤70¢), held to settlement.
Order-flow coverage: 0% of rows · commodity whale events on file: 366567

| Market | Weeks test | Months test | Proven |
|---|---|---|---|
| DOGE | 598 windows · right 73% vs Kalshi 73% · logloss 0.5263 vs 0.5248 · edge bets 44: won 55%, ROI -3% | 2538 windows · right 76% vs Kalshi 76% · logloss 0.4914 vs 0.4904 · edge bets 1: won 100%, ROI +108% | — |
| XRP | 598 windows · right 71% vs Kalshi 71% · logloss 0.5358 vs 0.5331 · edge bets 17: won 59%, ROI +1% | 2539 windows · right 76% vs Kalshi 76% · logloss 0.4912 vs 0.4908 | — |
| ETH | 598 windows · right 76% vs Kalshi 76% · logloss 0.4994 vs 0.4945 · edge bets 41: won 54%, ROI -6% | 2542 windows · right 75% vs Kalshi 76% · logloss 0.4976 vs 0.4973 | — |
| BTC | 598 windows · right 73% vs Kalshi 73% · logloss 0.515 vs 0.5153 · edge bets 13: won 46%, ROI -21% | 2542 windows · right 74% vs Kalshi 74% · logloss 0.5107 vs 0.511 | — |
| SOL | 597 windows · right 73% vs Kalshi 74% · logloss 0.516 vs 0.5153 · edge bets 11: won 46%, ROI -15% | 2543 windows · right 76% vs Kalshi 75% · logloss 0.4957 vs 0.4957 | — |
| NEAR | 597 windows · right 74% vs Kalshi 74% · logloss 0.5134 vs 0.5111 · edge bets 18: won 50%, ROI -10% | 2540 windows · right 75% vs Kalshi 75% · logloss 0.5017 vs 0.502 | — |
| HYPE | 598 windows · right 74% vs Kalshi 74% · logloss 0.511 vs 0.508 · edge bets 16: won 38%, ROI -32% | 2539 windows · right 75% vs Kalshi 75% · logloss 0.5079 vs 0.5074 · edge bets 1: won 0%, ROI -100% | — |
| BNB | 598 windows · right 75% vs Kalshi 75% · logloss 0.506 vs 0.4998 · edge bets 33: won 39%, ROI -30% | 2537 windows · right 75% vs Kalshi 75% · logloss 0.5032 vs 0.5025 | — |
| ZEC | 597 windows · right 74% vs Kalshi 74% · logloss 0.5104 vs 0.506 · edge bets 5: won 40%, ROI -23% | 2386 windows · right 75% vs Kalshi 75% · logloss 0.5091 vs 0.5093 | — |

**All weeks:** 5379 windows · right 74% vs Kalshi 74% · logloss 0.5148 vs 0.512 · edge bets 198: won 49%, ROI -13%

**All months:** 22706 windows · right 75% vs Kalshi 75% · logloss 0.5009 vs 0.5007 · edge bets 2: won 50%, ROI +1%

| Month | Result |
|---|---|
| 2026-09 | 822 windows · right 76% vs Kalshi 76% · logloss 0.4795 vs 0.4813 · edge bets 1: won 100%, ROI +108% |
| 2026-10 | 8744 windows · right 76% vs Kalshi 75% · logloss 0.4952 vs 0.4954 · edge bets 1: won 0%, ROI -100% |
| 2026-11 | 13140 windows · right 75% vs Kalshi 75% · logloss 0.5061 vs 0.5054 |

Strongest signals: `tleft` -0.039, `sgap` +0.026, `s_ASIA` +0.024, `s_US` -0.024, `dmid5` +0.021

## Cheap-spike alerts
Contracts at 20¢ or less, 2-13 min left. Buy at the ask + fee, sell at 2x (at least +10¢) if the bid gets there before the close, otherwise hold to settlement. Alert when expected profit ≥ 3¢ per contract.

| Market | Weeks test | Months test | Proven |
|---|---|---|---|
| DOGE | setups 2,296, target reached normally 22% | setups 11,297, target reached normally 22% | — |
| XRP | setups 2,187, target reached normally 22% | setups 11,131, target reached normally 22% | — |
| ETH | setups 2,222, target reached normally 20% | setups 10,499, target reached normally 24% | — |
| BTC | setups 2,227, target reached normally 20% | setups 10,309, target reached normally 22% | — |
| SOL | setups 2,216, target reached normally 21% | setups 10,835, target reached normally 22% | — |
| NEAR | setups 2,300, target reached normally 22% | setups 10,817, target reached normally 22% | — |
| HYPE | setups 2,221, target reached normally 19% | setups 10,782, target reached normally 24% | — |
| BNB | setups 2,256, target reached normally 22% | setups 10,551, target reached normally 21% | — |
| ZEC | setups 2,447, target reached normally 20% | setups 10,315, target reached normally 22% | — |

**All weeks:** setups 20,372, target reached normally 21%

**All months:** setups 96,536, target reached normally 22%

## Wave alerts (buy near the low, cash out before the close)
Either side at 12-60¢ with 4-13 min left. Buy at the ask + fee, sell when the bid is 12¢ higher, otherwise hold to settlement. Alert when expected profit ≥ 3¢.

| Market | Weeks test | Months test | Proven |
|---|---|---|---|
| DOGE | setups 5,971, target reached normally 58% | setups 23,702, target reached normally 55% | — |
| XRP | setups 5,912, target reached normally 58% | setups 23,794, target reached normally 55% | — |
| ETH | setups 5,965, target reached normally 56% | setups 24,521, target reached normally 56% | — |
| BTC | setups 6,072, target reached normally 56% | setups 25,282, target reached normally 56% | — |
| SOL | setups 5,938, target reached normally 56% | setups 24,183, target reached normally 56% | — |
| NEAR | setups 5,939, target reached normally 58% | setups 24,150, target reached normally 56% | — |
| HYPE | setups 5,999, target reached normally 55% | setups 23,958, target reached normally 56% | — |
| BNB | setups 5,859, target reached normally 56% | setups 24,064, target reached normally 55% | — |
| ZEC | setups 5,668, target reached normally 56% | setups 22,471, target reached normally 56% | — |
