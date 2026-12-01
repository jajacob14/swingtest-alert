# Kalshi crypto 15-min model report
Trained 2026-12-01 11:26 ET

Model = Kalshi's own price + what it misses (quote changes, spread, volume, order flow, big-money flow, time left, session, market).
**Weeks** = trained on the older 70% of the last 3 weeks, tested on the newest 30%. **Months** = trained on the 3 weeks, tested on older months it never saw. Edge bets buy at the ask + fee when the model beats it by 4+ pts (≤70¢), held to settlement.
Order-flow coverage: 0% of rows · commodity whale events on file: 173261

| Market | Weeks test | Months test | Proven |
|---|---|---|---|
| DOGE | 598 windows · right 73% vs Kalshi 73% · logloss 0.5193 vs 0.5196 · edge bets 43: won 46%, ROI -17% | 1847 windows · right 76% vs Kalshi 76% · logloss 0.479 vs 0.4807 · edge bets 11: won 73%, ROI +33% | — |
| XRP | 598 windows · right 72% vs Kalshi 72% · logloss 0.5214 vs 0.5193 · edge bets 39: won 46%, ROI -12% | 1848 windows · right 76% vs Kalshi 76% · logloss 0.4934 vs 0.4932 · edge bets 3: won 100%, ROI +76% | — |
| ETH | 597 windows · right 74% vs Kalshi 74% · logloss 0.5111 vs 0.5099 · edge bets 33: won 52%, ROI -2% | 1851 windows · right 76% vs Kalshi 76% · logloss 0.4933 vs 0.4922 · edge bets 1: won 100%, ROI +96% | — |
| BTC | 597 windows · right 71% vs Kalshi 72% · logloss 0.5346 vs 0.5308 · edge bets 91: won 46%, ROI -15% | 1851 windows · right 74% vs Kalshi 74% · logloss 0.513 vs 0.5145 · edge bets 60: won 67%, ROI +18% | — |
| SOL | 597 windows · right 73% vs Kalshi 73% · logloss 0.5269 vs 0.5264 · edge bets 36: won 53%, ROI -8% | 1852 windows · right 76% vs Kalshi 76% · logloss 0.497 vs 0.4969 · edge bets 5: won 60%, ROI +18% | — |
| NEAR | 598 windows · right 74% vs Kalshi 74% · logloss 0.5095 vs 0.5097 · edge bets 48: won 58%, ROI +6% | 1849 windows · right 75% vs Kalshi 75% · logloss 0.4981 vs 0.4994 · edge bets 11: won 82%, ROI +40% | — |
| HYPE | 598 windows · right 74% vs Kalshi 74% · logloss 0.5176 vs 0.5164 · edge bets 28: won 50%, ROI -12% | 1848 windows · right 75% vs Kalshi 75% · logloss 0.5008 vs 0.5026 · edge bets 6: won 83%, ROI +42% | — |
| BNB | 598 windows · right 74% vs Kalshi 74% · logloss 0.5083 vs 0.5066 · edge bets 61: won 61%, ROI +12% | 1846 windows · right 76% vs Kalshi 76% · logloss 0.4902 vs 0.4911 · edge bets 48: won 60%, ROI +12% | — |
| ZEC | 598 windows · right 76% vs Kalshi 76% · logloss 0.4946 vs 0.4922 · edge bets 28: won 57%, ROI -3% | 1695 windows · right 75% vs Kalshi 75% · logloss 0.5023 vs 0.5032 | — |

**All weeks:** 5379 windows · right 73% vs Kalshi 74% · logloss 0.516 vs 0.5146 · edge bets 407: won 52%, ROI -6%

**All months:** 16487 windows · right 76% vs Kalshi 75% · logloss 0.4964 vs 0.4971 · edge bets 145: won 68%, ROI +22%

| Month | Result |
|---|---|
| 2026-09 | 822 windows · right 76% vs Kalshi 76% · logloss 0.4794 vs 0.4813 · edge bets 3: won 33%, ROI -33% |
| 2026-10 | 8744 windows · right 76% vs Kalshi 75% · logloss 0.4947 vs 0.4954 · edge bets 63: won 64%, ROI +16% |
| 2026-11 | 6921 windows · right 75% vs Kalshi 75% · logloss 0.5005 vs 0.5011 · edge bets 79: won 72%, ROI +29% |

Strongest signals: `sgap` +0.069, `s_US` -0.037, `tleft` -0.036, `dmid5` +0.032, `sr1` +0.025

## Cheap-spike alerts
Contracts at 20¢ or less, 2-13 min left. Buy at the ask + fee, sell at 2x (at least +10¢) if the bid gets there before the close, otherwise hold to settlement. Alert when expected profit ≥ 3¢ per contract.

| Market | Weeks test | Months test | Proven |
|---|---|---|---|
| DOGE | setups 2,316, target reached normally 23% | setups 8,296, target reached normally 21% | — |
| XRP | setups 2,451, target reached normally 23% | setups 8,163, target reached normally 22% | — |
| ETH | setups 2,236, target reached normally 22% | setups 7,682, target reached normally 22% | — |
| BTC | setups 2,279, target reached normally 22% | setups 7,459, target reached normally 21% | — |
| SOL | setups 2,384, target reached normally 23% | setups 7,944, target reached normally 22% | — |
| NEAR | setups 2,449, target reached normally 25% | setups 7,925, target reached normally 22% | — |
| HYPE | setups 2,283, target reached normally 21% | setups 7,901, target reached normally 23% | — |
| BNB | setups 2,318, target reached normally 21% | setups 7,688, target reached normally 21% | — |
| ZEC | setups 2,449, target reached normally 21% | setups 7,429, target reached normally 21% | — |

**All weeks:** setups 21,165, target reached normally 22%

**All months:** setups 70,487, target reached normally 22%

## Wave alerts (buy near the low, cash out before the close)
Either side at 12-60¢ with 4-13 min left. Buy at the ask + fee, sell when the bid is 12¢ higher, otherwise hold to settlement. Alert when expected profit ≥ 3¢.

| Market | Weeks test | Months test | Proven |
|---|---|---|---|
| DOGE | setups 6,096, target reached normally 58% | setups 17,315, target reached normally 55% | — |
| XRP | setups 5,865, target reached normally 59% | setups 17,380, target reached normally 55% | — |
| ETH | setups 6,074, target reached normally 57% | setups 17,981, target reached normally 56% | — |
| BTC | setups 6,322, target reached normally 58% | setups 18,590, target reached normally 56% | — |
| SOL | setups 5,950, target reached normally 57% | setups 17,557, target reached normally 56% | — |
| NEAR | setups 5,872, target reached normally 59% | setups 17,560, target reached normally 56% | — |
| HYPE | setups 6,009, target reached normally 57% | setups 17,423, target reached normally 56% | — |
| BNB | setups 6,062, target reached normally 58% | setups 17,507, target reached normally 55% | — |
| ZEC | setups 5,823, target reached normally 57% | setups 15,864, target reached normally 56% | — |
