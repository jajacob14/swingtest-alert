# Kalshi crypto 15-min model report
Trained 2026-11-30 00:53 ET

Model = Kalshi's own price + what it misses (quote changes, spread, volume, order flow, big-money flow, time left, session, market).
**Weeks** = trained on the older 70% of the last 3 weeks, tested on the newest 30%. **Months** = trained on the 3 weeks, tested on older months it never saw. Edge bets buy at the ask + fee when the model beats it by 4+ pts (≤70¢), held to settlement.
Order-flow coverage: 0% of rows · commodity whale events on file: 136476

| Market | Weeks test | Months test | Proven |
|---|---|---|---|
| DOGE | 597 windows · right 73% vs Kalshi 73% · logloss 0.5271 vs 0.5279 · edge bets 43: won 42%, ROI -26% | 1709 windows · right 76% vs Kalshi 76% · logloss 0.4802 vs 0.4822 · edge bets 11: won 82%, ROI +49% | — |
| XRP | 598 windows · right 73% vs Kalshi 73% · logloss 0.5186 vs 0.5166 · edge bets 33: won 48%, ROI -9% | 1710 windows · right 76% vs Kalshi 76% · logloss 0.4926 vs 0.4926 · edge bets 1: won 0%, ROI -100% | — |
| ETH | 598 windows · right 73% vs Kalshi 73% · logloss 0.5243 vs 0.5221 · edge bets 38: won 45%, ROI -16% | 1714 windows · right 76% vs Kalshi 76% · logloss 0.4964 vs 0.4954 · edge bets 1: won 100%, ROI +96% | — |
| BTC | 598 windows · right 73% vs Kalshi 74% · logloss 0.5257 vs 0.5213 · edge bets 61: won 48%, ROI -14% | 1713 windows · right 74% vs Kalshi 74% · logloss 0.5187 vs 0.5203 · edge bets 30: won 77%, ROI +33% | — |
| SOL | 597 windows · right 75% vs Kalshi 75% · logloss 0.4963 vs 0.496 · edge bets 31: won 55%, ROI -1% | 1714 windows · right 76% vs Kalshi 76% · logloss 0.4946 vs 0.4947 · edge bets 2: won 50%, ROI -4% | — |
| NEAR | 598 windows · right 75% vs Kalshi 75% · logloss 0.4972 vs 0.4968 · edge bets 43: won 58%, ROI +6% | 1711 windows · right 75% vs Kalshi 75% · logloss 0.5002 vs 0.5017 · edge bets 5: won 80%, ROI +35% | — |
| HYPE | 597 windows · right 75% vs Kalshi 75% · logloss 0.5019 vs 0.5024 · edge bets 25: won 56%, ROI +2% | 1711 windows · right 75% vs Kalshi 75% · logloss 0.5027 vs 0.5046 · edge bets 5: won 80%, ROI +41% | — |
| BNB | 598 windows · right 73% vs Kalshi 73% · logloss 0.5197 vs 0.518 · edge bets 69: won 61%, ROI +11% | 1708 windows · right 75% vs Kalshi 75% · logloss 0.4932 vs 0.4949 · edge bets 31: won 61%, ROI +13% | — |
| ZEC | 597 windows · right 76% vs Kalshi 76% · logloss 0.4928 vs 0.4906 · edge bets 31: won 58%, ROI -0% | 1557 windows · right 75% vs Kalshi 75% · logloss 0.5 vs 0.501 | — |

**All weeks:** 5378 windows · right 74% vs Kalshi 74% · logloss 0.5116 vs 0.5103 · edge bets 374: won 52%, ROI -5%

**All months:** 15247 windows · right 75% vs Kalshi 75% · logloss 0.4977 vs 0.4986 · edge bets 86: won 71%, ROI +27%

| Month | Result |
|---|---|
| 2026-09 | 822 windows · right 76% vs Kalshi 76% · logloss 0.4797 vs 0.4813 · edge bets 3: won 33%, ROI -34% |
| 2026-10 | 8744 windows · right 76% vs Kalshi 75% · logloss 0.4946 vs 0.4954 · edge bets 41: won 73%, ROI +31% |
| 2026-11 | 5681 windows · right 75% vs Kalshi 75% · logloss 0.505 vs 0.5061 · edge bets 42: won 71%, ROI +27% |

Strongest signals: `sgap` +0.064, `s_US` -0.035, `dmid5` +0.034, `tleft` -0.034, `sr1` +0.031

## Cheap-spike alerts
Contracts at 20¢ or less, 2-13 min left. Buy at the ask + fee, sell at 2x (at least +10¢) if the bid gets there before the close, otherwise hold to settlement. Alert when expected profit ≥ 3¢ per contract.

| Market | Weeks test | Months test | Proven |
|---|---|---|---|
| DOGE | setups 2,306, target reached normally 23% | setups 7,633, target reached normally 21% | — |
| XRP | setups 2,472, target reached normally 24% | setups 7,549, target reached normally 21% | — |
| ETH | setups 2,296, target reached normally 22% | setups 7,061, target reached normally 22% | — |
| BTC | setups 2,292, target reached normally 21% | setups 6,817, target reached normally 21% | — |
| SOL | setups 2,444, target reached normally 21% | setups 7,304, target reached normally 22% | — |
| NEAR | setups 2,444, target reached normally 24% | setups 7,292, target reached normally 22% | — |
| HYPE | setups 2,246, target reached normally 19% | setups 7,288, target reached normally 23% | — |
| BNB | setups 2,350, target reached normally 22% | setups 7,116, target reached normally 21% | — |
| ZEC | setups 2,450, target reached normally 20% | setups 6,838, target reached normally 21% | — |

**All weeks:** setups 21,300, target reached normally 22%

**All months:** setups 64,898, target reached normally 22%

## Wave alerts (buy near the low, cash out before the close)
Either side at 12-60¢ with 4-13 min left. Buy at the ask + fee, sell when the bid is 12¢ higher, otherwise hold to settlement. Alert when expected profit ≥ 3¢.

| Market | Weeks test | Months test | Proven |
|---|---|---|---|
| DOGE | setups 6,205, target reached normally 58% | setups 16,098, target reached normally 55% | — |
| XRP | setups 5,865, target reached normally 59% | setups 16,225, target reached normally 55% | — |
| ETH | setups 6,085, target reached normally 57% | setups 16,773, target reached normally 56% | — |
| BTC | setups 6,328, target reached normally 57% | setups 17,411, target reached normally 57% | — |
| SOL | setups 5,985, target reached normally 55% | setups 16,364, target reached normally 56% | — |
| NEAR | setups 5,912, target reached normally 58% | setups 16,326, target reached normally 56% | — |
| HYPE | setups 6,089, target reached normally 56% | setups 16,201, target reached normally 56% | — |
| BNB | setups 6,026, target reached normally 58% | setups 16,266, target reached normally 55% | — |
| ZEC | setups 5,832, target reached normally 56% | setups 14,579, target reached normally 56% | — |
