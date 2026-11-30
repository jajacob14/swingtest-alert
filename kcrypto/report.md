# Kalshi crypto 15-min model report
Trained 2026-11-30 12:22 ET

Model = Kalshi's own price + what it misses (quote changes, spread, volume, order flow, big-money flow, time left, session, market).
**Weeks** = trained on the older 70% of the last 3 weeks, tested on the newest 30%. **Months** = trained on the 3 weeks, tested on older months it never saw. Edge bets buy at the ask + fee when the model beats it by 4+ pts (≤70¢), held to settlement.
Order-flow coverage: 0% of rows · commodity whale events on file: 494069

| Market | Weeks test | Months test | Proven |
|---|---|---|---|
| DOGE | 597 windows · right 72% vs Kalshi 72% · logloss 0.5342 vs 0.5356 · edge bets 22: won 46%, ROI -20% | 3976 windows · right 76% vs Kalshi 76% · logloss 0.4795 vs 0.4808 | — |
| XRP | 597 windows · right 72% vs Kalshi 73% · logloss 0.5217 vs 0.5194 · edge bets 10: won 30%, ROI -41% | 3975 windows · right 76% vs Kalshi 76% · logloss 0.4881 vs 0.4882 · edge bets 1: won 100%, ROI +41% | — |
| ETH | 598 windows · right 73% vs Kalshi 73% · logloss 0.5235 vs 0.5221 · edge bets 19: won 37%, ROI -32% | 3977 windows · right 76% vs Kalshi 76% · logloss 0.4834 vs 0.483 | — |
| BTC | 598 windows · right 73% vs Kalshi 73% · logloss 0.528 vs 0.5242 · edge bets 60: won 43%, ROI -22% | 3981 windows · right 74% vs Kalshi 74% · logloss 0.5051 vs 0.5054 · edge bets 9: won 44%, ROI -27% | — |
| SOL | 598 windows · right 74% vs Kalshi 74% · logloss 0.5039 vs 0.504 · edge bets 15: won 73%, ROI +38% | 3978 windows · right 76% vs Kalshi 76% · logloss 0.4916 vs 0.4917 · edge bets 2: won 100%, ROI +92% | — |

**All weeks:** 2988 windows · right 73% vs Kalshi 73% · logloss 0.5223 vs 0.5211 · edge bets 126: won 45%, ROI -18%

**All months:** 19887 windows · right 76% vs Kalshi 76% · logloss 0.4896 vs 0.4899 · edge bets 12: won 58%, ROI -3%

| Month | Result |
|---|---|
| 2026-08 | 1465 windows · right 78% vs Kalshi 78% · logloss 0.4647 vs 0.4646 |
| 2026-09 | 4743 windows · right 77% vs Kalshi 77% · logloss 0.4718 vs 0.4719 · edge bets 5: won 100%, ROI +67% |
| 2026-10 | 9530 windows · right 75% vs Kalshi 75% · logloss 0.4966 vs 0.4969 · edge bets 3: won 33%, ROI -39% |
| 2026-11 | 4149 windows · right 75% vs Kalshi 75% · logloss 0.5035 vs 0.5042 · edge bets 4: won 25%, ROI -62% |

Strongest signals: `sgap` +0.049, `dmid5` +0.040, `s_US` -0.030, `s_EU` +0.028, `tleft` -0.021

## Cheap-spike alerts
Contracts at 20¢ or less, 2-13 min left. Buy at the ask + fee, sell at 2x (at least +10¢) if the bid gets there before the close, otherwise hold to settlement. Alert when expected profit ≥ 3¢ per contract.

| Market | Weeks test | Months test | Proven |
|---|---|---|---|
| DOGE | setups 2,280, target reached normally 22% | setups 17,213, target reached normally 20% | — |
| XRP | setups 2,448, target reached normally 24% | setups 17,225, target reached normally 21% | — |
| ETH | setups 2,235, target reached normally 22% | setups 16,752, target reached normally 20% | — |
| BTC | setups 2,246, target reached normally 21% | setups 15,972, target reached normally 20% | — |
| SOL | setups 2,421, target reached normally 22% | setups 16,946, target reached normally 21% | — |

**All weeks:** setups 11,630, target reached normally 22%

**All months:** setups 84,108, target reached normally 20%

## Wave alerts (buy near the low, cash out before the close)
Either side at 12-60¢ with 4-13 min left. Buy at the ask + fee, sell when the bid is 12¢ higher, otherwise hold to settlement. Alert when expected profit ≥ 3¢.

| Market | Weeks test | Months test | Proven |
|---|---|---|---|
| DOGE | setups 6,238, target reached normally 59% | setups 37,882, target reached normally 55% | — |
| XRP | setups 5,893, target reached normally 59% | setups 38,177, target reached normally 56% | — |
| ETH | setups 6,116, target reached normally 58% | setups 38,538, target reached normally 55% | — |
| BTC | setups 6,371, target reached normally 57% | setups 40,949, target reached normally 56% | — |
| SOL | setups 6,008, target reached normally 56% | setups 38,040, target reached normally 56% | — |
