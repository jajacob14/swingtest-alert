# Kalshi crypto 15-min model report
Trained 2026-12-09 02:51 ET

Model = Kalshi's own price + what it misses (quote changes, spread, volume, order flow, big-money flow, time left, session, market).
**Weeks** = trained on the older 70% of the last 3 weeks, tested on the newest 30%. **Months** = trained on the 3 weeks, tested on older months it never saw. Edge bets buy at the ask + fee when the model beats it by 4+ pts (≤70¢), held to settlement.
Order-flow coverage: 0% of rows · commodity whale events on file: 376246

| Market | Weeks test | Months test | Proven |
|---|---|---|---|
| DOGE | 598 windows · right 73% vs Kalshi 73% · logloss 0.5276 vs 0.5262 · edge bets 41: won 54%, ROI -6% | 2573 windows · right 76% vs Kalshi 76% · logloss 0.492 vs 0.4903 · edge bets 2: won 50%, ROI -13% | — |
| XRP | 598 windows · right 71% vs Kalshi 71% · logloss 0.5385 vs 0.537 · edge bets 12: won 75%, ROI +35% | 2574 windows · right 76% vs Kalshi 76% · logloss 0.4924 vs 0.4919 | — |
| ETH | 597 windows · right 75% vs Kalshi 75% · logloss 0.5019 vs 0.4971 · edge bets 45: won 53%, ROI -3% | 2577 windows · right 76% vs Kalshi 76% · logloss 0.4967 vs 0.4963 | — |
| BTC | 598 windows · right 73% vs Kalshi 73% · logloss 0.5122 vs 0.5137 · edge bets 12: won 58%, ROI +1% | 2577 windows · right 74% vs Kalshi 74% · logloss 0.5106 vs 0.5104 | — |
| SOL | 596 windows · right 73% vs Kalshi 73% · logloss 0.5226 vs 0.5214 · edge bets 9: won 33%, ROI -38% | 2578 windows · right 76% vs Kalshi 76% · logloss 0.4954 vs 0.4953 | — |
| NEAR | 598 windows · right 74% vs Kalshi 74% · logloss 0.5099 vs 0.5074 · edge bets 12: won 42%, ROI -26% | 2575 windows · right 75% vs Kalshi 75% · logloss 0.501 vs 0.5011 | — |
| HYPE | 597 windows · right 74% vs Kalshi 74% · logloss 0.5096 vs 0.5061 · edge bets 5: won 60%, ROI +29% | 2574 windows · right 75% vs Kalshi 75% · logloss 0.5085 vs 0.5079 · edge bets 1: won 0%, ROI -100% | — |
| BNB | 598 windows · right 75% vs Kalshi 76% · logloss 0.5036 vs 0.498 · edge bets 25: won 36%, ROI -36% | 2572 windows · right 75% vs Kalshi 75% · logloss 0.5031 vs 0.5021 | — |
| ZEC | 598 windows · right 75% vs Kalshi 75% · logloss 0.5033 vs 0.4993 · edge bets 3: won 0%, ROI -100% | 2421 windows · right 75% vs Kalshi 75% · logloss 0.5091 vs 0.5093 | — |

**All weeks:** 5378 windows · right 74% vs Kalshi 74% · logloss 0.5144 vs 0.5118 · edge bets 164: won 50%, ROI -10%

**All months:** 23021 windows · right 75% vs Kalshi 75% · logloss 0.5009 vs 0.5005 · edge bets 3: won 33%, ROI -40%

| Month | Result |
|---|---|
| 2026-09 | 822 windows · right 76% vs Kalshi 76% · logloss 0.4796 vs 0.4813 · edge bets 1: won 100%, ROI +108% |
| 2026-10 | 8744 windows · right 76% vs Kalshi 75% · logloss 0.4954 vs 0.4954 · edge bets 2: won 0%, ROI -100% |
| 2026-11 | 13455 windows · right 75% vs Kalshi 75% · logloss 0.5058 vs 0.505 |

Strongest signals: `tleft` -0.039, `s_ASIA` +0.026, `s_US` -0.025, `dmid5` +0.021, `sgap` +0.019

## Cheap-spike alerts
Contracts at 20¢ or less, 2-13 min left. Buy at the ask + fee, sell at 2x (at least +10¢) if the bid gets there before the close, otherwise hold to settlement. Alert when expected profit ≥ 3¢ per contract.

| Market | Weeks test | Months test | Proven |
|---|---|---|---|
| DOGE | setups 2,275, target reached normally 22% | setups 11,441, target reached normally 22% | — |
| XRP | setups 2,184, target reached normally 22% | setups 11,285, target reached normally 22% | — |
| ETH | setups 2,198, target reached normally 21% | setups 10,660, target reached normally 24% | — |
| BTC | setups 2,209, target reached normally 20% | setups 10,458, target reached normally 22% | — |
| SOL | setups 2,217, target reached normally 22% | setups 11,006, target reached normally 22% | — |
| NEAR | setups 2,282, target reached normally 21% | setups 11,021, target reached normally 22% | — |
| HYPE | setups 2,195, target reached normally 18% | setups 10,941, target reached normally 24% | — |
| BNB | setups 2,246, target reached normally 22% | setups 10,703, target reached normally 21% | — |
| ZEC | setups 2,448, target reached normally 19% | setups 10,474, target reached normally 22% | — |

**All weeks:** setups 20,254, target reached normally 21%

**All months:** setups 97,989, target reached normally 22%

## Wave alerts (buy near the low, cash out before the close)
Either side at 12-60¢ with 4-13 min left. Buy at the ask + fee, sell when the bid is 12¢ higher, otherwise hold to settlement. Alert when expected profit ≥ 3¢.

| Market | Weeks test | Months test | Proven |
|---|---|---|---|
| DOGE | setups 6,003, target reached normally 58% | setups 24,043, target reached normally 55% | — |
| XRP | setups 5,935, target reached normally 58% | setups 24,114, target reached normally 55% | — |
| ETH | setups 5,943, target reached normally 56% | setups 24,819, target reached normally 56% | — |
| BTC | setups 6,070, target reached normally 56% | setups 25,628, target reached normally 56% | — |
| SOL | setups 5,922, target reached normally 56% | setups 24,509, target reached normally 56% | — |
| NEAR | setups 5,987, target reached normally 58% | setups 24,423, target reached normally 56% | — |
| HYPE | setups 5,973, target reached normally 55% | setups 24,277, target reached normally 56% | — |
| BNB | setups 5,838, target reached normally 56% | setups 24,405, target reached normally 55% | — |
| ZEC | setups 5,658, target reached normally 55% | setups 22,791, target reached normally 56% | — |
