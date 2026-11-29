# Kalshi crypto 15-min model report
Trained 2026-11-29 01:53 ET

Model = Kalshi's own price + what it misses (quote changes, spread, volume, order flow, big-money flow, time left, session, market).
**Weeks** = trained on the older 70% of the last 3 weeks, tested on the newest 30%. **Months** = trained on the 3 weeks, tested on older months it never saw. Edge bets buy at the ask + fee when the model beats it by 4+ pts (≤70¢), held to settlement.
Order-flow coverage: 0% of rows · commodity whale events on file: 461667

| Market | Weeks test | Months test | Proven |
|---|---|---|---|
| DOGE | 597 windows · right 72% vs Kalshi 72% · logloss 0.5401 vs 0.5403 · edge bets 19: won 32%, ROI -42% | 3838 windows · right 76% vs Kalshi 76% · logloss 0.4787 vs 0.48 · edge bets 3: won 67%, ROI +14% | — |
| XRP | 598 windows · right 72% vs Kalshi 72% · logloss 0.534 vs 0.5334 · edge bets 8: won 50%, ROI -12% | 3837 windows · right 76% vs Kalshi 76% · logloss 0.4867 vs 0.4869 · edge bets 3: won 67%, ROI +7% | — |
| ETH | 597 windows · right 74% vs Kalshi 74% · logloss 0.5232 vs 0.5218 · edge bets 19: won 53%, ROI -2% | 3840 windows · right 76% vs Kalshi 77% · logloss 0.482 vs 0.481 · edge bets 6: won 17%, ROI -67% | — |
| BTC | 598 windows · right 73% vs Kalshi 73% · logloss 0.5296 vs 0.5278 · edge bets 24: won 46%, ROI -19% | 3889 windows · right 74% vs Kalshi 74% · logloss 0.5059 vs 0.5063 · edge bets 5: won 40%, ROI -30% | — |
| SOL | 598 windows · right 75% vs Kalshi 75% · logloss 0.5086 vs 0.5098 · edge bets 17: won 65%, ROI +23% | 3840 windows · right 76% vs Kalshi 76% · logloss 0.4889 vs 0.4891 | — |

**All weeks:** 2988 windows · right 73% vs Kalshi 73% · logloss 0.5271 vs 0.5266 · edge bets 87: won 48%, ROI -12%

**All months:** 19244 windows · right 76% vs Kalshi 76% · logloss 0.4886 vs 0.4888 · edge bets 17: won 41%, ROI -26%

| Month | Result |
|---|---|
| 2026-08 | 1511 windows · right 78% vs Kalshi 78% · logloss 0.4638 vs 0.4639 · edge bets 2: won 50%, ROI -3% |
| 2026-09 | 4743 windows · right 77% vs Kalshi 77% · logloss 0.4718 vs 0.4719 · edge bets 7: won 43%, ROI -28% |
| 2026-10 | 9530 windows · right 75% vs Kalshi 75% · logloss 0.4968 vs 0.4969 · edge bets 6: won 33%, ROI -40% |
| 2026-11 | 3460 windows · right 75% vs Kalshi 75% · logloss 0.5006 vs 0.5014 · edge bets 2: won 50%, ROI -2% |

Strongest signals: `sgap` +0.052, `dmid5` +0.035, `s_EU` +0.031, `s_US` -0.023, `tleft` -0.022

## Cheap-spike alerts
Contracts at 20¢ or less, 2-13 min left. Buy at the ask + fee, sell at 2x (at least +10¢) if the bid gets there before the close, otherwise hold to settlement. Alert when expected profit ≥ 3¢ per contract.

| Market | Weeks test | Months test | Proven |
|---|---|---|---|
| DOGE | setups 2,265, target reached normally 25% | setups 16,604, target reached normally 20% | — |
| XRP | setups 2,479, target reached normally 25% | setups 16,623, target reached normally 21% | — |
| ETH | setups 2,340, target reached normally 22% | setups 16,185, target reached normally 20% | — |
| BTC | setups 2,264, target reached normally 23% | setups 15,557, target reached normally 20% | — |
| SOL | setups 2,424, target reached normally 23% | setups 16,389, target reached normally 21% | — |

**All weeks:** setups 11,772, target reached normally 24%

**All months:** setups 81,358, target reached normally 20%

## Wave alerts (buy near the low, cash out before the close)
Either side at 12-60¢ with 4-13 min left. Buy at the ask + fee, sell when the bid is 12¢ higher, otherwise hold to settlement. Alert when expected profit ≥ 3¢.

| Market | Weeks test | Months test | Proven |
|---|---|---|---|
| DOGE | setups 6,260, target reached normally 59% | setups 36,600, target reached normally 55% | — |
| XRP | setups 5,900, target reached normally 59% | setups 36,935, target reached normally 56% | — |
| ETH | setups 6,104, target reached normally 57% | setups 37,191, target reached normally 55% | — |
| BTC | setups 6,289, target reached normally 58% | setups 40,139, target reached normally 56% | — |
| SOL | setups 6,013, target reached normally 56% | setups 36,731, target reached normally 56% | — |
