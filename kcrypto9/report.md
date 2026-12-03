# Kalshi crypto 15-min model report
Trained 2026-12-03 13:04 ET

Model = Kalshi's own price + what it misses (quote changes, spread, volume, order flow, big-money flow, time left, session, market).
**Weeks** = trained on the older 70% of the last 3 weeks, tested on the newest 30%. **Months** = trained on the 3 weeks, tested on older months it never saw. Edge bets buy at the ask + fee when the model beats it by 4+ pts (≤70¢), held to settlement.
Order-flow coverage: 0% of rows · commodity whale events on file: 223753

| Market | Weeks test | Months test | Proven |
|---|---|---|---|
| DOGE | 598 windows · right 72% vs Kalshi 72% · logloss 0.5321 vs 0.5316 · edge bets 19: won 47%, ROI -16% | 2038 windows · right 76% vs Kalshi 76% · logloss 0.479 vs 0.4801 · edge bets 3: won 100%, ROI +71% | — |
| XRP | 597 windows · right 72% vs Kalshi 72% · logloss 0.5255 vs 0.5234 · edge bets 15: won 53%, ROI -3% | 2039 windows · right 76% vs Kalshi 76% · logloss 0.4921 vs 0.492 | — |
| ETH | 598 windows · right 74% vs Kalshi 74% · logloss 0.5007 vs 0.5005 · edge bets 26: won 50%, ROI -6% | 2042 windows · right 76% vs Kalshi 76% · logloss 0.4968 vs 0.4957 · edge bets 1: won 100%, ROI +45% | — |
| BTC | 598 windows · right 72% vs Kalshi 72% · logloss 0.5272 vs 0.526 · edge bets 53: won 57%, ROI +2% | 2042 windows · right 74% vs Kalshi 74% · logloss 0.5135 vs 0.5143 · edge bets 14: won 71%, ROI +15% | — |
| SOL | 596 windows · right 74% vs Kalshi 74% · logloss 0.5154 vs 0.5162 · edge bets 17: won 76%, ROI +34% | 2043 windows · right 76% vs Kalshi 76% · logloss 0.4931 vs 0.4932 | — |
| NEAR | 598 windows · right 74% vs Kalshi 74% · logloss 0.5012 vs 0.5016 · edge bets 21: won 57%, ROI -1% | 2040 windows · right 75% vs Kalshi 75% · logloss 0.4993 vs 0.5006 · edge bets 1: won 100%, ROI +67% | — |
| HYPE | 598 windows · right 74% vs Kalshi 74% · logloss 0.5126 vs 0.512 · edge bets 18: won 39%, ROI -29% | 2039 windows · right 75% vs Kalshi 75% · logloss 0.5022 vs 0.5034 | — |
| BNB | 598 windows · right 74% vs Kalshi 75% · logloss 0.5005 vs 0.4987 · edge bets 29: won 52%, ROI -8% | 2037 windows · right 76% vs Kalshi 75% · logloss 0.4928 vs 0.4941 · edge bets 13: won 62%, ROI +15% | — |
| ZEC | 598 windows · right 76% vs Kalshi 76% · logloss 0.494 vs 0.4923 · edge bets 10: won 50%, ROI -21% | 1886 windows · right 75% vs Kalshi 75% · logloss 0.5046 vs 0.5048 | — |

**All weeks:** 5379 windows · right 74% vs Kalshi 74% · logloss 0.5122 vs 0.5114 · edge bets 208: won 54%, ROI -4%

**All months:** 18206 windows · right 76% vs Kalshi 75% · logloss 0.497 vs 0.4976 · edge bets 32: won 72%, ROI +23%

| Month | Result |
|---|---|
| 2026-09 | 822 windows · right 76% vs Kalshi 76% · logloss 0.4791 vs 0.4813 · edge bets 1: won 100%, ROI +45% |
| 2026-10 | 8744 windows · right 76% vs Kalshi 75% · logloss 0.4949 vs 0.4954 · edge bets 16: won 69%, ROI +16% |
| 2026-11 | 8640 windows · right 75% vs Kalshi 75% · logloss 0.5009 vs 0.5013 · edge bets 15: won 73%, ROI +29% |

Strongest signals: `sgap` +0.063, `tleft` -0.044, `s_US` -0.029, `dmid5` +0.026, `kvol` -0.026

## Cheap-spike alerts
Contracts at 20¢ or less, 2-13 min left. Buy at the ask + fee, sell at 2x (at least +10¢) if the bid gets there before the close, otherwise hold to settlement. Alert when expected profit ≥ 3¢ per contract.

| Market | Weeks test | Months test | Proven |
|---|---|---|---|
| DOGE | setups 2,300, target reached normally 23% | setups 9,163, target reached normally 22% | — |
| XRP | setups 2,327, target reached normally 22% | setups 8,992, target reached normally 21% | — |
| ETH | setups 2,269, target reached normally 22% | setups 8,448, target reached normally 23% | — |
| BTC | setups 2,296, target reached normally 22% | setups 8,258, target reached normally 22% | — |
| SOL | setups 2,313, target reached normally 23% | setups 8,772, target reached normally 22% | — |
| NEAR | setups 2,426, target reached normally 24% | setups 8,664, target reached normally 21% | — |
| HYPE | setups 2,284, target reached normally 20% | setups 8,724, target reached normally 24% | — |
| BNB | setups 2,401, target reached normally 22% | setups 8,446, target reached normally 21% | — |
| ZEC | setups 2,420, target reached normally 23% | setups 8,189, target reached normally 21% | — |

**All weeks:** setups 21,036, target reached normally 22%

**All months:** setups 77,656, target reached normally 22%

## Wave alerts (buy near the low, cash out before the close)
Either side at 12-60¢ with 4-13 min left. Buy at the ask + fee, sell when the bid is 12¢ higher, otherwise hold to settlement. Alert when expected profit ≥ 3¢.

| Market | Weeks test | Months test | Proven |
|---|---|---|---|
| DOGE | setups 6,027, target reached normally 57% | setups 19,036, target reached normally 55% | — |
| XRP | setups 5,932, target reached normally 58% | setups 19,154, target reached normally 55% | — |
| ETH | setups 5,979, target reached normally 56% | setups 19,807, target reached normally 56% | — |
| BTC | setups 6,253, target reached normally 59% | setups 20,419, target reached normally 56% | — |
| SOL | setups 5,951, target reached normally 57% | setups 19,359, target reached normally 56% | — |
| NEAR | setups 5,839, target reached normally 58% | setups 19,394, target reached normally 56% | — |
| HYPE | setups 5,987, target reached normally 57% | setups 19,196, target reached normally 56% | — |
| BNB | setups 5,933, target reached normally 58% | setups 19,291, target reached normally 55% | — |
| ZEC | setups 5,752, target reached normally 57% | setups 17,692, target reached normally 56% | — |
