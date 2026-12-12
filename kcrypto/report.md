# Kalshi crypto 15-min model report
Trained 2026-12-11 22:41 ET

Model = Kalshi's own price + what it misses (quote changes, spread, volume, order flow, big-money flow, time left, session, market).
**Weeks** = trained on the older 70% of the last 3 weeks, tested on the newest 30%. **Months** = trained on the 3 weeks, tested on older months it never saw. Edge bets buy at the ask + fee when the model beats it by 4+ pts (≤70¢), held to settlement.
Order-flow coverage: 0% of rows · commodity whale events on file: 791757

| Market | Weeks test | Months test | Proven |
|---|---|---|---|
| DOGE | 597 windows · right 72% vs Kalshi 72% · logloss 0.5413 vs 0.5413 | 4695 windows · right 76% vs Kalshi 76% · logloss 0.4894 vs 0.4887 | — |
| XRP | 598 windows · right 68% vs Kalshi 68% · logloss 0.5766 vs 0.5756 · edge bets 2: won 100%, ROI +75% | 4696 windows · right 76% vs Kalshi 76% · logloss 0.4944 vs 0.4943 | — |
| ETH | 597 windows · right 74% vs Kalshi 74% · logloss 0.5222 vs 0.5217 · edge bets 1: won 0%, ROI -100% | 4695 windows · right 76% vs Kalshi 76% · logloss 0.4917 vs 0.4918 | — |
| BTC | 598 windows · right 73% vs Kalshi 73% · logloss 0.5308 vs 0.5308 · edge bets 1: won 100%, ROI +117% | 4699 windows · right 74% vs Kalshi 74% · logloss 0.5077 vs 0.5067 | — |
| SOL | 598 windows · right 70% vs Kalshi 70% · logloss 0.569 vs 0.567 · edge bets 3: won 33%, ROI -41% | 4697 windows · right 75% vs Kalshi 75% · logloss 0.496 vs 0.4955 | — |

**All weeks:** 2988 windows · right 72% vs Kalshi 72% · logloss 0.548 vs 0.5473 · edge bets 7: won 57%, ROI +5%

**All months:** 23482 windows · right 75% vs Kalshi 75% · logloss 0.4959 vs 0.4955

| Month | Result |
|---|---|
| 2026-09 | 4398 windows · right 77% vs Kalshi 77% · logloss 0.4721 vs 0.4715 |
| 2026-10 | 9530 windows · right 75% vs Kalshi 75% · logloss 0.4972 vs 0.4969 |
| 2026-11 | 9554 windows · right 75% vs Kalshi 75% · logloss 0.5059 vs 0.5055 |

Strongest signals: `s_US` -0.029, `dmid5` +0.029, `ext` +0.024, `s_ASIA` +0.021, `tleft` -0.020

## Cheap-spike alerts
Contracts at 20¢ or less, 2-13 min left. Buy at the ask + fee, sell at 2x (at least +10¢) if the bid gets there before the close, otherwise hold to settlement. Alert when expected profit ≥ 3¢ per contract.

| Market | Weeks test | Months test | Proven |
|---|---|---|---|
| DOGE | setups 2,155, target reached normally 23% | setups 20,338, target reached normally 21% | — |
| XRP | setups 2,056, target reached normally 24% | setups 20,249, target reached normally 22% | — |
| ETH | setups 2,137, target reached normally 24% | setups 19,620, target reached normally 22% | — |
| BTC | setups 2,094, target reached normally 24% | setups 18,986, target reached normally 21% | — |
| SOL | setups 2,170, target reached normally 26% | setups 19,980, target reached normally 22% | — |

**All weeks:** setups 10,612, target reached normally 24%

**All months:** setups 99,173, target reached normally 22%

## Wave alerts (buy near the low, cash out before the close)
Either side at 12-60¢ with 4-13 min left. Buy at the ask + fee, sell when the bid is 12¢ higher, otherwise hold to settlement. Alert when expected profit ≥ 3¢.

| Market | Weeks test | Months test | Proven |
|---|---|---|---|
| DOGE | setups 6,283, target reached normally 59% | setups 44,441, target reached normally 56% | — |
| XRP | setups 6,363, target reached normally 61% | setups 44,581, target reached normally 56% | — |
| ETH | setups 6,091, target reached normally 57% | setups 45,273, target reached normally 56% | — |
| BTC | setups 6,373, target reached normally 58% | setups 47,616, target reached normally 56% | — |
| SOL | setups 6,212, target reached normally 60% | setups 44,799, target reached normally 56% | — |
