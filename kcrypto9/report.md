# Kalshi crypto 15-min model report
Trained 2026-12-14 14:52 ET

Model = Kalshi's own price + what it misses (quote changes, spread, volume, order flow, big-money flow, time left, session, market).
**Weeks** = trained on the older 70% of the last 3 weeks, tested on the newest 30%. **Months** = trained on the 3 weeks, tested on older months it never saw. Edge bets buy at the ask + fee when the model beats it by 4+ pts (≤70¢), held to settlement.
Order-flow coverage: 0% of rows · commodity whale events on file: 514815

| Market | Weeks test | Months test | Proven |
|---|---|---|---|
| DOGE | 597 windows · right 72% vs Kalshi 72% · logloss 0.5395 vs 0.539 | 3093 windows · right 76% vs Kalshi 76% · logloss 0.4919 vs 0.4905 | — |
| XRP | 598 windows · right 71% vs Kalshi 70% · logloss 0.5436 vs 0.5445 | 3094 windows · right 76% vs Kalshi 76% · logloss 0.4958 vs 0.4957 | — |
| ETH | 598 windows · right 75% vs Kalshi 75% · logloss 0.5113 vs 0.5115 | 3097 windows · right 75% vs Kalshi 75% · logloss 0.4998 vs 0.4993 | — |
| BTC | 598 windows · right 75% vs Kalshi 74% · logloss 0.5101 vs 0.5107 · edge bets 2: won 50%, ROI -12% | 3097 windows · right 74% vs Kalshi 74% · logloss 0.5139 vs 0.511 · edge bets 10: won 40%, ROI -24% | — |
| SOL | 597 windows · right 72% vs Kalshi 72% · logloss 0.5404 vs 0.5388 | 3098 windows · right 75% vs Kalshi 75% · logloss 0.4987 vs 0.4984 | — |
| NEAR | 598 windows · right 72% vs Kalshi 72% · logloss 0.5233 vs 0.5242 | 3095 windows · right 75% vs Kalshi 75% · logloss 0.5012 vs 0.5011 | — |
| HYPE | 598 windows · right 75% vs Kalshi 75% · logloss 0.5084 vs 0.505 | 3094 windows · right 75% vs Kalshi 74% · logloss 0.5125 vs 0.5115 | — |
| BNB | 598 windows · right 75% vs Kalshi 75% · logloss 0.507 vs 0.5057 | 3092 windows · right 75% vs Kalshi 75% · logloss 0.4996 vs 0.4984 · edge bets 1: won 100%, ROI +82% | — |
| ZEC | 597 windows · right 77% vs Kalshi 77% · logloss 0.4797 vs 0.4801 | 2941 windows · right 74% vs Kalshi 74% · logloss 0.5095 vs 0.5093 | — |

**All weeks:** 5379 windows · right 74% vs Kalshi 74% · logloss 0.5182 vs 0.5178 · edge bets 2: won 50%, ROI -12%

**All months:** 27701 windows · right 75% vs Kalshi 75% · logloss 0.5025 vs 0.5017 · edge bets 11: won 46%, ROI -14%

| Month | Result |
|---|---|
| 2026-09 | 822 windows · right 76% vs Kalshi 76% · logloss 0.4802 vs 0.4813 |
| 2026-10 | 8744 windows · right 76% vs Kalshi 75% · logloss 0.4959 vs 0.4954 · edge bets 4: won 50%, ROI -11% |
| 2026-11 | 18135 windows · right 75% vs Kalshi 75% · logloss 0.5068 vs 0.5056 · edge bets 7: won 43%, ROI -15% |

Strongest signals: `s_ASIA` +0.025, `svz` -0.023, `tleft` -0.022, `s_US` -0.022, `m_NEAR` -0.017

## Cheap-spike alerts
Contracts at 20¢ or less, 2-13 min left. Buy at the ask + fee, sell at 2x (at least +10¢) if the bid gets there before the close, otherwise hold to settlement. Alert when expected profit ≥ 3¢ per contract.

| Market | Weeks test | Months test | Proven |
|---|---|---|---|
| DOGE | setups 2,117, target reached normally 22% | setups 13,540, target reached normally 22% | — |
| XRP | setups 2,131, target reached normally 23% | setups 13,477, target reached normally 22% | — |
| ETH | setups 2,184, target reached normally 22% | setups 12,746, target reached normally 24% | — |
| BTC | setups 2,062, target reached normally 22% | setups 12,552, target reached normally 22% | — |
| SOL | setups 2,174, target reached normally 24% | setups 13,121, target reached normally 22% | — |
| NEAR | setups 2,170, target reached normally 22% | setups 13,220, target reached normally 22% | — |
| HYPE | setups 2,268, target reached normally 22% | setups 13,030, target reached normally 24% | — |
| BNB | setups 2,270, target reached normally 24% | setups 12,864, target reached normally 21% | — |
| ZEC | setups 2,352, target reached normally 21% | setups 12,474, target reached normally 22% | — |

**All weeks:** setups 19,728, target reached normally 22%

**All months:** setups 117,024, target reached normally 22%

## Wave alerts (buy near the low, cash out before the close)
Either side at 12-60¢ with 4-13 min left. Buy at the ask + fee, sell when the bid is 12¢ higher, otherwise hold to settlement. Alert when expected profit ≥ 3¢.

| Market | Weeks test | Months test | Proven |
|---|---|---|---|
| DOGE | setups 6,332, target reached normally 58% | setups 29,126, target reached normally 56% | — |
| XRP | setups 6,375, target reached normally 59% | setups 28,954, target reached normally 55% | — |
| ETH | setups 6,054, target reached normally 56% | setups 29,987, target reached normally 56% | — |
| BTC | setups 6,445, target reached normally 57% | setups 30,792, target reached normally 57% | — |
| SOL | setups 6,250, target reached normally 59% | setups 29,593, target reached normally 56% | — |
| NEAR | setups 6,184, target reached normally 58% | setups 29,413, target reached normally 56% | — |
| HYPE | setups 6,103, target reached normally 56% | setups 29,344, target reached normally 57% | — |
| BNB | setups 6,002, target reached normally 56% | setups 29,312, target reached normally 55% | — |
| ZEC | setups 5,839, target reached normally 55% | setups 27,963, target reached normally 56% | — |
