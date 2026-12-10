# Kalshi crypto 15-min model report
Trained 2026-12-10 12:09 ET

Model = Kalshi's own price + what it misses (quote changes, spread, volume, order flow, big-money flow, time left, session, market).
**Weeks** = trained on the older 70% of the last 3 weeks, tested on the newest 30%. **Months** = trained on the 3 weeks, tested on older months it never saw. Edge bets buy at the ask + fee when the model beats it by 4+ pts (≤70¢), held to settlement.
Order-flow coverage: 0% of rows · commodity whale events on file: 410843

| Market | Weeks test | Months test | Proven |
|---|---|---|---|
| DOGE | 597 windows · right 73% vs Kalshi 73% · logloss 0.5233 vs 0.5234 · edge bets 3: won 33%, ROI -46% | 2698 windows · right 76% vs Kalshi 76% · logloss 0.493 vs 0.4926 | — |
| XRP | 598 windows · right 70% vs Kalshi 70% · logloss 0.5437 vs 0.5435 · edge bets 2: won 100%, ROI +60% | 2699 windows · right 76% vs Kalshi 76% · logloss 0.4953 vs 0.4955 | — |
| ETH | 598 windows · right 76% vs Kalshi 76% · logloss 0.4957 vs 0.4941 · edge bets 2: won 0%, ROI -100% | 2702 windows · right 76% vs Kalshi 76% · logloss 0.497 vs 0.497 | — |
| BTC | 597 windows · right 73% vs Kalshi 72% · logloss 0.5311 vs 0.531 · edge bets 4: won 100%, ROI +69% | 2702 windows · right 74% vs Kalshi 74% · logloss 0.5109 vs 0.5109 | — |
| SOL | 598 windows · right 72% vs Kalshi 72% · logloss 0.5359 vs 0.5359 · edge bets 1: won 0%, ROI -100% | 2703 windows · right 75% vs Kalshi 75% · logloss 0.4984 vs 0.4986 | — |
| NEAR | 598 windows · right 74% vs Kalshi 74% · logloss 0.5043 vs 0.5041 · edge bets 1: won 0%, ROI -100% | 2700 windows · right 75% vs Kalshi 75% · logloss 0.4992 vs 0.5 | — |
| HYPE | 598 windows · right 74% vs Kalshi 74% · logloss 0.5067 vs 0.5042 · edge bets 2: won 0%, ROI -100% | 2699 windows · right 75% vs Kalshi 75% · logloss 0.5105 vs 0.5103 | — |
| BNB | 597 windows · right 75% vs Kalshi 76% · logloss 0.499 vs 0.4972 · edge bets 3: won 33%, ROI -36% | 2697 windows · right 75% vs Kalshi 75% · logloss 0.4993 vs 0.4993 | — |
| ZEC | 598 windows · right 74% vs Kalshi 74% · logloss 0.505 vs 0.5043 · edge bets 3: won 0%, ROI -100% | 2546 windows · right 75% vs Kalshi 74% · logloss 0.5104 vs 0.5106 | — |

**All weeks:** 5379 windows · right 74% vs Kalshi 74% · logloss 0.5161 vs 0.5153 · edge bets 21: won 38%, ROI -33%

**All months:** 24146 windows · right 75% vs Kalshi 75% · logloss 0.5015 vs 0.5016

| Month | Result |
|---|---|
| 2026-09 | 822 windows · right 76% vs Kalshi 76% · logloss 0.4802 vs 0.4813 |
| 2026-10 | 8744 windows · right 76% vs Kalshi 75% · logloss 0.4952 vs 0.4954 |
| 2026-11 | 14580 windows · right 75% vs Kalshi 75% · logloss 0.5065 vs 0.5065 |

Strongest signals: `tleft` -0.033, `s_US` -0.020, `sgap` +0.018, `dmid5` +0.017, `s_ASIA` +0.017

## Cheap-spike alerts
Contracts at 20¢ or less, 2-13 min left. Buy at the ask + fee, sell at 2x (at least +10¢) if the bid gets there before the close, otherwise hold to settlement. Alert when expected profit ≥ 3¢ per contract.

| Market | Weeks test | Months test | Proven |
|---|---|---|---|
| DOGE | setups 2,225, target reached normally 20% | setups 11,916, target reached normally 22% | — |
| XRP | setups 2,130, target reached normally 22% | setups 11,794, target reached normally 22% | — |
| ETH | setups 2,162, target reached normally 21% | setups 11,166, target reached normally 24% | — |
| BTC | setups 2,138, target reached normally 22% | setups 10,958, target reached normally 22% | — |
| SOL | setups 2,167, target reached normally 22% | setups 11,519, target reached normally 22% | — |
| NEAR | setups 2,319, target reached normally 21% | setups 11,571, target reached normally 22% | — |
| HYPE | setups 2,193, target reached normally 18% | setups 11,425, target reached normally 24% | — |
| BNB | setups 2,201, target reached normally 20% | setups 11,230, target reached normally 21% | — |
| ZEC | setups 2,392, target reached normally 19% | setups 10,957, target reached normally 22% | — |

**All weeks:** setups 19,927, target reached normally 21%

**All months:** setups 102,536, target reached normally 22%

## Wave alerts (buy near the low, cash out before the close)
Either side at 12-60¢ with 4-13 min left. Buy at the ask + fee, sell when the bid is 12¢ higher, otherwise hold to settlement. Alert when expected profit ≥ 3¢.

| Market | Weeks test | Months test | Proven |
|---|---|---|---|
| DOGE | setups 6,148, target reached normally 57% | setups 25,276, target reached normally 56% | — |
| XRP | setups 6,108, target reached normally 58% | setups 25,264, target reached normally 55% | — |
| ETH | setups 5,981, target reached normally 55% | setups 26,047, target reached normally 56% | — |
| BTC | setups 6,222, target reached normally 56% | setups 26,891, target reached normally 57% | — |
| SOL | setups 6,141, target reached normally 57% | setups 25,728, target reached normally 56% | — |
| NEAR | setups 5,986, target reached normally 57% | setups 25,563, target reached normally 56% | — |
| HYPE | setups 6,089, target reached normally 55% | setups 25,508, target reached normally 57% | — |
| BNB | setups 5,962, target reached normally 56% | setups 25,598, target reached normally 55% | — |
| ZEC | setups 5,759, target reached normally 55% | setups 24,046, target reached normally 56% | — |
