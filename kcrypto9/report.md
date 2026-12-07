# Kalshi crypto 15-min model report
Trained 2026-12-06 22:52 ET

Model = Kalshi's own price + what it misses (quote changes, spread, volume, order flow, big-money flow, time left, session, market).
**Weeks** = trained on the older 70% of the last 3 weeks, tested on the newest 30%. **Months** = trained on the 3 weeks, tested on older months it never saw. Edge bets buy at the ask + fee when the model beats it by 4+ pts (≤70¢), held to settlement.
Order-flow coverage: 0% of rows · commodity whale events on file: 317669

| Market | Weeks test | Months test | Proven |
|---|---|---|---|
| DOGE | 598 windows · right 73% vs Kalshi 74% · logloss 0.5212 vs 0.5193 · edge bets 15: won 53%, ROI -4% | 2365 windows · right 76% vs Kalshi 76% · logloss 0.4881 vs 0.4882 | — |
| XRP | 598 windows · right 73% vs Kalshi 73% · logloss 0.5082 vs 0.5059 · edge bets 9: won 78%, ROI +40% | 2366 windows · right 76% vs Kalshi 76% · logloss 0.4901 vs 0.4903 | — |
| ETH | 597 windows · right 76% vs Kalshi 76% · logloss 0.4894 vs 0.4863 · edge bets 40: won 52%, ROI -4% | 2369 windows · right 75% vs Kalshi 75% · logloss 0.4984 vs 0.4982 | — |
| BTC | 598 windows · right 74% vs Kalshi 74% · logloss 0.5121 vs 0.5122 · edge bets 4: won 25%, ROI -58% | 2369 windows · right 74% vs Kalshi 74% · logloss 0.5127 vs 0.5134 | — |
| SOL | 597 windows · right 74% vs Kalshi 74% · logloss 0.5183 vs 0.5186 · edge bets 16: won 75%, ROI +34% | 2370 windows · right 76% vs Kalshi 75% · logloss 0.4952 vs 0.4956 | — |
| NEAR | 598 windows · right 74% vs Kalshi 74% · logloss 0.5023 vs 0.5011 · edge bets 5: won 100%, ROI +72% | 2367 windows · right 75% vs Kalshi 75% · logloss 0.5009 vs 0.5018 | — |
| HYPE | 598 windows · right 74% vs Kalshi 74% · logloss 0.5072 vs 0.5066 · edge bets 6: won 50%, ROI -9% | 2366 windows · right 75% vs Kalshi 75% · logloss 0.5074 vs 0.5078 | — |
| BNB | 598 windows · right 76% vs Kalshi 77% · logloss 0.4815 vs 0.4787 · edge bets 15: won 33%, ROI -40% | 2364 windows · right 75% vs Kalshi 75% · logloss 0.5021 vs 0.5025 | — |
| ZEC | 597 windows · right 75% vs Kalshi 75% · logloss 0.4965 vs 0.494 · edge bets 2: won 50%, ROI -24% | 2213 windows · right 75% vs Kalshi 75% · logloss 0.5086 vs 0.5091 | — |

**All weeks:** 5379 windows · right 74% vs Kalshi 74% · logloss 0.5041 vs 0.5026 · edge bets 112: won 56%, ROI +1%

**All months:** 21149 windows · right 75% vs Kalshi 75% · logloss 0.5004 vs 0.5007

| Month | Result |
|---|---|
| 2026-09 | 822 windows · right 76% vs Kalshi 76% · logloss 0.4795 vs 0.4813 |
| 2026-10 | 8744 windows · right 76% vs Kalshi 75% · logloss 0.4949 vs 0.4954 |
| 2026-11 | 11583 windows · right 75% vs Kalshi 75% · logloss 0.5059 vs 0.5062 |

Strongest signals: `sgap` +0.045, `tleft` -0.043, `s_US` -0.029, `dmid5` +0.022, `m_BTC` +0.020

## Cheap-spike alerts
Contracts at 20¢ or less, 2-13 min left. Buy at the ask + fee, sell at 2x (at least +10¢) if the bid gets there before the close, otherwise hold to settlement. Alert when expected profit ≥ 3¢ per contract.

| Market | Weeks test | Months test | Proven |
|---|---|---|---|
| DOGE | setups 2,309, target reached normally 24% | setups 10,568, target reached normally 22% | — |
| XRP | setups 2,263, target reached normally 21% | setups 10,424, target reached normally 22% | — |
| ETH | setups 2,338, target reached normally 22% | setups 9,817, target reached normally 24% | — |
| BTC | setups 2,374, target reached normally 21% | setups 9,598, target reached normally 22% | — |
| SOL | setups 2,233, target reached normally 22% | setups 10,123, target reached normally 22% | — |
| NEAR | setups 2,376, target reached normally 22% | setups 10,082, target reached normally 22% | — |
| HYPE | setups 2,348, target reached normally 18% | setups 10,088, target reached normally 24% | — |
| BNB | setups 2,381, target reached normally 22% | setups 9,842, target reached normally 21% | — |
| ZEC | setups 2,475, target reached normally 21% | setups 9,592, target reached normally 22% | — |

**All weeks:** setups 21,097, target reached normally 22%

**All months:** setups 90,134, target reached normally 22%

## Wave alerts (buy near the low, cash out before the close)
Either side at 12-60¢ with 4-13 min left. Buy at the ask + fee, sell when the bid is 12¢ higher, otherwise hold to settlement. Alert when expected profit ≥ 3¢.

| Market | Weeks test | Months test | Proven |
|---|---|---|---|
| DOGE | setups 5,929, target reached normally 56% | setups 22,122, target reached normally 55% | — |
| XRP | setups 5,812, target reached normally 56% | setups 22,222, target reached normally 55% | — |
| ETH | setups 5,755, target reached normally 55% | setups 22,919, target reached normally 56% | — |
| BTC | setups 5,838, target reached normally 56% | setups 23,636, target reached normally 56% | — |
| SOL | setups 5,881, target reached normally 56% | setups 22,546, target reached normally 56% | — |
| NEAR | setups 5,736, target reached normally 57% | setups 22,539, target reached normally 56% | — |
| HYPE | setups 5,788, target reached normally 56% | setups 22,312, target reached normally 56% | — |
| BNB | setups 5,701, target reached normally 54% | setups 22,379, target reached normally 55% | — |
| ZEC | setups 5,615, target reached normally 56% | setups 20,858, target reached normally 56% | — |
