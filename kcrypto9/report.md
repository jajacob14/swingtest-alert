# Kalshi crypto 15-min model report
Trained 2026-12-02 17:34 ET

Model = Kalshi's own price + what it misses (quote changes, spread, volume, order flow, big-money flow, time left, session, market).
**Weeks** = trained on the older 70% of the last 3 weeks, tested on the newest 30%. **Months** = trained on the 3 weeks, tested on older months it never saw. Edge bets buy at the ask + fee when the model beats it by 4+ pts (≤70¢), held to settlement.
Order-flow coverage: 0% of rows · commodity whale events on file: 204958

| Market | Weeks test | Months test | Proven |
|---|---|---|---|
| DOGE | 598 windows · right 72% vs Kalshi 73% · logloss 0.5226 vs 0.523 · edge bets 31: won 48%, ROI -14% | 1968 windows · right 76% vs Kalshi 76% · logloss 0.4791 vs 0.4804 · edge bets 7: won 86%, ROI +53% | — |
| XRP | 598 windows · right 71% vs Kalshi 72% · logloss 0.5285 vs 0.5272 · edge bets 21: won 38%, ROI -29% | 1969 windows · right 76% vs Kalshi 76% · logloss 0.4951 vs 0.4948 · edge bets 1: won 100%, ROI +117% | — |
| ETH | 598 windows · right 74% vs Kalshi 75% · logloss 0.4957 vs 0.4948 · edge bets 27: won 48%, ROI -10% | 1972 windows · right 76% vs Kalshi 76% · logloss 0.4984 vs 0.4975 · edge bets 2: won 50%, ROI -10% | — |
| BTC | 598 windows · right 72% vs Kalshi 73% · logloss 0.5286 vs 0.5252 · edge bets 65: won 52%, ROI -3% | 1972 windows · right 74% vs Kalshi 74% · logloss 0.5156 vs 0.5167 · edge bets 23: won 65%, ROI +12% | — |
| SOL | 596 windows · right 74% vs Kalshi 73% · logloss 0.5209 vs 0.5215 · edge bets 24: won 83%, ROI +44% | 1973 windows · right 76% vs Kalshi 76% · logloss 0.4965 vs 0.4965 | — |
| NEAR | 598 windows · right 75% vs Kalshi 74% · logloss 0.4973 vs 0.498 · edge bets 26: won 54%, ROI -5% | 1970 windows · right 75% vs Kalshi 75% · logloss 0.5 vs 0.5015 · edge bets 5: won 80%, ROI +43% | — |
| HYPE | 597 windows · right 74% vs Kalshi 74% · logloss 0.521 vs 0.5216 · edge bets 18: won 50%, ROI -12% | 1969 windows · right 75% vs Kalshi 75% · logloss 0.5034 vs 0.5047 · edge bets 1: won 100%, ROI +61% | — |
| BNB | 598 windows · right 75% vs Kalshi 76% · logloss 0.4931 vs 0.4911 · edge bets 34: won 65%, ROI +17% | 1967 windows · right 76% vs Kalshi 75% · logloss 0.4936 vs 0.4947 · edge bets 16: won 62%, ROI +18% | — |
| ZEC | 598 windows · right 76% vs Kalshi 76% · logloss 0.4964 vs 0.4953 · edge bets 14: won 57%, ROI -3% | 1816 windows · right 75% vs Kalshi 75% · logloss 0.5052 vs 0.5058 · edge bets 1: won 0%, ROI -100% | — |

**All weeks:** 5379 windows · right 74% vs Kalshi 74% · logloss 0.5116 vs 0.5109 · edge bets 260: won 55%, ROI -1%

**All months:** 17576 windows · right 75% vs Kalshi 75% · logloss 0.4985 vs 0.4992 · edge bets 56: won 68%, ROI +22%

| Month | Result |
|---|---|
| 2026-09 | 822 windows · right 76% vs Kalshi 76% · logloss 0.4791 vs 0.4813 · edge bets 5: won 60%, ROI +23% |
| 2026-10 | 8744 windows · right 76% vs Kalshi 75% · logloss 0.4948 vs 0.4954 · edge bets 22: won 64%, ROI +11% |
| 2026-11 | 8010 windows · right 75% vs Kalshi 75% · logloss 0.5047 vs 0.5051 · edge bets 29: won 72%, ROI +30% |

Strongest signals: `sgap` +0.065, `tleft` -0.042, `s_US` -0.036, `dmid5` +0.028, `s_ASIA` +0.027

## Cheap-spike alerts
Contracts at 20¢ or less, 2-13 min left. Buy at the ask + fee, sell at 2x (at least +10¢) if the bid gets there before the close, otherwise hold to settlement. Alert when expected profit ≥ 3¢ per contract.

| Market | Weeks test | Months test | Proven |
|---|---|---|---|
| DOGE | setups 2,305, target reached normally 22% | setups 8,856, target reached normally 21% | — |
| XRP | setups 2,339, target reached normally 22% | setups 8,691, target reached normally 22% | — |
| ETH | setups 2,260, target reached normally 21% | setups 8,182, target reached normally 23% | — |
| BTC | setups 2,301, target reached normally 22% | setups 7,942, target reached normally 22% | — |
| SOL | setups 2,335, target reached normally 23% | setups 8,456, target reached normally 22% | — |
| NEAR | setups 2,483, target reached normally 24% | setups 8,413, target reached normally 22% | — |
| HYPE | setups 2,259, target reached normally 21% | setups 8,422, target reached normally 24% | — |
| BNB | setups 2,390, target reached normally 21% | setups 8,165, target reached normally 21% | — |
| ZEC | setups 2,436, target reached normally 22% | setups 7,880, target reached normally 21% | — |

**All weeks:** setups 21,108, target reached normally 22%

**All months:** setups 75,007, target reached normally 22%

## Wave alerts (buy near the low, cash out before the close)
Either side at 12-60¢ with 4-13 min left. Buy at the ask + fee, sell when the bid is 12¢ higher, otherwise hold to settlement. Alert when expected profit ≥ 3¢.

| Market | Weeks test | Months test | Proven |
|---|---|---|---|
| DOGE | setups 6,036, target reached normally 57% | setups 18,405, target reached normally 55% | — |
| XRP | setups 5,929, target reached normally 59% | setups 18,496, target reached normally 55% | — |
| ETH | setups 5,991, target reached normally 56% | setups 19,159, target reached normally 56% | — |
| BTC | setups 6,284, target reached normally 58% | setups 19,760, target reached normally 56% | — |
| SOL | setups 5,984, target reached normally 56% | setups 18,717, target reached normally 56% | — |
| NEAR | setups 5,846, target reached normally 58% | setups 18,677, target reached normally 56% | — |
| HYPE | setups 6,038, target reached normally 57% | setups 18,561, target reached normally 56% | — |
| BNB | setups 5,990, target reached normally 57% | setups 18,652, target reached normally 55% | — |
| ZEC | setups 5,783, target reached normally 57% | setups 17,063, target reached normally 56% | — |
