# Kalshi crypto 15-min model report
Trained 2026-12-10 23:40 ET

Model = Kalshi's own price + what it misses (quote changes, spread, volume, order flow, big-money flow, time left, session, market).
**Weeks** = trained on the older 70% of the last 3 weeks, tested on the newest 30%. **Months** = trained on the 3 weeks, tested on older months it never saw. Edge bets buy at the ask + fee when the model beats it by 4+ pts (≤70¢), held to settlement.
Order-flow coverage: 0% of rows · commodity whale events on file: 424435

| Market | Weeks test | Months test | Proven |
|---|---|---|---|
| DOGE | 598 windows · right 72% vs Kalshi 72% · logloss 0.5329 vs 0.5336 · edge bets 1: won 100%, ROI +41% | 2744 windows · right 76% vs Kalshi 76% · logloss 0.4928 vs 0.492 | — |
| XRP | 598 windows · right 69% vs Kalshi 69% · logloss 0.5612 vs 0.5611 | 2745 windows · right 76% vs Kalshi 76% · logloss 0.4961 vs 0.4963 | — |
| ETH | 598 windows · right 74% vs Kalshi 75% · logloss 0.5106 vs 0.5098 | 2748 windows · right 75% vs Kalshi 75% · logloss 0.4987 vs 0.4989 | — |
| BTC | 598 windows · right 72% vs Kalshi 72% · logloss 0.5319 vs 0.5319 · edge bets 1: won 100%, ROI +117% | 2748 windows · right 74% vs Kalshi 74% · logloss 0.5119 vs 0.5119 | — |
| SOL | 597 windows · right 71% vs Kalshi 71% · logloss 0.5524 vs 0.5523 · edge bets 1: won 0%, ROI -100% | 2749 windows · right 75% vs Kalshi 75% · logloss 0.4993 vs 0.4994 | — |
| NEAR | 597 windows · right 74% vs Kalshi 74% · logloss 0.5061 vs 0.5069 | 2746 windows · right 75% vs Kalshi 75% · logloss 0.5005 vs 0.5012 | — |
| HYPE | 598 windows · right 73% vs Kalshi 73% · logloss 0.518 vs 0.5164 · edge bets 1: won 0%, ROI -100% | 2745 windows · right 75% vs Kalshi 75% · logloss 0.5097 vs 0.5095 | — |
| BNB | 598 windows · right 75% vs Kalshi 75% · logloss 0.513 vs 0.5118 · edge bets 2: won 0%, ROI -100% | 2743 windows · right 75% vs Kalshi 75% · logloss 0.4996 vs 0.4995 | — |
| ZEC | 597 windows · right 74% vs Kalshi 74% · logloss 0.5077 vs 0.5076 · edge bets 1: won 0%, ROI -100% | 2592 windows · right 74% vs Kalshi 74% · logloss 0.5116 vs 0.5118 | — |

**All weeks:** 5379 windows · right 73% vs Kalshi 73% · logloss 0.526 vs 0.5258 · edge bets 7: won 29%, ROI -46%

**All months:** 24560 windows · right 75% vs Kalshi 75% · logloss 0.5022 vs 0.5022

| Month | Result |
|---|---|
| 2026-09 | 822 windows · right 76% vs Kalshi 76% · logloss 0.4803 vs 0.4813 |
| 2026-10 | 8744 windows · right 76% vs Kalshi 75% · logloss 0.4954 vs 0.4954 |
| 2026-11 | 14994 windows · right 75% vs Kalshi 75% · logloss 0.5074 vs 0.5074 |

Strongest signals: `tleft` -0.034, `s_US` -0.025, `s_ASIA` +0.021, `sgap` +0.018, `m_NEAR` -0.015

## Cheap-spike alerts
Contracts at 20¢ or less, 2-13 min left. Buy at the ask + fee, sell at 2x (at least +10¢) if the bid gets there before the close, otherwise hold to settlement. Alert when expected profit ≥ 3¢ per contract.

| Market | Weeks test | Months test | Proven |
|---|---|---|---|
| DOGE | setups 2,208, target reached normally 21% | setups 12,132, target reached normally 22% | — |
| XRP | setups 2,103, target reached normally 23% | setups 12,002, target reached normally 22% | — |
| ETH | setups 2,143, target reached normally 22% | setups 11,367, target reached normally 24% | — |
| BTC | setups 2,125, target reached normally 23% | setups 11,177, target reached normally 22% | — |
| SOL | setups 2,162, target reached normally 23% | setups 11,728, target reached normally 22% | — |
| NEAR | setups 2,299, target reached normally 22% | setups 11,774, target reached normally 22% | — |
| HYPE | setups 2,183, target reached normally 20% | setups 11,656, target reached normally 24% | — |
| BNB | setups 2,210, target reached normally 22% | setups 11,440, target reached normally 22% | — |
| ZEC | setups 2,379, target reached normally 19% | setups 11,103, target reached normally 22% | — |

**All weeks:** setups 19,812, target reached normally 22%

**All months:** setups 104,379, target reached normally 22%

## Wave alerts (buy near the low, cash out before the close)
Either side at 12-60¢ with 4-13 min left. Buy at the ask + fee, sell when the bid is 12¢ higher, otherwise hold to settlement. Alert when expected profit ≥ 3¢.

| Market | Weeks test | Months test | Proven |
|---|---|---|---|
| DOGE | setups 6,169, target reached normally 58% | setups 25,709, target reached normally 56% | — |
| XRP | setups 6,211, target reached normally 60% | setups 25,677, target reached normally 55% | — |
| ETH | setups 6,015, target reached normally 56% | setups 26,485, target reached normally 56% | — |
| BTC | setups 6,235, target reached normally 57% | setups 27,288, target reached normally 57% | — |
| SOL | setups 6,153, target reached normally 58% | setups 26,163, target reached normally 56% | — |
| NEAR | setups 6,048, target reached normally 57% | setups 26,008, target reached normally 56% | — |
| HYPE | setups 6,120, target reached normally 56% | setups 25,890, target reached normally 56% | — |
| BNB | setups 5,991, target reached normally 56% | setups 25,996, target reached normally 55% | — |
| ZEC | setups 5,760, target reached normally 55% | setups 24,550, target reached normally 56% | — |
