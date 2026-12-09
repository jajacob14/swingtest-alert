# Kalshi crypto 15-min model report
Trained 2026-12-09 13:05 ET

Model = Kalshi's own price + what it misses (quote changes, spread, volume, order flow, big-money flow, time left, session, market).
**Weeks** = trained on the older 70% of the last 3 weeks, tested on the newest 30%. **Months** = trained on the 3 weeks, tested on older months it never saw. Edge bets buy at the ask + fee when the model beats it by 4+ pts (≤70¢), held to settlement.
Order-flow coverage: 0% of rows · commodity whale events on file: 729209

| Market | Weeks test | Months test | Proven |
|---|---|---|---|
| DOGE | 598 windows · right 73% vs Kalshi 73% · logloss 0.5189 vs 0.5194 · edge bets 1: won 0%, ROI -100% | 4550 windows · right 76% vs Kalshi 76% · logloss 0.4896 vs 0.4882 | — |
| XRP | 598 windows · right 72% vs Kalshi 72% · logloss 0.5287 vs 0.5297 · edge bets 1: won 100%, ROI +72% | 4550 windows · right 76% vs Kalshi 76% · logloss 0.4919 vs 0.4917 | — |
| ETH | 597 windows · right 76% vs Kalshi 76% · logloss 0.4937 vs 0.4932 | 4550 windows · right 76% vs Kalshi 76% · logloss 0.4894 vs 0.4892 | — |
| BTC | 598 windows · right 74% vs Kalshi 73% · logloss 0.5165 vs 0.5169 · edge bets 1: won 100%, ROI +117% | 4554 windows · right 74% vs Kalshi 75% · logloss 0.5062 vs 0.5046 | — |
| SOL | 597 windows · right 73% vs Kalshi 73% · logloss 0.5239 vs 0.524 · edge bets 1: won 0%, ROI -100% | 4552 windows · right 76% vs Kalshi 76% · logloss 0.495 vs 0.4942 | — |

**All weeks:** 2988 windows · right 74% vs Kalshi 73% · logloss 0.5164 vs 0.5167 · edge bets 4: won 50%, ROI -7%

**All months:** 22756 windows · right 76% vs Kalshi 76% · logloss 0.4945 vs 0.4936

| Month | Result |
|---|---|
| 2026-08 | 39 windows · right 78% vs Kalshi 79% · logloss 0.4843 vs 0.4825 |
| 2026-09 | 4743 windows · right 77% vs Kalshi 77% · logloss 0.473 vs 0.4719 |
| 2026-10 | 9530 windows · right 75% vs Kalshi 75% · logloss 0.4975 vs 0.4969 |
| 2026-11 | 8444 windows · right 75% vs Kalshi 75% · logloss 0.5036 vs 0.5026 |

Strongest signals: `dmid5` +0.037, `s_US` -0.029, `s_ASIA` +0.028, `tleft` -0.025, `sgap` +0.021

## Cheap-spike alerts
Contracts at 20¢ or less, 2-13 min left. Buy at the ask + fee, sell at 2x (at least +10¢) if the bid gets there before the close, otherwise hold to settlement. Alert when expected profit ≥ 3¢ per contract.

| Market | Weeks test | Months test | Proven |
|---|---|---|---|
| DOGE | setups 2,259, target reached normally 21% | setups 19,785, target reached normally 21% | — |
| XRP | setups 2,166, target reached normally 21% | setups 19,693, target reached normally 21% | — |
| ETH | setups 2,195, target reached normally 20% | setups 19,066, target reached normally 22% | — |
| BTC | setups 2,195, target reached normally 20% | setups 18,390, target reached normally 20% | — |
| SOL | setups 2,191, target reached normally 21% | setups 19,431, target reached normally 22% | — |

**All weeks:** setups 11,006, target reached normally 20%

**All months:** setups 96,365, target reached normally 21%

## Wave alerts (buy near the low, cash out before the close)
Either side at 12-60¢ with 4-13 min left. Buy at the ask + fee, sell when the bid is 12¢ higher, otherwise hold to settlement. Alert when expected profit ≥ 3¢.

| Market | Weeks test | Months test | Proven |
|---|---|---|---|
| DOGE | setups 6,031, target reached normally 58% | setups 43,021, target reached normally 56% | — |
| XRP | setups 6,002, target reached normally 57% | setups 43,277, target reached normally 55% | — |
| ETH | setups 5,938, target reached normally 55% | setups 43,811, target reached normally 55% | — |
| BTC | setups 6,113, target reached normally 55% | setups 46,232, target reached normally 56% | — |
| SOL | setups 6,044, target reached normally 57% | setups 43,420, target reached normally 56% | — |
