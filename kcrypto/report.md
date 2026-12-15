# Kalshi crypto 15-min model report
Trained 2026-12-15 13:52 ET

Model = Kalshi's own price + what it misses (quote changes, spread, volume, order flow, big-money flow, time left, session, market).
**Weeks** = trained on the older 70% of the last 3 weeks, tested on the newest 30%. **Months** = trained on the 3 weeks, tested on older months it never saw. Edge bets buy at the ask + fee when the model beats it by 4+ pts (≤70¢), held to settlement.
Order-flow coverage: 0% of rows · commodity whale events on file: 880240

| Market | Weeks test | Months test | Proven |
|---|---|---|---|
| DOGE | 598 windows · right 72% vs Kalshi 72% · logloss 0.544 vs 0.5431 · edge bets 19: won 68%, ROI +12% | 4930 windows · right 76% vs Kalshi 76% · logloss 0.4921 vs 0.4902 · edge bets 2: won 50%, ROI -15% | — |
| XRP | 597 windows · right 72% vs Kalshi 72% · logloss 0.5267 vs 0.5255 · edge bets 23: won 52%, ROI -6% | 4931 windows · right 76% vs Kalshi 76% · logloss 0.4949 vs 0.4945 | — |
| ETH | 597 windows · right 76% vs Kalshi 76% · logloss 0.4939 vs 0.4946 · edge bets 56: won 59%, ROI +11% | 4930 windows · right 76% vs Kalshi 76% · logloss 0.4923 vs 0.4919 · edge bets 4: won 25%, ROI -54% | — |
| BTC | 598 windows · right 75% vs Kalshi 75% · logloss 0.5054 vs 0.5041 · edge bets 22: won 86%, ROI +37% | 4935 windows · right 74% vs Kalshi 74% · logloss 0.5101 vs 0.5071 · edge bets 22: won 41%, ROI -27% | — |
| SOL | 598 windows · right 73% vs Kalshi 73% · logloss 0.5396 vs 0.5361 · edge bets 10: won 50%, ROI -12% | 4933 windows · right 75% vs Kalshi 76% · logloss 0.4956 vs 0.4944 | — |

**All weeks:** 2988 windows · right 74% vs Kalshi 74% · logloss 0.522 vs 0.5207 · edge bets 130: won 63%, ROI +11%

**All months:** 24659 windows · right 75% vs Kalshi 75% · logloss 0.4971 vs 0.4957 · edge bets 28: won 39%, ROI -30%

| Month | Result |
|---|---|
| 2026-09 | 3830 windows · right 77% vs Kalshi 78% · logloss 0.4675 vs 0.4659 · edge bets 1: won 0%, ROI -100% |
| 2026-10 | 9530 windows · right 75% vs Kalshi 75% · logloss 0.4979 vs 0.4969 · edge bets 13: won 23%, ROI -59% |
| 2026-11 | 11299 windows · right 75% vs Kalshi 75% · logloss 0.5066 vs 0.505 · edge bets 14: won 57%, ROI +1% |

Strongest signals: `s_US` -0.027, `s_ASIA` +0.027, `svz` -0.023, `dmid5` +0.018, `ext` +0.018

## Cheap-spike alerts
Contracts at 20¢ or less, 2-13 min left. Buy at the ask + fee, sell at 2x (at least +10¢) if the bid gets there before the close, otherwise hold to settlement. Alert when expected profit ≥ 3¢ per contract.

| Market | Weeks test | Months test | Proven |
|---|---|---|---|
| DOGE | setups 2,173, target reached normally 24% | setups 21,276, target reached normally 21% | — |
| XRP | setups 2,195, target reached normally 24% | setups 21,269, target reached normally 22% | — |
| ETH | setups 2,237, target reached normally 22% | setups 20,571, target reached normally 22% | — |
| BTC | setups 2,146, target reached normally 22% | setups 19,879, target reached normally 21% | — |
| SOL | setups 2,243, target reached normally 25% | setups 20,893, target reached normally 22% | — |

**All weeks:** setups 10,994, target reached normally 23%

**All months:** setups 103,888, target reached normally 22%

## Wave alerts (buy near the low, cash out before the close)
Either side at 12-60¢ with 4-13 min left. Buy at the ask + fee, sell when the bid is 12¢ higher, otherwise hold to settlement. Alert when expected profit ≥ 3¢.

| Market | Weeks test | Months test | Proven |
|---|---|---|---|
| DOGE | setups 6,224, target reached normally 58% | setups 46,770, target reached normally 56% | — |
| XRP | setups 6,308, target reached normally 59% | setups 46,734, target reached normally 56% | — |
| ETH | setups 5,990, target reached normally 55% | setups 47,578, target reached normally 56% | — |
| BTC | setups 6,320, target reached normally 57% | setups 49,913, target reached normally 56% | — |
| SOL | setups 6,206, target reached normally 59% | setups 47,165, target reached normally 56% | — |
