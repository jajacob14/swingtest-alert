# Kalshi crypto 15-min model report
Trained 2026-12-12 10:12 ET

Model = Kalshi's own price + what it misses (quote changes, spread, volume, order flow, big-money flow, time left, session, market).
**Weeks** = trained on the older 70% of the last 3 weeks, tested on the newest 30%. **Months** = trained on the 3 weeks, tested on older months it never saw. Edge bets buy at the ask + fee when the model beats it by 4+ pts (≤70¢), held to settlement.
Order-flow coverage: 0% of rows · commodity whale events on file: 803188

| Market | Weeks test | Months test | Proven |
|---|---|---|---|
| DOGE | 598 windows · right 72% vs Kalshi 72% · logloss 0.5383 vs 0.5389 · edge bets 1: won 0%, ROI -100% | 4728 windows · right 76% vs Kalshi 76% · logloss 0.4905 vs 0.4894 | — |
| XRP | 598 windows · right 69% vs Kalshi 69% · logloss 0.5619 vs 0.5624 · edge bets 1: won 100%, ROI +72% | 4729 windows · right 76% vs Kalshi 76% · logloss 0.4943 vs 0.4941 | — |
| ETH | 597 windows · right 74% vs Kalshi 74% · logloss 0.5231 vs 0.5232 | 4728 windows · right 76% vs Kalshi 76% · logloss 0.4918 vs 0.4919 | — |
| BTC | 598 windows · right 73% vs Kalshi 73% · logloss 0.5249 vs 0.5265 · edge bets 1: won 100%, ROI +117% | 4733 windows · right 74% vs Kalshi 74% · logloss 0.5086 vs 0.5071 | — |
| SOL | 597 windows · right 70% vs Kalshi 71% · logloss 0.5645 vs 0.5635 · edge bets 1: won 0%, ROI -100% | 4731 windows · right 75% vs Kalshi 75% · logloss 0.4964 vs 0.4956 | — |

**All weeks:** 2988 windows · right 72% vs Kalshi 72% · logloss 0.5425 vs 0.5428 · edge bets 4: won 50%, ROI -9%

**All months:** 23649 windows · right 75% vs Kalshi 75% · logloss 0.4964 vs 0.4957

| Month | Result |
|---|---|
| 2026-09 | 4335 windows · right 77% vs Kalshi 77% · logloss 0.4724 vs 0.4716 |
| 2026-10 | 9530 windows · right 75% vs Kalshi 75% · logloss 0.4974 vs 0.4969 |
| 2026-11 | 9784 windows · right 75% vs Kalshi 75% · logloss 0.5064 vs 0.5056 |

Strongest signals: `s_US` -0.031, `dmid5` +0.028, `s_ASIA` +0.022, `ext` +0.020, `tleft` -0.018

## Cheap-spike alerts
Contracts at 20¢ or less, 2-13 min left. Buy at the ask + fee, sell at 2x (at least +10¢) if the bid gets there before the close, otherwise hold to settlement. Alert when expected profit ≥ 3¢ per contract.

| Market | Weeks test | Months test | Proven |
|---|---|---|---|
| DOGE | setups 2,125, target reached normally 21% | setups 20,467, target reached normally 21% | — |
| XRP | setups 2,039, target reached normally 24% | setups 20,413, target reached normally 22% | — |
| ETH | setups 2,139, target reached normally 24% | setups 19,744, target reached normally 22% | — |
| BTC | setups 2,087, target reached normally 24% | setups 19,114, target reached normally 21% | — |
| SOL | setups 2,180, target reached normally 26% | setups 20,113, target reached normally 22% | — |

**All weeks:** setups 10,570, target reached normally 24%

**All months:** setups 99,851, target reached normally 22%

## Wave alerts (buy near the low, cash out before the close)
Either side at 12-60¢ with 4-13 min left. Buy at the ask + fee, sell when the bid is 12¢ higher, otherwise hold to settlement. Alert when expected profit ≥ 3¢.

| Market | Weeks test | Months test | Proven |
|---|---|---|---|
| DOGE | setups 6,342, target reached normally 59% | setups 44,732, target reached normally 56% | — |
| XRP | setups 6,381, target reached normally 60% | setups 44,821, target reached normally 56% | — |
| ETH | setups 6,160, target reached normally 58% | setups 45,599, target reached normally 56% | — |
| BTC | setups 6,397, target reached normally 58% | setups 47,968, target reached normally 56% | — |
| SOL | setups 6,215, target reached normally 60% | setups 45,116, target reached normally 56% | — |
