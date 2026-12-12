# Kalshi crypto 15-min model report
Trained 2026-12-12 10:13 ET

Model = Kalshi's own price + what it misses (quote changes, spread, volume, order flow, big-money flow, time left, session, market).
**Weeks** = trained on the older 70% of the last 3 weeks, tested on the newest 30%. **Months** = trained on the 3 weeks, tested on older months it never saw. Edge bets buy at the ask + fee when the model beats it by 4+ pts (≤70¢), held to settlement.
Order-flow coverage: 0% of rows · commodity whale events on file: 461924

| Market | Weeks test | Months test | Proven |
|---|---|---|---|
| DOGE | 598 windows · right 72% vs Kalshi 72% · logloss 0.5394 vs 0.5389 · edge bets 5: won 40%, ROI -32% | 2882 windows · right 76% vs Kalshi 76% · logloss 0.493 vs 0.492 | — |
| XRP | 598 windows · right 69% vs Kalshi 69% · logloss 0.5621 vs 0.5624 · edge bets 3: won 100%, ROI +61% | 2883 windows · right 76% vs Kalshi 76% · logloss 0.496 vs 0.4962 | — |
| ETH | 598 windows · right 74% vs Kalshi 74% · logloss 0.5232 vs 0.5226 · edge bets 1: won 0%, ROI -100% | 2886 windows · right 75% vs Kalshi 75% · logloss 0.4999 vs 0.4999 | — |
| BTC | 598 windows · right 73% vs Kalshi 73% · logloss 0.5249 vs 0.5265 · edge bets 2: won 100%, ROI +102% | 2886 windows · right 74% vs Kalshi 74% · logloss 0.5133 vs 0.5123 | — |
| SOL | 597 windows · right 70% vs Kalshi 71% · logloss 0.5647 vs 0.5635 · edge bets 2: won 0%, ROI -100% | 2887 windows · right 75% vs Kalshi 75% · logloss 0.4998 vs 0.4997 | — |
| NEAR | 597 windows · right 73% vs Kalshi 73% · logloss 0.5143 vs 0.5149 · edge bets 2: won 0%, ROI -100% | 2884 windows · right 75% vs Kalshi 75% · logloss 0.5012 vs 0.5018 | — |
| HYPE | 597 windows · right 75% vs Kalshi 75% · logloss 0.5002 vs 0.498 · edge bets 2: won 0%, ROI -100% | 2883 windows · right 75% vs Kalshi 75% · logloss 0.5107 vs 0.5105 | — |
| BNB | 598 windows · right 74% vs Kalshi 74% · logloss 0.5196 vs 0.5176 · edge bets 3: won 33%, ROI -36% | 2881 windows · right 75% vs Kalshi 75% · logloss 0.5 vs 0.4997 | — |
| ZEC | 598 windows · right 74% vs Kalshi 74% · logloss 0.5182 vs 0.5174 · edge bets 3: won 0%, ROI -100% | 2730 windows · right 74% vs Kalshi 74% · logloss 0.5086 vs 0.509 | — |

**All weeks:** 5379 windows · right 73% vs Kalshi 73% · logloss 0.5297 vs 0.5291 · edge bets 23: won 35%, ROI -38%

**All months:** 25802 windows · right 75% vs Kalshi 75% · logloss 0.5025 vs 0.5023

| Month | Result |
|---|---|
| 2026-09 | 822 windows · right 76% vs Kalshi 76% · logloss 0.4801 vs 0.4813 |
| 2026-10 | 8744 windows · right 76% vs Kalshi 75% · logloss 0.4953 vs 0.4954 |
| 2026-11 | 16236 windows · right 75% vs Kalshi 75% · logloss 0.5075 vs 0.5072 |

Strongest signals: `tleft` -0.030, `s_US` -0.025, `s_ASIA` +0.019, `sgap` +0.017, `m_NEAR` -0.016

## Cheap-spike alerts
Contracts at 20¢ or less, 2-13 min left. Buy at the ask + fee, sell at 2x (at least +10¢) if the bid gets there before the close, otherwise hold to settlement. Alert when expected profit ≥ 3¢ per contract.

| Market | Weeks test | Months test | Proven |
|---|---|---|---|
| DOGE | setups 2,115, target reached normally 21% | setups 12,696, target reached normally 22% | — |
| XRP | setups 2,033, target reached normally 24% | setups 12,595, target reached normally 22% | — |
| ETH | setups 2,130, target reached normally 24% | setups 11,914, target reached normally 24% | — |
| BTC | setups 2,081, target reached normally 24% | setups 11,757, target reached normally 22% | — |
| SOL | setups 2,164, target reached normally 26% | setups 12,275, target reached normally 22% | — |
| NEAR | setups 2,248, target reached normally 23% | setups 12,338, target reached normally 22% | — |
| HYPE | setups 2,260, target reached normally 21% | setups 12,210, target reached normally 24% | — |
| BNB | setups 2,197, target reached normally 24% | setups 12,001, target reached normally 21% | — |
| ZEC | setups 2,317, target reached normally 21% | setups 11,653, target reached normally 22% | — |

**All weeks:** setups 19,545, target reached normally 23%

**All months:** setups 109,439, target reached normally 22%

## Wave alerts (buy near the low, cash out before the close)
Either side at 12-60¢ with 4-13 min left. Buy at the ask + fee, sell when the bid is 12¢ higher, otherwise hold to settlement. Alert when expected profit ≥ 3¢.

| Market | Weeks test | Months test | Proven |
|---|---|---|---|
| DOGE | setups 6,342, target reached normally 59% | setups 26,978, target reached normally 56% | — |
| XRP | setups 6,371, target reached normally 60% | setups 26,881, target reached normally 55% | — |
| ETH | setups 6,172, target reached normally 58% | setups 27,828, target reached normally 56% | — |
| BTC | setups 6,412, target reached normally 58% | setups 28,617, target reached normally 57% | — |
| SOL | setups 6,204, target reached normally 60% | setups 27,445, target reached normally 56% | — |
| NEAR | setups 6,152, target reached normally 58% | setups 27,317, target reached normally 56% | — |
| HYPE | setups 6,092, target reached normally 55% | setups 27,198, target reached normally 56% | — |
| BNB | setups 6,035, target reached normally 57% | setups 27,265, target reached normally 55% | — |
| ZEC | setups 5,818, target reached normally 57% | setups 25,855, target reached normally 56% | — |
