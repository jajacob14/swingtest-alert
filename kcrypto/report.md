# Kalshi crypto 15-min model report
Trained 2026-12-05 01:18 ET

Model = Kalshi's own price + what it misses (quote changes, spread, volume, order flow, big-money flow, time left, session, market).
**Weeks** = trained on the older 70% of the last 3 weeks, tested on the newest 30%. **Months** = trained on the 3 weeks, tested on older months it never saw. Edge bets buy at the ask + fee when the model beats it by 4+ pts (≤70¢), held to settlement.
Order-flow coverage: 0% of rows · commodity whale events on file: 609103

| Market | Weeks test | Months test | Proven |
|---|---|---|---|
| DOGE | 598 windows · right 71% vs Kalshi 71% · logloss 0.5377 vs 0.5368 | 4260 windows · right 76% vs Kalshi 76% · logloss 0.4854 vs 0.4851 · edge bets 4: won 50%, ROI -2% | — |
| XRP | 598 windows · right 73% vs Kalshi 73% · logloss 0.517 vs 0.5152 · edge bets 1: won 100%, ROI +85% | 4259 windows · right 76% vs Kalshi 76% · logloss 0.4906 vs 0.4909 · edge bets 1: won 0%, ROI -100% | — |
| ETH | 598 windows · right 76% vs Kalshi 76% · logloss 0.4864 vs 0.4832 · edge bets 8: won 12%, ROI -75% | 4260 windows · right 76% vs Kalshi 76% · logloss 0.4873 vs 0.486 · edge bets 26: won 46%, ROI -24% | — |
| BTC | 597 windows · right 73% vs Kalshi 73% · logloss 0.5152 vs 0.5148 · edge bets 1: won 0%, ROI -100% | 4264 windows · right 74% vs Kalshi 74% · logloss 0.5069 vs 0.5057 · edge bets 10: won 60%, ROI -4% | — |
| SOL | 597 windows · right 74% vs Kalshi 74% · logloss 0.5132 vs 0.512 · edge bets 3: won 100%, ROI +90% | 4262 windows · right 76% vs Kalshi 76% · logloss 0.4939 vs 0.4929 | — |

**All weeks:** 2988 windows · right 73% vs Kalshi 73% · logloss 0.514 vs 0.5125 · edge bets 13: won 38%, ROI -25%

**All months:** 21305 windows · right 76% vs Kalshi 76% · logloss 0.4929 vs 0.4922 · edge bets 41: won 49%, ROI -19%

| Month | Result |
|---|---|
| 2026-08 | 743 windows · right 77% vs Kalshi 77% · logloss 0.4793 vs 0.4772 · edge bets 1: won 0%, ROI -100% |
| 2026-09 | 4743 windows · right 77% vs Kalshi 77% · logloss 0.4725 vs 0.4719 · edge bets 13: won 46%, ROI -25% |
| 2026-10 | 9530 windows · right 75% vs Kalshi 75% · logloss 0.4976 vs 0.4969 · edge bets 20: won 60%, ROI +2% |
| 2026-11 | 6289 windows · right 75% vs Kalshi 75% · logloss 0.5033 vs 0.5027 · edge bets 7: won 29%, ROI -54% |

Strongest signals: `sgap` +0.040, `svz` -0.037, `dmid5` +0.033, `tleft` -0.032, `kvol` -0.028

## Cheap-spike alerts
Contracts at 20¢ or less, 2-13 min left. Buy at the ask + fee, sell at 2x (at least +10¢) if the bid gets there before the close, otherwise hold to settlement. Alert when expected profit ≥ 3¢ per contract.

| Market | Weeks test | Months test | Proven |
|---|---|---|---|
| DOGE | setups 2,305, target reached normally 22% | setups 18,498, target reached normally 21% | — |
| XRP | setups 2,290, target reached normally 21% | setups 18,452, target reached normally 21% | — |
| ETH | setups 2,271, target reached normally 21% | setups 17,845, target reached normally 21% | — |
| BTC | setups 2,324, target reached normally 20% | setups 17,201, target reached normally 20% | — |
| SOL | setups 2,290, target reached normally 22% | setups 18,191, target reached normally 21% | — |

**All weeks:** setups 11,480, target reached normally 21%

**All months:** setups 90,187, target reached normally 21%

## Wave alerts (buy near the low, cash out before the close)
Either side at 12-60¢ with 4-13 min left. Buy at the ask + fee, sell when the bid is 12¢ higher, otherwise hold to settlement. Alert when expected profit ≥ 3¢.

| Market | Weeks test | Months test | Proven |
|---|---|---|---|
| DOGE | setups 5,977, target reached normally 57% | setups 40,446, target reached normally 56% | — |
| XRP | setups 5,854, target reached normally 57% | setups 40,738, target reached normally 56% | — |
| ETH | setups 5,886, target reached normally 55% | setups 41,259, target reached normally 55% | — |
| BTC | setups 6,028, target reached normally 57% | setups 43,466, target reached normally 56% | — |
| SOL | setups 5,877, target reached normally 56% | setups 40,645, target reached normally 56% | — |
