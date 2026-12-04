# Kalshi crypto 15-min model report
Trained 2026-12-03 23:21 ET

Model = Kalshi's own price + what it misses (quote changes, spread, volume, order flow, big-money flow, time left, session, market).
**Weeks** = trained on the older 70% of the last 3 weeks, tested on the newest 30%. **Months** = trained on the 3 weeks, tested on older months it never saw. Edge bets buy at the ask + fee when the model beats it by 4+ pts (≤70¢), held to settlement.
Order-flow coverage: 0% of rows · commodity whale events on file: 235201

| Market | Weeks test | Months test | Proven |
|---|---|---|---|
| DOGE | 597 windows · right 72% vs Kalshi 72% · logloss 0.5381 vs 0.5369 · edge bets 20: won 60%, ROI +6% | 2079 windows · right 76% vs Kalshi 76% · logloss 0.4811 vs 0.4819 · edge bets 2: won 100%, ROI +82% | — |
| XRP | 598 windows · right 72% vs Kalshi 72% · logloss 0.5187 vs 0.5163 · edge bets 18: won 56%, ROI +2% | 2080 windows · right 76% vs Kalshi 76% · logloss 0.4937 vs 0.4936 | — |
| ETH | 597 windows · right 75% vs Kalshi 75% · logloss 0.4965 vs 0.496 · edge bets 26: won 42%, ROI -21% | 2083 windows · right 76% vs Kalshi 76% · logloss 0.4972 vs 0.4958 | — |
| BTC | 598 windows · right 72% vs Kalshi 72% · logloss 0.5223 vs 0.5216 · edge bets 44: won 61%, ROI +10% | 2083 windows · right 74% vs Kalshi 74% · logloss 0.5127 vs 0.5134 · edge bets 13: won 69%, ROI +12% | — |
| SOL | 597 windows · right 74% vs Kalshi 74% · logloss 0.5113 vs 0.5117 · edge bets 13: won 77%, ROI +33% | 2084 windows · right 76% vs Kalshi 76% · logloss 0.4933 vs 0.4934 | — |
| NEAR | 598 windows · right 74% vs Kalshi 75% · logloss 0.5038 vs 0.5044 · edge bets 19: won 63%, ROI +11% | 2081 windows · right 75% vs Kalshi 75% · logloss 0.5008 vs 0.5019 | — |
| HYPE | 598 windows · right 74% vs Kalshi 74% · logloss 0.5217 vs 0.5216 · edge bets 17: won 35%, ROI -36% | 2080 windows · right 75% vs Kalshi 75% · logloss 0.5035 vs 0.5047 | — |
| BNB | 598 windows · right 75% vs Kalshi 75% · logloss 0.4947 vs 0.4922 · edge bets 28: won 54%, ROI +0% | 2078 windows · right 76% vs Kalshi 75% · logloss 0.4933 vs 0.4945 · edge bets 8: won 62%, ROI +23% | — |
| ZEC | 598 windows · right 76% vs Kalshi 76% · logloss 0.492 vs 0.49 · edge bets 11: won 55%, ROI -12% | 1927 windows · right 75% vs Kalshi 75% · logloss 0.5066 vs 0.5063 | — |

**All weeks:** 5379 windows · right 74% vs Kalshi 74% · logloss 0.5111 vs 0.5101 · edge bets 196: won 56%, ROI +0%

**All months:** 18575 windows · right 75% vs Kalshi 75% · logloss 0.498 vs 0.4984 · edge bets 23: won 70%, ROI +22%

| Month | Result |
|---|---|
| 2026-09 | 822 windows · right 76% vs Kalshi 76% · logloss 0.4791 vs 0.4813 |
| 2026-10 | 8744 windows · right 76% vs Kalshi 75% · logloss 0.495 vs 0.4954 · edge bets 12: won 67%, ROI +14% |
| 2026-11 | 9009 windows · right 75% vs Kalshi 75% · logloss 0.5027 vs 0.5028 · edge bets 11: won 73%, ROI +30% |

Strongest signals: `sgap` +0.059, `tleft` -0.045, `kvol` -0.028, `s_US` -0.027, `vcum` -0.026

## Cheap-spike alerts
Contracts at 20¢ or less, 2-13 min left. Buy at the ask + fee, sell at 2x (at least +10¢) if the bid gets there before the close, otherwise hold to settlement. Alert when expected profit ≥ 3¢ per contract.

| Market | Weeks test | Months test | Proven |
|---|---|---|---|
| DOGE | setups 2,289, target reached normally 24% | setups 9,320, target reached normally 22% | — |
| XRP | setups 2,337, target reached normally 22% | setups 9,181, target reached normally 22% | — |
| ETH | setups 2,268, target reached normally 22% | setups 8,599, target reached normally 23% | — |
| BTC | setups 2,310, target reached normally 22% | setups 8,429, target reached normally 22% | — |
| SOL | setups 2,303, target reached normally 22% | setups 8,944, target reached normally 22% | — |
| NEAR | setups 2,387, target reached normally 24% | setups 8,827, target reached normally 22% | — |
| HYPE | setups 2,256, target reached normally 20% | setups 8,883, target reached normally 24% | — |
| BNB | setups 2,388, target reached normally 22% | setups 8,629, target reached normally 21% | — |
| ZEC | setups 2,447, target reached normally 22% | setups 8,350, target reached normally 22% | — |

**All weeks:** setups 20,985, target reached normally 22%

**All months:** setups 79,162, target reached normally 22%

## Wave alerts (buy near the low, cash out before the close)
Either side at 12-60¢ with 4-13 min left. Buy at the ask + fee, sell when the bid is 12¢ higher, otherwise hold to settlement. Alert when expected profit ≥ 3¢.

| Market | Weeks test | Months test | Proven |
|---|---|---|---|
| DOGE | setups 6,007, target reached normally 57% | setups 19,444, target reached normally 55% | — |
| XRP | setups 5,899, target reached normally 58% | setups 19,551, target reached normally 55% | — |
| ETH | setups 5,962, target reached normally 56% | setups 20,211, target reached normally 56% | — |
| BTC | setups 6,247, target reached normally 58% | setups 20,820, target reached normally 56% | — |
| SOL | setups 5,913, target reached normally 56% | setups 19,765, target reached normally 56% | — |
| NEAR | setups 5,834, target reached normally 59% | setups 19,825, target reached normally 56% | — |
| HYPE | setups 5,968, target reached normally 57% | setups 19,601, target reached normally 56% | — |
| BNB | setups 5,899, target reached normally 57% | setups 19,659, target reached normally 55% | — |
| ZEC | setups 5,746, target reached normally 56% | setups 18,106, target reached normally 56% | — |
