# Kalshi crypto 15-min model report
Trained 2026-12-03 15:04 ET

Model = Kalshi's own price + what it misses (quote changes, spread, volume, order flow, big-money flow, time left, session, market).
**Weeks** = trained on the older 70% of the last 3 weeks, tested on the newest 30%. **Months** = trained on the 3 weeks, tested on older months it never saw. Edge bets buy at the ask + fee when the model beats it by 4+ pts (≤70¢), held to settlement.
Order-flow coverage: 0% of rows · commodity whale events on file: 571593

| Market | Weeks test | Months test | Proven |
|---|---|---|---|
| DOGE | 598 windows · right 72% vs Kalshi 72% · logloss 0.5337 vs 0.5337 · edge bets 2: won 50%, ROI -14% | 4168 windows · right 76% vs Kalshi 76% · logloss 0.4823 vs 0.4828 · edge bets 1: won 0%, ROI -100% | — |
| XRP | 598 windows · right 72% vs Kalshi 72% · logloss 0.5242 vs 0.522 · edge bets 3: won 67%, ROI +39% | 4167 windows · right 76% vs Kalshi 76% · logloss 0.4906 vs 0.491 | — |
| ETH | 598 windows · right 74% vs Kalshi 74% · logloss 0.5031 vs 0.5016 · edge bets 10: won 20%, ROI -60% | 4168 windows · right 76% vs Kalshi 76% · logloss 0.4872 vs 0.4863 · edge bets 6: won 50%, ROI -15% | — |
| BTC | 598 windows · right 72% vs Kalshi 72% · logloss 0.5291 vs 0.5278 · edge bets 10: won 70%, ROI +18% | 4173 windows · right 74% vs Kalshi 74% · logloss 0.5064 vs 0.5059 · edge bets 4: won 50%, ROI -19% | — |
| SOL | 596 windows · right 74% vs Kalshi 74% · logloss 0.5138 vs 0.514 · edge bets 7: won 100%, ROI +80% | 4171 windows · right 76% vs Kalshi 76% · logloss 0.4921 vs 0.4915 | — |

**All weeks:** 2988 windows · right 73% vs Kalshi 73% · logloss 0.5209 vs 0.5199 · edge bets 32: won 59%, ROI +9%

**All months:** 20847 windows · right 76% vs Kalshi 76% · logloss 0.4918 vs 0.4916 · edge bets 11: won 46%, ROI -24%

| Month | Result |
|---|---|
| 2026-08 | 970 windows · right 76% vs Kalshi 76% · logloss 0.48 vs 0.4789 |
| 2026-09 | 4743 windows · right 77% vs Kalshi 77% · logloss 0.4722 vs 0.4719 · edge bets 3: won 0%, ROI -100% |
| 2026-10 | 9530 windows · right 75% vs Kalshi 75% · logloss 0.497 vs 0.4969 · edge bets 7: won 57%, ROI -3% |
| 2026-11 | 5604 windows · right 75% vs Kalshi 75% · logloss 0.5021 vs 0.502 · edge bets 1: won 100%, ROI +52% |

Strongest signals: `sgap` +0.052, `dmid5` +0.035, `tleft` -0.031, `s_US` -0.025, `kvol` -0.024

## Cheap-spike alerts
Contracts at 20¢ or less, 2-13 min left. Buy at the ask + fee, sell at 2x (at least +10¢) if the bid gets there before the close, otherwise hold to settlement. Alert when expected profit ≥ 3¢ per contract.

| Market | Weeks test | Months test | Proven |
|---|---|---|---|
| DOGE | setups 2,296, target reached normally 23% | setups 18,125, target reached normally 21% | — |
| XRP | setups 2,323, target reached normally 22% | setups 18,047, target reached normally 21% | — |
| ETH | setups 2,270, target reached normally 22% | setups 17,506, target reached normally 21% | — |
| BTC | setups 2,299, target reached normally 22% | setups 16,842, target reached normally 20% | — |
| SOL | setups 2,322, target reached normally 23% | setups 17,822, target reached normally 21% | — |

**All weeks:** setups 11,510, target reached normally 22%

**All months:** setups 88,342, target reached normally 21%

## Wave alerts (buy near the low, cash out before the close)
Either side at 12-60¢ with 4-13 min left. Buy at the ask + fee, sell when the bid is 12¢ higher, otherwise hold to settlement. Alert when expected profit ≥ 3¢.

| Market | Weeks test | Months test | Proven |
|---|---|---|---|
| DOGE | setups 6,027, target reached normally 57% | setups 39,537, target reached normally 56% | — |
| XRP | setups 5,953, target reached normally 58% | setups 39,899, target reached normally 56% | — |
| ETH | setups 5,987, target reached normally 56% | setups 40,316, target reached normally 55% | — |
| BTC | setups 6,265, target reached normally 59% | setups 42,640, target reached normally 56% | — |
| SOL | setups 5,944, target reached normally 56% | setups 39,747, target reached normally 56% | — |
