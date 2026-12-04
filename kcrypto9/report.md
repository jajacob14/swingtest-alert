# Kalshi crypto 15-min model report
Trained 2026-12-04 17:49 ET

Model = Kalshi's own price + what it misses (quote changes, spread, volume, order flow, big-money flow, time left, session, market).
**Weeks** = trained on the older 70% of the last 3 weeks, tested on the newest 30%. **Months** = trained on the 3 weeks, tested on older months it never saw. Edge bets buy at the ask + fee when the model beats it by 4+ pts (≤70¢), held to settlement.
Order-flow coverage: 0% of rows · commodity whale events on file: 255917

| Market | Weeks test | Months test | Proven |
|---|---|---|---|
| DOGE | 598 windows · right 72% vs Kalshi 72% · logloss 0.532 vs 0.5306 · edge bets 15: won 67%, ROI +17% | 2153 windows · right 76% vs Kalshi 76% · logloss 0.4846 vs 0.4851 · edge bets 1: won 100%, ROI +117% | — |
| XRP | 596 windows · right 73% vs Kalshi 73% · logloss 0.5161 vs 0.5145 · edge bets 11: won 46%, ROI -15% | 2154 windows · right 76% vs Kalshi 76% · logloss 0.4932 vs 0.4931 | — |
| ETH | 597 windows · right 76% vs Kalshi 76% · logloss 0.4872 vs 0.485 · edge bets 25: won 40%, ROI -27% | 2157 windows · right 76% vs Kalshi 76% · logloss 0.4978 vs 0.4965 | — |
| BTC | 598 windows · right 73% vs Kalshi 73% · logloss 0.5151 vs 0.5146 · edge bets 25: won 60%, ROI +5% | 2157 windows · right 74% vs Kalshi 74% · logloss 0.5136 vs 0.5137 · edge bets 6: won 67%, ROI +5% | — |
| SOL | 597 windows · right 75% vs Kalshi 75% · logloss 0.509 vs 0.5089 · edge bets 13: won 77%, ROI +35% | 2158 windows · right 76% vs Kalshi 76% · logloss 0.4932 vs 0.4935 | — |
| NEAR | 598 windows · right 74% vs Kalshi 74% · logloss 0.5055 vs 0.5052 · edge bets 14: won 57%, ROI +1% | 2155 windows · right 75% vs Kalshi 75% · logloss 0.5014 vs 0.5024 | — |
| HYPE | 598 windows · right 73% vs Kalshi 73% · logloss 0.5224 vs 0.5223 · edge bets 19: won 37%, ROI -33% | 2154 windows · right 75% vs Kalshi 75% · logloss 0.5055 vs 0.5062 · edge bets 2: won 50%, ROI -23% | — |
| BNB | 598 windows · right 76% vs Kalshi 76% · logloss 0.4853 vs 0.4829 · edge bets 18: won 39%, ROI -23% | 2152 windows · right 75% vs Kalshi 75% · logloss 0.4965 vs 0.4974 · edge bets 18: won 44%, ROI -21% | — |
| ZEC | 598 windows · right 76% vs Kalshi 76% · logloss 0.4837 vs 0.4825 · edge bets 4: won 50%, ROI -17% | 2001 windows · right 75% vs Kalshi 75% · logloss 0.5048 vs 0.5043 | — |

**All weeks:** 5378 windows · right 74% vs Kalshi 74% · logloss 0.5063 vs 0.5052 · edge bets 144: won 51%, ROI -7%

**All months:** 19241 windows · right 75% vs Kalshi 75% · logloss 0.4989 vs 0.4991 · edge bets 27: won 52%, ROI -11%

| Month | Result |
|---|---|
| 2026-09 | 822 windows · right 76% vs Kalshi 76% · logloss 0.479 vs 0.4813 |
| 2026-10 | 8744 windows · right 76% vs Kalshi 75% · logloss 0.4951 vs 0.4954 · edge bets 14: won 57%, ROI -3% |
| 2026-11 | 9675 windows · right 75% vs Kalshi 75% · logloss 0.5041 vs 0.504 · edge bets 13: won 46%, ROI -19% |

Strongest signals: `sgap` +0.049, `tleft` -0.045, `kvol` -0.029, `vcum` -0.028, `s_US` -0.026

## Cheap-spike alerts
Contracts at 20¢ or less, 2-13 min left. Buy at the ask + fee, sell at 2x (at least +10¢) if the bid gets there before the close, otherwise hold to settlement. Alert when expected profit ≥ 3¢ per contract.

| Market | Weeks test | Months test | Proven |
|---|---|---|---|
| DOGE | setups 2,309, target reached normally 23% | setups 9,607, target reached normally 22% | — |
| XRP | setups 2,279, target reached normally 21% | setups 9,495, target reached normally 22% | — |
| ETH | setups 2,261, target reached normally 21% | setups 8,887, target reached normally 23% | — |
| BTC | setups 2,304, target reached normally 21% | setups 8,703, target reached normally 22% | — |
| SOL | setups 2,292, target reached normally 22% | setups 9,248, target reached normally 22% | — |
| NEAR | setups 2,383, target reached normally 23% | setups 9,144, target reached normally 22% | — |
| HYPE | setups 2,244, target reached normally 20% | setups 9,195, target reached normally 23% | — |
| BNB | setups 2,400, target reached normally 22% | setups 8,938, target reached normally 21% | — |
| ZEC | setups 2,461, target reached normally 22% | setups 8,668, target reached normally 21% | — |

**All weeks:** setups 20,933, target reached normally 22%

**All months:** setups 81,885, target reached normally 22%

## Wave alerts (buy near the low, cash out before the close)
Either side at 12-60¢ with 4-13 min left. Buy at the ask + fee, sell when the bid is 12¢ higher, otherwise hold to settlement. Alert when expected profit ≥ 3¢.

| Market | Weeks test | Months test | Proven |
|---|---|---|---|
| DOGE | setups 5,977, target reached normally 57% | setups 20,171, target reached normally 55% | — |
| XRP | setups 5,884, target reached normally 58% | setups 20,232, target reached normally 55% | — |
| ETH | setups 5,910, target reached normally 55% | setups 20,948, target reached normally 56% | — |
| BTC | setups 6,127, target reached normally 57% | setups 21,529, target reached normally 56% | — |
| SOL | setups 5,900, target reached normally 56% | setups 20,480, target reached normally 56% | — |
| NEAR | setups 5,795, target reached normally 59% | setups 20,511, target reached normally 56% | — |
| HYPE | setups 5,961, target reached normally 57% | setups 20,305, target reached normally 56% | — |
| BNB | setups 5,807, target reached normally 56% | setups 20,354, target reached normally 55% | — |
| ZEC | setups 5,713, target reached normally 56% | setups 18,833, target reached normally 56% | — |
