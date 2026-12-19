# Kalshi crypto 15-min model report
Trained 2026-12-18 22:07 ET

Model = Kalshi's own price + what it misses (quote changes, spread, volume, order flow, big-money flow, time left, session, market).
**Weeks** = trained on the older 70% of the last 3 weeks, tested on the newest 30%. **Months** = trained on the 3 weeks, tested on older months it never saw. Edge bets buy at the ask + fee when the model beats it by 4+ pts (≤70¢), held to settlement.
Order-flow coverage: 0% of rows · commodity whale events on file: 625802

| Market | Weeks test | Months test | Proven |
|---|---|---|---|
| DOGE | 598 windows · right 74% vs Kalshi 74% · logloss 0.5305 vs 0.5306 | 3498 windows · right 75% vs Kalshi 75% · logloss 0.4973 vs 0.4961 | — |
| XRP | 598 windows · right 77% vs Kalshi 77% · logloss 0.4737 vs 0.4739 | 3499 windows · right 76% vs Kalshi 75% · logloss 0.4997 vs 0.4996 | — |
| ETH | 596 windows · right 76% vs Kalshi 76% · logloss 0.4976 vs 0.4972 · edge bets 1: won 100%, ROI +96% | 3502 windows · right 75% vs Kalshi 75% · logloss 0.5046 vs 0.5042 | — |
| BTC | 598 windows · right 75% vs Kalshi 75% · logloss 0.5041 vs 0.503 · edge bets 4: won 25%, ROI -57% | 3502 windows · right 74% vs Kalshi 74% · logloss 0.5158 vs 0.5137 · edge bets 1: won 0%, ROI -100% | — |
| SOL | 598 windows · right 75% vs Kalshi 75% · logloss 0.5004 vs 0.5004 | 3503 windows · right 75% vs Kalshi 75% · logloss 0.5007 vs 0.5001 | — |
| NEAR | 597 windows · right 72% vs Kalshi 72% · logloss 0.5266 vs 0.5272 | 3500 windows · right 75% vs Kalshi 75% · logloss 0.5 vs 0.5 | — |
| HYPE | 597 windows · right 72% vs Kalshi 72% · logloss 0.5293 vs 0.5283 | 3499 windows · right 74% vs Kalshi 74% · logloss 0.5122 vs 0.5111 | — |
| BNB | 598 windows · right 74% vs Kalshi 74% · logloss 0.5093 vs 0.5082 | 3497 windows · right 75% vs Kalshi 75% · logloss 0.5038 vs 0.5027 | — |
| ZEC | 598 windows · right 77% vs Kalshi 77% · logloss 0.4808 vs 0.4818 | 3346 windows · right 75% vs Kalshi 75% · logloss 0.5065 vs 0.5067 | — |

**All weeks:** 5378 windows · right 75% vs Kalshi 75% · logloss 0.5059 vs 0.5057 · edge bets 5: won 40%, ROI -29%

**All months:** 31346 windows · right 75% vs Kalshi 75% · logloss 0.5045 vs 0.5038 · edge bets 1: won 0%, ROI -100%

| Month | Result |
|---|---|
| 2026-09 | 822 windows · right 77% vs Kalshi 76% · logloss 0.4806 vs 0.4813 |
| 2026-10 | 8744 windows · right 76% vs Kalshi 75% · logloss 0.4957 vs 0.4954 |
| 2026-11 | 21780 windows · right 74% vs Kalshi 75% · logloss 0.509 vs 0.508 · edge bets 1: won 0%, ROI -100% |

Strongest signals: `tleft` -0.021, `svz` -0.020, `ext` +0.019, `s_ASIA` +0.017, `s_US` -0.016

## Cheap-spike alerts
Contracts at 20¢ or less, 2-13 min left. Buy at the ask + fee, sell at 2x (at least +10¢) if the bid gets there before the close, otherwise hold to settlement. Alert when expected profit ≥ 3¢ per contract.

| Market | Weeks test | Months test | Proven |
|---|---|---|---|
| DOGE | setups 2,250, target reached normally 24% | setups 15,021, target reached normally 22% | — |
| XRP | setups 2,314, target reached normally 21% | setups 15,129, target reached normally 23% | — |
| ETH | setups 2,350, target reached normally 21% | setups 14,269, target reached normally 24% | — |
| BTC | setups 2,238, target reached normally 20% | setups 14,060, target reached normally 22% | — |
| SOL | setups 2,222, target reached normally 20% | setups 14,721, target reached normally 22% | — |
| NEAR | setups 2,034, target reached normally 22% | setups 14,859, target reached normally 22% | — |
| HYPE | setups 2,169, target reached normally 22% | setups 14,561, target reached normally 23% | — |
| BNB | setups 2,377, target reached normally 22% | setups 14,392, target reached normally 22% | — |
| ZEC | setups 2,355, target reached normally 20% | setups 14,087, target reached normally 22% | — |

**All weeks:** setups 20,309, target reached normally 21%

**All months:** setups 131,099, target reached normally 22%

## Wave alerts (buy near the low, cash out before the close)
Either side at 12-60¢ with 4-13 min left. Buy at the ask + fee, sell when the bid is 12¢ higher, otherwise hold to settlement. Alert when expected profit ≥ 3¢.

| Market | Weeks test | Months test | Proven |
|---|---|---|---|
| DOGE | setups 6,091, target reached normally 57% | setups 33,408, target reached normally 56% | — |
| XRP | setups 5,999, target reached normally 55% | setups 32,930, target reached normally 56% | — |
| ETH | setups 5,833, target reached normally 55% | setups 34,157, target reached normally 57% | — |
| BTC | setups 6,124, target reached normally 56% | setups 35,017, target reached normally 57% | — |
| SOL | setups 6,150, target reached normally 57% | setups 33,675, target reached normally 56% | — |
| NEAR | setups 6,307, target reached normally 59% | setups 33,398, target reached normally 56% | — |
| HYPE | setups 6,120, target reached normally 58% | setups 33,463, target reached normally 57% | — |
| BNB | setups 5,836, target reached normally 56% | setups 33,408, target reached normally 56% | — |
| ZEC | setups 5,889, target reached normally 55% | setups 31,900, target reached normally 56% | — |
