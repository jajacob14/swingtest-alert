# Kalshi crypto 15-min model report
Trained 2026-12-11 11:10 ET

Model = Kalshi's own price + what it misses (quote changes, spread, volume, order flow, big-money flow, time left, session, market).
**Weeks** = trained on the older 70% of the last 3 weeks, tested on the newest 30%. **Months** = trained on the 3 weeks, tested on older months it never saw. Edge bets buy at the ask + fee when the model beats it by 4+ pts (≤70¢), held to settlement.
Order-flow coverage: 0% of rows · commodity whale events on file: 436062

| Market | Weeks test | Months test | Proven |
|---|---|---|---|
| DOGE | 597 windows · right 72% vs Kalshi 72% · logloss 0.5357 vs 0.5358 · edge bets 1: won 100%, ROI +41% | 2790 windows · right 76% vs Kalshi 76% · logloss 0.4917 vs 0.4911 | — |
| XRP | 598 windows · right 68% vs Kalshi 68% · logloss 0.5701 vs 0.5692 · edge bets 1: won 100%, ROI +72% | 2791 windows · right 76% vs Kalshi 76% · logloss 0.4961 vs 0.4964 | — |
| ETH | 598 windows · right 74% vs Kalshi 74% · logloss 0.5191 vs 0.5184 | 2794 windows · right 75% vs Kalshi 75% · logloss 0.4997 vs 0.4998 | — |
| BTC | 598 windows · right 72% vs Kalshi 72% · logloss 0.536 vs 0.5354 · edge bets 1: won 100%, ROI +117% | 2794 windows · right 74% vs Kalshi 74% · logloss 0.5118 vs 0.5117 | — |
| SOL | 597 windows · right 71% vs Kalshi 71% · logloss 0.558 vs 0.557 · edge bets 1: won 0%, ROI -100% | 2795 windows · right 75% vs Kalshi 75% · logloss 0.499 vs 0.4991 | — |
| NEAR | 598 windows · right 74% vs Kalshi 75% · logloss 0.4974 vs 0.4986 | 2792 windows · right 75% vs Kalshi 75% · logloss 0.4999 vs 0.5008 | — |
| HYPE | 598 windows · right 74% vs Kalshi 74% · logloss 0.515 vs 0.5132 · edge bets 1: won 0%, ROI -100% | 2791 windows · right 75% vs Kalshi 75% · logloss 0.5099 vs 0.5098 | — |
| BNB | 598 windows · right 74% vs Kalshi 74% · logloss 0.5175 vs 0.5161 · edge bets 2: won 0%, ROI -100% | 2789 windows · right 75% vs Kalshi 75% · logloss 0.5005 vs 0.5005 | — |
| ZEC | 597 windows · right 74% vs Kalshi 74% · logloss 0.5163 vs 0.5158 · edge bets 2: won 0%, ROI -100% | 2638 windows · right 75% vs Kalshi 75% · logloss 0.5102 vs 0.5104 | — |

**All weeks:** 5379 windows · right 73% vs Kalshi 73% · logloss 0.5295 vs 0.5289 · edge bets 9: won 33%, ROI -38%

**All months:** 24974 windows · right 75% vs Kalshi 75% · logloss 0.5021 vs 0.5022

| Month | Result |
|---|---|
| 2026-09 | 822 windows · right 76% vs Kalshi 76% · logloss 0.4805 vs 0.4813 |
| 2026-10 | 8744 windows · right 76% vs Kalshi 75% · logloss 0.4953 vs 0.4954 |
| 2026-11 | 15408 windows · right 75% vs Kalshi 75% · logloss 0.5071 vs 0.5071 |

Strongest signals: `tleft` -0.033, `s_US` -0.024, `sgap` +0.018, `m_NEAR` -0.016, `dmid5` +0.016

## Cheap-spike alerts
Contracts at 20¢ or less, 2-13 min left. Buy at the ask + fee, sell at 2x (at least +10¢) if the bid gets there before the close, otherwise hold to settlement. Alert when expected profit ≥ 3¢ per contract.

| Market | Weeks test | Months test | Proven |
|---|---|---|---|
| DOGE | setups 2,172, target reached normally 21% | setups 12,326, target reached normally 22% | — |
| XRP | setups 2,069, target reached normally 24% | setups 12,182, target reached normally 22% | — |
| ETH | setups 2,118, target reached normally 23% | setups 11,533, target reached normally 24% | — |
| BTC | setups 2,089, target reached normally 24% | setups 11,393, target reached normally 22% | — |
| SOL | setups 2,147, target reached normally 24% | setups 11,902, target reached normally 22% | — |
| NEAR | setups 2,319, target reached normally 22% | setups 11,957, target reached normally 22% | — |
| HYPE | setups 2,195, target reached normally 20% | setups 11,843, target reached normally 24% | — |
| BNB | setups 2,230, target reached normally 24% | setups 11,616, target reached normally 22% | — |
| ZEC | setups 2,322, target reached normally 20% | setups 11,281, target reached normally 22% | — |

**All weeks:** setups 19,661, target reached normally 22%

**All months:** setups 106,033, target reached normally 22%

## Wave alerts (buy near the low, cash out before the close)
Either side at 12-60¢ with 4-13 min left. Buy at the ask + fee, sell when the bid is 12¢ higher, otherwise hold to settlement. Alert when expected profit ≥ 3¢.

| Market | Weeks test | Months test | Proven |
|---|---|---|---|
| DOGE | setups 6,234, target reached normally 58% | setups 26,114, target reached normally 55% | — |
| XRP | setups 6,291, target reached normally 60% | setups 26,076, target reached normally 55% | — |
| ETH | setups 6,047, target reached normally 57% | setups 26,931, target reached normally 56% | — |
| BTC | setups 6,294, target reached normally 57% | setups 27,696, target reached normally 57% | — |
| SOL | setups 6,147, target reached normally 58% | setups 26,582, target reached normally 56% | — |
| NEAR | setups 6,040, target reached normally 57% | setups 26,430, target reached normally 56% | — |
| HYPE | setups 6,107, target reached normally 55% | setups 26,300, target reached normally 56% | — |
| BNB | setups 5,969, target reached normally 57% | setups 26,408, target reached normally 55% | — |
| ZEC | setups 5,773, target reached normally 56% | setups 25,000, target reached normally 57% | — |
