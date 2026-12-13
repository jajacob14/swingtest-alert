# Kalshi crypto 15-min model report
Trained 2026-12-12 21:43 ET

Model = Kalshi's own price + what it misses (quote changes, spread, volume, order flow, big-money flow, time left, session, market).
**Weeks** = trained on the older 70% of the last 3 weeks, tested on the newest 30%. **Months** = trained on the 3 weeks, tested on older months it never saw. Edge bets buy at the ask + fee when the model beats it by 4+ pts (≤70¢), held to settlement.
Order-flow coverage: 0% of rows · commodity whale events on file: 815925

| Market | Weeks test | Months test | Proven |
|---|---|---|---|
| DOGE | 598 windows · right 71% vs Kalshi 71% · logloss 0.5449 vs 0.5464 · edge bets 3: won 33%, ROI -37% | 4759 windows · right 76% vs Kalshi 76% · logloss 0.49 vs 0.4886 · edge bets 1: won 0%, ROI -100% | — |
| XRP | 598 windows · right 69% vs Kalshi 69% · logloss 0.5613 vs 0.5619 · edge bets 1: won 100%, ROI +72% | 4760 windows · right 76% vs Kalshi 76% · logloss 0.4937 vs 0.4935 · edge bets 2: won 50%, ROI +0% | — |
| ETH | 597 windows · right 74% vs Kalshi 74% · logloss 0.5236 vs 0.5242 | 4759 windows · right 76% vs Kalshi 76% · logloss 0.4919 vs 0.4917 | — |
| BTC | 598 windows · right 74% vs Kalshi 73% · logloss 0.518 vs 0.5201 · edge bets 1: won 100%, ROI +61% | 4763 windows · right 74% vs Kalshi 74% · logloss 0.5104 vs 0.5076 · edge bets 48: won 44%, ROI -25% | — |
| SOL | 597 windows · right 71% vs Kalshi 71% · logloss 0.5581 vs 0.557 · edge bets 2: won 50%, ROI -6% | 4761 windows · right 75% vs Kalshi 75% · logloss 0.4954 vs 0.4944 | — |

**All weeks:** 2988 windows · right 72% vs Kalshi 72% · logloss 0.5411 vs 0.5418 · edge bets 7: won 57%, ROI +4%

**All months:** 23802 windows · right 75% vs Kalshi 75% · logloss 0.4964 vs 0.4952 · edge bets 51: won 43%, ROI -26%

| Month | Result |
|---|---|
| 2026-09 | 4258 windows · right 77% vs Kalshi 77% · logloss 0.4714 vs 0.4701 · edge bets 9: won 33%, ROI -42% |
| 2026-10 | 9530 windows · right 75% vs Kalshi 75% · logloss 0.4978 vs 0.4969 · edge bets 24: won 46%, ROI -20% |
| 2026-11 | 10014 windows · right 75% vs Kalshi 75% · logloss 0.5059 vs 0.5047 · edge bets 18: won 44%, ROI -24% |

Strongest signals: `s_US` -0.032, `dmid5` +0.029, `s_ASIA` +0.025, `svz` -0.018, `tleft` -0.018

## Cheap-spike alerts
Contracts at 20¢ or less, 2-13 min left. Buy at the ask + fee, sell at 2x (at least +10¢) if the bid gets there before the close, otherwise hold to settlement. Alert when expected profit ≥ 3¢ per contract.

| Market | Weeks test | Months test | Proven |
|---|---|---|---|
| DOGE | setups 2,085, target reached normally 21% | setups 20,603, target reached normally 21% | — |
| XRP | setups 2,039, target reached normally 23% | setups 20,552, target reached normally 22% | — |
| ETH | setups 2,110, target reached normally 24% | setups 19,855, target reached normally 22% | — |
| BTC | setups 2,051, target reached normally 23% | setups 19,211, target reached normally 21% | — |
| SOL | setups 2,170, target reached normally 26% | setups 20,236, target reached normally 21% | — |

**All weeks:** setups 10,455, target reached normally 23%

**All months:** setups 100,457, target reached normally 22%

## Wave alerts (buy near the low, cash out before the close)
Either side at 12-60¢ with 4-13 min left. Buy at the ask + fee, sell when the bid is 12¢ higher, otherwise hold to settlement. Alert when expected profit ≥ 3¢.

| Market | Weeks test | Months test | Proven |
|---|---|---|---|
| DOGE | setups 6,387, target reached normally 59% | setups 45,039, target reached normally 56% | — |
| XRP | setups 6,425, target reached normally 60% | setups 45,122, target reached normally 56% | — |
| ETH | setups 6,222, target reached normally 58% | setups 45,945, target reached normally 56% | — |
| BTC | setups 6,519, target reached normally 58% | setups 48,337, target reached normally 56% | — |
| SOL | setups 6,261, target reached normally 60% | setups 45,421, target reached normally 56% | — |
