# Kalshi crypto 15-min model report
Trained 2026-12-03 23:19 ET

Model = Kalshi's own price + what it misses (quote changes, spread, volume, order flow, big-money flow, time left, session, market).
**Weeks** = trained on the older 70% of the last 3 weeks, tested on the newest 30%. **Months** = trained on the 3 weeks, tested on older months it never saw. Edge bets buy at the ask + fee when the model beats it by 4+ pts (≤70¢), held to settlement.
Order-flow coverage: 0% of rows · commodity whale events on file: 581008

| Market | Weeks test | Months test | Proven |
|---|---|---|---|
| DOGE | 598 windows · right 72% vs Kalshi 72% · logloss 0.5365 vs 0.5363 · edge bets 1: won 100%, ROI +56% | 4190 windows · right 76% vs Kalshi 76% · logloss 0.4829 vs 0.4833 · edge bets 1: won 0%, ROI -100% | — |
| XRP | 598 windows · right 72% vs Kalshi 72% · logloss 0.5185 vs 0.5163 · edge bets 3: won 67%, ROI +39% | 4189 windows · right 76% vs Kalshi 76% · logloss 0.4907 vs 0.4911 | — |
| ETH | 598 windows · right 74% vs Kalshi 75% · logloss 0.4979 vs 0.4962 · edge bets 10: won 20%, ROI -60% | 4190 windows · right 76% vs Kalshi 76% · logloss 0.4875 vs 0.4863 · edge bets 10: won 50%, ROI -16% | — |
| BTC | 598 windows · right 72% vs Kalshi 72% · logloss 0.5224 vs 0.5216 · edge bets 8: won 75%, ROI +28% | 4195 windows · right 74% vs Kalshi 74% · logloss 0.5058 vs 0.5053 · edge bets 3: won 67%, ROI -1% | — |
| SOL | 596 windows · right 74% vs Kalshi 74% · logloss 0.5126 vs 0.5122 · edge bets 5: won 100%, ROI +82% | 4193 windows · right 76% vs Kalshi 76% · logloss 0.4922 vs 0.4917 | — |

**All weeks:** 2988 windows · right 73% vs Kalshi 73% · logloss 0.5177 vs 0.5166 · edge bets 27: won 59%, ROI +10%

**All months:** 20957 windows · right 76% vs Kalshi 76% · logloss 0.4919 vs 0.4916 · edge bets 14: won 50%, ROI -18%

| Month | Result |
|---|---|
| 2026-08 | 915 windows · right 76% vs Kalshi 76% · logloss 0.4807 vs 0.4796 |
| 2026-09 | 4743 windows · right 77% vs Kalshi 77% · logloss 0.4722 vs 0.4719 · edge bets 4: won 25%, ROI -57% |
| 2026-10 | 9530 windows · right 75% vs Kalshi 75% · logloss 0.4971 vs 0.4969 · edge bets 9: won 56%, ROI -9% |
| 2026-11 | 5769 windows · right 75% vs Kalshi 75% · logloss 0.5018 vs 0.5015 · edge bets 1: won 100%, ROI +52% |

Strongest signals: `sgap` +0.047, `dmid5` +0.033, `tleft` -0.032, `kvol` -0.025, `s_US` -0.023

## Cheap-spike alerts
Contracts at 20¢ or less, 2-13 min left. Buy at the ask + fee, sell at 2x (at least +10¢) if the bid gets there before the close, otherwise hold to settlement. Alert when expected profit ≥ 3¢ per contract.

| Market | Weeks test | Months test | Proven |
|---|---|---|---|
| DOGE | setups 2,287, target reached normally 24% | setups 18,214, target reached normally 21% | — |
| XRP | setups 2,337, target reached normally 22% | setups 18,143, target reached normally 21% | — |
| ETH | setups 2,268, target reached normally 22% | setups 17,580, target reached normally 21% | — |
| BTC | setups 2,310, target reached normally 22% | setups 16,925, target reached normally 20% | — |
| SOL | setups 2,302, target reached normally 22% | setups 17,904, target reached normally 21% | — |

**All weeks:** setups 11,504, target reached normally 22%

**All months:** setups 88,766, target reached normally 21%

## Wave alerts (buy near the low, cash out before the close)
Either side at 12-60¢ with 4-13 min left. Buy at the ask + fee, sell when the bid is 12¢ higher, otherwise hold to settlement. Alert when expected profit ≥ 3¢.

| Market | Weeks test | Months test | Proven |
|---|---|---|---|
| DOGE | setups 6,018, target reached normally 57% | setups 39,769, target reached normally 56% | — |
| XRP | setups 5,899, target reached normally 58% | setups 40,115, target reached normally 56% | — |
| ETH | setups 5,978, target reached normally 56% | setups 40,560, target reached normally 55% | — |
| BTC | setups 6,247, target reached normally 58% | setups 42,863, target reached normally 56% | — |
| SOL | setups 5,913, target reached normally 56% | setups 39,966, target reached normally 56% | — |
