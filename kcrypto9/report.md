# Kalshi crypto 15-min model report
Trained 2026-12-05 01:19 ET

Model = Kalshi's own price + what it misses (quote changes, spread, volume, order flow, big-money flow, time left, session, market).
**Weeks** = trained on the older 70% of the last 3 weeks, tested on the newest 30%. **Months** = trained on the 3 weeks, tested on older months it never saw. Edge bets buy at the ask + fee when the model beats it by 4+ pts (≤70¢), held to settlement.
Order-flow coverage: 0% of rows · commodity whale events on file: 263873

| Market | Weeks test | Months test | Proven |
|---|---|---|---|
| DOGE | 598 windows · right 71% vs Kalshi 71% · logloss 0.5391 vs 0.5368 · edge bets 14: won 57%, ROI +0% | 2183 windows · right 76% vs Kalshi 76% · logloss 0.4854 vs 0.4856 · edge bets 1: won 100%, ROI +117% | — |
| XRP | 598 windows · right 73% vs Kalshi 73% · logloss 0.5172 vs 0.5152 · edge bets 10: won 60%, ROI +16% | 2184 windows · right 76% vs Kalshi 76% · logloss 0.4923 vs 0.4923 | — |
| ETH | 598 windows · right 76% vs Kalshi 76% · logloss 0.4865 vs 0.4832 · edge bets 27: won 37%, ROI -32% | 2187 windows · right 76% vs Kalshi 76% · logloss 0.4971 vs 0.4959 | — |
| BTC | 598 windows · right 73% vs Kalshi 73% · logloss 0.5153 vs 0.5149 · edge bets 16: won 56%, ROI -5% | 2187 windows · right 74% vs Kalshi 74% · logloss 0.5156 vs 0.5155 · edge bets 5: won 60%, ROI -9% | — |
| SOL | 597 windows · right 74% vs Kalshi 74% · logloss 0.5126 vs 0.512 · edge bets 14: won 64%, ROI +13% | 2188 windows · right 76% vs Kalshi 76% · logloss 0.4934 vs 0.4937 | — |
| NEAR | 597 windows · right 74% vs Kalshi 74% · logloss 0.5055 vs 0.5054 · edge bets 8: won 50%, ROI -11% | 2185 windows · right 75% vs Kalshi 75% · logloss 0.5006 vs 0.5014 | — |
| HYPE | 597 windows · right 73% vs Kalshi 73% · logloss 0.5227 vs 0.5223 · edge bets 17: won 35%, ROI -36% | 2184 windows · right 75% vs Kalshi 75% · logloss 0.5041 vs 0.5048 · edge bets 4: won 50%, ROI -23% | — |
| BNB | 598 windows · right 76% vs Kalshi 76% · logloss 0.4876 vs 0.4841 · edge bets 22: won 36%, ROI -32% | 2182 windows · right 75% vs Kalshi 75% · logloss 0.4969 vs 0.4979 · edge bets 21: won 43%, ROI -23% | — |
| ZEC | 598 windows · right 76% vs Kalshi 76% · logloss 0.4785 vs 0.4767 · edge bets 3: won 67%, ROI +1% | 2031 windows · right 75% vs Kalshi 75% · logloss 0.5054 vs 0.5048 | — |

**All weeks:** 5379 windows · right 74% vs Kalshi 74% · logloss 0.5073 vs 0.5057 · edge bets 131: won 47%, ROI -15%

**All months:** 19511 windows · right 75% vs Kalshi 75% · logloss 0.499 vs 0.4991 · edge bets 31: won 48%, ROI -17%

| Month | Result |
|---|---|
| 2026-09 | 822 windows · right 76% vs Kalshi 76% · logloss 0.4792 vs 0.4813 |
| 2026-10 | 8744 windows · right 76% vs Kalshi 75% · logloss 0.4952 vs 0.4954 · edge bets 19: won 58%, ROI -2% |
| 2026-11 | 9945 windows · right 75% vs Kalshi 75% · logloss 0.5039 vs 0.5038 · edge bets 12: won 33%, ROI -41% |

Strongest signals: `sgap` +0.048, `tleft` -0.045, `vcum` -0.031, `svz` -0.030, `kvol` -0.028

## Cheap-spike alerts
Contracts at 20¢ or less, 2-13 min left. Buy at the ask + fee, sell at 2x (at least +10¢) if the bid gets there before the close, otherwise hold to settlement. Alert when expected profit ≥ 3¢ per contract.

| Market | Weeks test | Months test | Proven |
|---|---|---|---|
| DOGE | setups 2,305, target reached normally 22% | setups 9,749, target reached normally 22% | — |
| XRP | setups 2,290, target reached normally 21% | setups 9,620, target reached normally 22% | — |
| ETH | setups 2,271, target reached normally 21% | setups 9,020, target reached normally 23% | — |
| BTC | setups 2,323, target reached normally 20% | setups 8,828, target reached normally 22% | — |
| SOL | setups 2,290, target reached normally 22% | setups 9,392, target reached normally 22% | — |
| NEAR | setups 2,388, target reached normally 23% | setups 9,291, target reached normally 22% | — |
| HYPE | setups 2,252, target reached normally 20% | setups 9,316, target reached normally 23% | — |
| BNB | setups 2,372, target reached normally 22% | setups 9,060, target reached normally 21% | — |
| ZEC | setups 2,484, target reached normally 22% | setups 8,810, target reached normally 21% | — |

**All weeks:** setups 20,975, target reached normally 22%

**All months:** setups 83,086, target reached normally 22%

## Wave alerts (buy near the low, cash out before the close)
Either side at 12-60¢ with 4-13 min left. Buy at the ask + fee, sell when the bid is 12¢ higher, otherwise hold to settlement. Alert when expected profit ≥ 3¢.

| Market | Weeks test | Months test | Proven |
|---|---|---|---|
| DOGE | setups 5,977, target reached normally 57% | setups 20,440, target reached normally 55% | — |
| XRP | setups 5,854, target reached normally 57% | setups 20,515, target reached normally 55% | — |
| ETH | setups 5,877, target reached normally 55% | setups 21,234, target reached normally 56% | — |
| BTC | setups 6,012, target reached normally 57% | setups 21,825, target reached normally 56% | — |
| SOL | setups 5,877, target reached normally 56% | setups 20,754, target reached normally 56% | — |
| NEAR | setups 5,767, target reached normally 58% | setups 20,788, target reached normally 56% | — |
| HYPE | setups 5,944, target reached normally 57% | setups 20,586, target reached normally 56% | — |
| BNB | setups 5,799, target reached normally 55% | setups 20,644, target reached normally 55% | — |
| ZEC | setups 5,680, target reached normally 56% | setups 19,111, target reached normally 56% | — |
