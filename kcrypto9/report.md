# Kalshi crypto 15-min model report
Trained 2026-12-08 06:39 ET

Model = Kalshi's own price + what it misses (quote changes, spread, volume, order flow, big-money flow, time left, session, market).
**Weeks** = trained on the older 70% of the last 3 weeks, tested on the newest 30%. **Months** = trained on the 3 weeks, tested on older months it never saw. Edge bets buy at the ask + fee when the model beats it by 4+ pts (≤70¢), held to settlement.
Order-flow coverage: 0% of rows · commodity whale events on file: 354016

| Market | Weeks test | Months test | Proven |
|---|---|---|---|
| DOGE | 598 windows · right 73% vs Kalshi 74% · logloss 0.5234 vs 0.5218 · edge bets 38: won 47%, ROI -15% | 2492 windows · right 76% vs Kalshi 76% · logloss 0.4903 vs 0.4899 · edge bets 1: won 100%, ROI +108% | — |
| XRP | 598 windows · right 72% vs Kalshi 72% · logloss 0.5248 vs 0.5207 · edge bets 16: won 56%, ROI -3% | 2493 windows · right 76% vs Kalshi 76% · logloss 0.49 vs 0.4899 | — |
| ETH | 598 windows · right 76% vs Kalshi 76% · logloss 0.4929 vs 0.4871 · edge bets 57: won 51%, ROI -10% | 2496 windows · right 76% vs Kalshi 76% · logloss 0.4965 vs 0.4962 | — |
| BTC | 598 windows · right 74% vs Kalshi 74% · logloss 0.5109 vs 0.5106 · edge bets 8: won 25%, ROI -57% | 2496 windows · right 74% vs Kalshi 74% · logloss 0.5105 vs 0.5111 | — |
| SOL | 596 windows · right 74% vs Kalshi 74% · logloss 0.5152 vs 0.5151 · edge bets 13: won 54%, ROI -0% | 2497 windows · right 76% vs Kalshi 76% · logloss 0.4948 vs 0.495 | — |
| NEAR | 597 windows · right 74% vs Kalshi 74% · logloss 0.5077 vs 0.5051 · edge bets 14: won 57%, ROI +4% | 2494 windows · right 75% vs Kalshi 75% · logloss 0.4982 vs 0.4991 | — |
| HYPE | 597 windows · right 74% vs Kalshi 74% · logloss 0.5075 vs 0.5063 · edge bets 9: won 44%, ROI -21% | 2493 windows · right 75% vs Kalshi 75% · logloss 0.507 vs 0.5069 | — |
| BNB | 598 windows · right 76% vs Kalshi 76% · logloss 0.4885 vs 0.4842 · edge bets 21: won 33%, ROI -40% | 2491 windows · right 75% vs Kalshi 75% · logloss 0.5027 vs 0.5025 | — |
| ZEC | 598 windows · right 74% vs Kalshi 74% · logloss 0.5083 vs 0.5054 · edge bets 1: won 100%, ROI +43% | 2340 windows · right 75% vs Kalshi 75% · logloss 0.5086 vs 0.509 | — |

**All weeks:** 5378 windows · right 74% vs Kalshi 74% · logloss 0.5088 vs 0.5063 · edge bets 177: won 48%, ROI -15%

**All months:** 22292 windows · right 75% vs Kalshi 75% · logloss 0.4998 vs 0.4999 · edge bets 1: won 100%, ROI +108%

| Month | Result |
|---|---|
| 2026-09 | 822 windows · right 76% vs Kalshi 76% · logloss 0.4794 vs 0.4813 · edge bets 1: won 100%, ROI +108% |
| 2026-10 | 8744 windows · right 76% vs Kalshi 75% · logloss 0.4951 vs 0.4954 |
| 2026-11 | 12726 windows · right 75% vs Kalshi 75% · logloss 0.5044 vs 0.5042 |

Strongest signals: `tleft` -0.042, `sgap` +0.038, `s_US` -0.026, `s_ASIA` +0.023, `dmid5` +0.019

## Cheap-spike alerts
Contracts at 20¢ or less, 2-13 min left. Buy at the ask + fee, sell at 2x (at least +10¢) if the bid gets there before the close, otherwise hold to settlement. Alert when expected profit ≥ 3¢ per contract.

| Market | Weeks test | Months test | Proven |
|---|---|---|---|
| DOGE | setups 2,308, target reached normally 23% | setups 11,113, target reached normally 22% | — |
| XRP | setups 2,184, target reached normally 22% | setups 10,926, target reached normally 22% | — |
| ETH | setups 2,232, target reached normally 20% | setups 10,317, target reached normally 24% | — |
| BTC | setups 2,263, target reached normally 20% | setups 10,099, target reached normally 22% | — |
| SOL | setups 2,219, target reached normally 22% | setups 10,663, target reached normally 22% | — |
| NEAR | setups 2,322, target reached normally 22% | setups 10,656, target reached normally 22% | — |
| HYPE | setups 2,234, target reached normally 18% | setups 10,595, target reached normally 24% | — |
| BNB | setups 2,298, target reached normally 22% | setups 10,359, target reached normally 21% | — |
| ZEC | setups 2,466, target reached normally 20% | setups 10,109, target reached normally 22% | — |

**All weeks:** setups 20,526, target reached normally 21%

**All months:** setups 94,837, target reached normally 22%

## Wave alerts (buy near the low, cash out before the close)
Either side at 12-60¢ with 4-13 min left. Buy at the ask + fee, sell when the bid is 12¢ higher, otherwise hold to settlement. Alert when expected profit ≥ 3¢.

| Market | Weeks test | Months test | Proven |
|---|---|---|---|
| DOGE | setups 5,962, target reached normally 58% | setups 23,271, target reached normally 55% | — |
| XRP | setups 5,902, target reached normally 57% | setups 23,376, target reached normally 55% | — |
| ETH | setups 5,937, target reached normally 55% | setups 24,114, target reached normally 56% | — |
| BTC | setups 6,020, target reached normally 56% | setups 24,864, target reached normally 56% | — |
| SOL | setups 5,939, target reached normally 56% | setups 23,739, target reached normally 56% | — |
| NEAR | setups 5,878, target reached normally 57% | setups 23,679, target reached normally 56% | — |
| HYPE | setups 5,959, target reached normally 55% | setups 23,511, target reached normally 56% | — |
| BNB | setups 5,801, target reached normally 55% | setups 23,623, target reached normally 55% | — |
| ZEC | setups 5,610, target reached normally 56% | setups 22,059, target reached normally 56% | — |
