# Kalshi crypto 15-min model report
Trained 2026-12-17 23:11 ET

Model = Kalshi's own price + what it misses (quote changes, spread, volume, order flow, big-money flow, time left, session, market).
**Weeks** = trained on the older 70% of the last 3 weeks, tested on the newest 30%. **Months** = trained on the 3 weeks, tested on older months it never saw. Edge bets buy at the ask + fee when the model beats it by 4+ pts (≤70¢), held to settlement.
Order-flow coverage: 0% of rows · commodity whale events on file: 600469

| Market | Weeks test | Months test | Proven |
|---|---|---|---|
| DOGE | 598 windows · right 74% vs Kalshi 74% · logloss 0.5293 vs 0.529 | 3406 windows · right 75% vs Kalshi 75% · logloss 0.4986 vs 0.4975 | — |
| XRP | 598 windows · right 76% vs Kalshi 76% · logloss 0.4856 vs 0.4866 | 3407 windows · right 76% vs Kalshi 76% · logloss 0.4997 vs 0.4995 | — |
| ETH | 596 windows · right 76% vs Kalshi 76% · logloss 0.4859 vs 0.4857 | 3410 windows · right 75% vs Kalshi 75% · logloss 0.5045 vs 0.5043 | — |
| BTC | 598 windows · right 76% vs Kalshi 75% · logloss 0.491 vs 0.4908 | 3410 windows · right 74% vs Kalshi 74% · logloss 0.5159 vs 0.5137 · edge bets 3: won 33%, ROI -39% | — |
| SOL | 597 windows · right 75% vs Kalshi 74% · logloss 0.5061 vs 0.5056 | 3411 windows · right 75% vs Kalshi 75% · logloss 0.4998 vs 0.4994 | — |
| NEAR | 597 windows · right 72% vs Kalshi 72% · logloss 0.5326 vs 0.5334 | 3408 windows · right 75% vs Kalshi 75% · logloss 0.5002 vs 0.5002 | — |
| HYPE | 598 windows · right 74% vs Kalshi 74% · logloss 0.5115 vs 0.5107 | 3407 windows · right 74% vs Kalshi 74% · logloss 0.5127 vs 0.512 | — |
| BNB | 598 windows · right 76% vs Kalshi 76% · logloss 0.4914 vs 0.4916 | 3405 windows · right 75% vs Kalshi 75% · logloss 0.5032 vs 0.5022 | — |
| ZEC | 598 windows · right 76% vs Kalshi 76% · logloss 0.4842 vs 0.485 | 3254 windows · right 74% vs Kalshi 74% · logloss 0.5073 vs 0.5075 | — |

**All weeks:** 5378 windows · right 75% vs Kalshi 75% · logloss 0.502 vs 0.5021

**All months:** 30518 windows · right 75% vs Kalshi 75% · logloss 0.5047 vs 0.504 · edge bets 3: won 33%, ROI -39%

| Month | Result |
|---|---|
| 2026-09 | 822 windows · right 77% vs Kalshi 76% · logloss 0.4806 vs 0.4813 |
| 2026-10 | 8744 windows · right 76% vs Kalshi 75% · logloss 0.4958 vs 0.4954 · edge bets 2: won 50%, ROI -15% |
| 2026-11 | 20952 windows · right 74% vs Kalshi 74% · logloss 0.5093 vs 0.5085 · edge bets 1: won 0%, ROI -100% |

Strongest signals: `svz` -0.022, `s_US` -0.022, `tleft` -0.020, `s_ASIA` +0.018, `m_NEAR` -0.017

## Cheap-spike alerts
Contracts at 20¢ or less, 2-13 min left. Buy at the ask + fee, sell at 2x (at least +10¢) if the bid gets there before the close, otherwise hold to settlement. Alert when expected profit ≥ 3¢ per contract.

| Market | Weeks test | Months test | Proven |
|---|---|---|---|
| DOGE | setups 2,235, target reached normally 24% | setups 14,684, target reached normally 22% | — |
| XRP | setups 2,263, target reached normally 22% | setups 14,767, target reached normally 23% | — |
| ETH | setups 2,368, target reached normally 21% | setups 13,934, target reached normally 24% | — |
| BTC | setups 2,223, target reached normally 19% | setups 13,725, target reached normally 22% | — |
| SOL | setups 2,272, target reached normally 21% | setups 14,367, target reached normally 22% | — |
| NEAR | setups 2,030, target reached normally 21% | setups 14,488, target reached normally 23% | — |
| HYPE | setups 2,265, target reached normally 21% | setups 14,205, target reached normally 23% | — |
| BNB | setups 2,382, target reached normally 22% | setups 14,047, target reached normally 22% | — |
| ZEC | setups 2,368, target reached normally 20% | setups 13,716, target reached normally 22% | — |

**All weeks:** setups 20,406, target reached normally 21%

**All months:** setups 127,933, target reached normally 22%

## Wave alerts (buy near the low, cash out before the close)
Either side at 12-60¢ with 4-13 min left. Buy at the ask + fee, sell when the bid is 12¢ higher, otherwise hold to settlement. Alert when expected profit ≥ 3¢.

| Market | Weeks test | Months test | Proven |
|---|---|---|---|
| DOGE | setups 6,138, target reached normally 58% | setups 32,492, target reached normally 56% | — |
| XRP | setups 6,066, target reached normally 57% | setups 32,075, target reached normally 56% | — |
| ETH | setups 5,853, target reached normally 55% | setups 33,210, target reached normally 57% | — |
| BTC | setups 6,152, target reached normally 57% | setups 34,018, target reached normally 57% | — |
| SOL | setups 6,153, target reached normally 58% | setups 32,761, target reached normally 56% | — |
| NEAR | setups 6,300, target reached normally 59% | setups 32,474, target reached normally 56% | — |
| HYPE | setups 6,088, target reached normally 58% | setups 32,503, target reached normally 57% | — |
| BNB | setups 5,854, target reached normally 56% | setups 32,444, target reached normally 56% | — |
| ZEC | setups 5,918, target reached normally 55% | setups 31,042, target reached normally 56% | — |
