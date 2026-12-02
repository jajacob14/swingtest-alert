# Kalshi crypto 15-min model report
Trained 2026-12-01 22:57 ET

Model = Kalshi's own price + what it misses (quote changes, spread, volume, order flow, big-money flow, time left, session, market).
**Weeks** = trained on the older 70% of the last 3 weeks, tested on the newest 30%. **Months** = trained on the 3 weeks, tested on older months it never saw. Edge bets buy at the ask + fee when the model beats it by 4+ pts (≤70¢), held to settlement.
Order-flow coverage: 0% of rows · commodity whale events on file: 187272

| Market | Weeks test | Months test | Proven |
|---|---|---|---|
| DOGE | 598 windows · right 72% vs Kalshi 72% · logloss 0.522 vs 0.5221 · edge bets 49: won 51%, ROI -10% | 1893 windows · right 76% vs Kalshi 76% · logloss 0.478 vs 0.4794 · edge bets 10: won 80%, ROI +46% | — |
| XRP | 598 windows · right 72% vs Kalshi 72% · logloss 0.5254 vs 0.5237 · edge bets 32: won 50%, ROI -5% | 1894 windows · right 76% vs Kalshi 76% · logloss 0.4942 vs 0.4939 | — |
| ETH | 597 windows · right 74% vs Kalshi 74% · logloss 0.5024 vs 0.501 · edge bets 33: won 55%, ROI +6% | 1897 windows · right 76% vs Kalshi 76% · logloss 0.4946 vs 0.4937 · edge bets 1: won 100%, ROI +96% | — |
| BTC | 598 windows · right 72% vs Kalshi 72% · logloss 0.531 vs 0.528 · edge bets 79: won 48%, ROI -13% | 1897 windows · right 74% vs Kalshi 74% · logloss 0.5135 vs 0.515 · edge bets 46: won 65%, ROI +16% | — |
| SOL | 597 windows · right 73% vs Kalshi 73% · logloss 0.5294 vs 0.529 · edge bets 34: won 56%, ROI -3% | 1898 windows · right 76% vs Kalshi 76% · logloss 0.4967 vs 0.4966 · edge bets 3: won 67%, ROI +27% | — |
| NEAR | 597 windows · right 74% vs Kalshi 74% · logloss 0.5061 vs 0.5064 · edge bets 47: won 64%, ROI +16% | 1895 windows · right 75% vs Kalshi 75% · logloss 0.4992 vs 0.5006 · edge bets 9: won 78%, ROI +34% | — |
| HYPE | 598 windows · right 74% vs Kalshi 74% · logloss 0.5156 vs 0.514 · edge bets 26: won 50%, ROI -12% | 1894 windows · right 75% vs Kalshi 75% · logloss 0.5002 vs 0.5018 · edge bets 6: won 67%, ROI +21% | — |
| BNB | 598 windows · right 74% vs Kalshi 74% · logloss 0.5066 vs 0.5045 · edge bets 60: won 60%, ROI +8% | 1892 windows · right 76% vs Kalshi 76% · logloss 0.4897 vs 0.4904 · edge bets 42: won 60%, ROI +10% | — |
| ZEC | 598 windows · right 76% vs Kalshi 76% · logloss 0.4861 vs 0.4842 · edge bets 23: won 65%, ROI +12% | 1741 windows · right 75% vs Kalshi 75% · logloss 0.5026 vs 0.5036 | — |

**All weeks:** 5379 windows · right 74% vs Kalshi 74% · logloss 0.5139 vs 0.5126 · edge bets 383: won 55%, ROI -1%

**All months:** 16901 windows · right 76% vs Kalshi 75% · logloss 0.4965 vs 0.4972 · edge bets 117: won 66%, ROI +19%

| Month | Result |
|---|---|
| 2026-09 | 822 windows · right 76% vs Kalshi 76% · logloss 0.4794 vs 0.4813 · edge bets 5: won 40%, ROI -19% |
| 2026-10 | 8744 windows · right 76% vs Kalshi 75% · logloss 0.4947 vs 0.4954 · edge bets 51: won 69%, ROI +24% |
| 2026-11 | 7335 windows · right 75% vs Kalshi 75% · logloss 0.5006 vs 0.5012 · edge bets 61: won 66%, ROI +18% |

Strongest signals: `sgap` +0.065, `tleft` -0.041, `s_US` -0.037, `dmid5` +0.032, `m_ZEC` -0.027

## Cheap-spike alerts
Contracts at 20¢ or less, 2-13 min left. Buy at the ask + fee, sell at 2x (at least +10¢) if the bid gets there before the close, otherwise hold to settlement. Alert when expected profit ≥ 3¢ per contract.

| Market | Weeks test | Months test | Proven |
|---|---|---|---|
| DOGE | setups 2,281, target reached normally 22% | setups 8,518, target reached normally 21% | — |
| XRP | setups 2,421, target reached normally 23% | setups 8,370, target reached normally 22% | — |
| ETH | setups 2,255, target reached normally 21% | setups 7,885, target reached normally 23% | — |
| BTC | setups 2,289, target reached normally 22% | setups 7,647, target reached normally 21% | — |
| SOL | setups 2,370, target reached normally 23% | setups 8,139, target reached normally 22% | — |
| NEAR | setups 2,444, target reached normally 25% | setups 8,130, target reached normally 22% | — |
| HYPE | setups 2,274, target reached normally 20% | setups 8,104, target reached normally 23% | — |
| BNB | setups 2,347, target reached normally 21% | setups 7,883, target reached normally 21% | — |
| ZEC | setups 2,438, target reached normally 21% | setups 7,592, target reached normally 21% | — |

**All weeks:** setups 21,119, target reached normally 22%

**All months:** setups 72,268, target reached normally 22%

## Wave alerts (buy near the low, cash out before the close)
Either side at 12-60¢ with 4-13 min left. Buy at the ask + fee, sell when the bid is 12¢ higher, otherwise hold to settlement. Alert when expected profit ≥ 3¢.

| Market | Weeks test | Months test | Proven |
|---|---|---|---|
| DOGE | setups 6,101, target reached normally 58% | setups 17,716, target reached normally 55% | — |
| XRP | setups 5,872, target reached normally 58% | setups 17,812, target reached normally 55% | — |
| ETH | setups 6,045, target reached normally 56% | setups 18,423, target reached normally 56% | — |
| BTC | setups 6,321, target reached normally 58% | setups 19,016, target reached normally 56% | — |
| SOL | setups 5,987, target reached normally 57% | setups 17,996, target reached normally 56% | — |
| NEAR | setups 5,851, target reached normally 59% | setups 17,964, target reached normally 56% | — |
| HYPE | setups 5,991, target reached normally 57% | setups 17,887, target reached normally 56% | — |
| BNB | setups 6,036, target reached normally 58% | setups 17,904, target reached normally 55% | — |
| ZEC | setups 5,780, target reached normally 56% | setups 16,337, target reached normally 56% | — |
