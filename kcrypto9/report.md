# Kalshi crypto 15-min model report
Trained 2026-12-02 07:36 ET

Model = Kalshi's own price + what it misses (quote changes, spread, volume, order flow, big-money flow, time left, session, market).
**Weeks** = trained on the older 70% of the last 3 weeks, tested on the newest 30%. **Months** = trained on the 3 weeks, tested on older months it never saw. Edge bets buy at the ask + fee when the model beats it by 4+ pts (≤70¢), held to settlement.
Order-flow coverage: 0% of rows · commodity whale events on file: 194839

| Market | Weeks test | Months test | Proven |
|---|---|---|---|
| DOGE | 598 windows · right 73% vs Kalshi 73% · logloss 0.5216 vs 0.521 · edge bets 46: won 50%, ROI -12% | 1928 windows · right 76% vs Kalshi 77% · logloss 0.4779 vs 0.479 · edge bets 9: won 89%, ROI +65% | — |
| XRP | 598 windows · right 72% vs Kalshi 72% · logloss 0.527 vs 0.5258 · edge bets 32: won 44%, ROI -18% | 1929 windows · right 76% vs Kalshi 76% · logloss 0.4942 vs 0.4938 · edge bets 1: won 100%, ROI +117% | — |
| ETH | 597 windows · right 74% vs Kalshi 75% · logloss 0.4968 vs 0.4958 · edge bets 37: won 51%, ROI -2% | 1932 windows · right 76% vs Kalshi 76% · logloss 0.4959 vs 0.4948 · edge bets 3: won 67%, ROI +17% | — |
| BTC | 598 windows · right 72% vs Kalshi 73% · logloss 0.5282 vs 0.525 · edge bets 71: won 51%, ROI -7% | 1932 windows · right 74% vs Kalshi 74% · logloss 0.515 vs 0.5162 · edge bets 36: won 61%, ROI +7% | — |
| SOL | 597 windows · right 74% vs Kalshi 74% · logloss 0.5225 vs 0.5223 · edge bets 30: won 63%, ROI +10% | 1933 windows · right 76% vs Kalshi 76% · logloss 0.4967 vs 0.4966 · edge bets 3: won 67%, ROI +27% | — |
| NEAR | 598 windows · right 74% vs Kalshi 74% · logloss 0.5004 vs 0.5007 · edge bets 45: won 58%, ROI +4% | 1930 windows · right 75% vs Kalshi 75% · logloss 0.4991 vs 0.5005 · edge bets 10: won 80%, ROI +39% | — |
| HYPE | 598 windows · right 74% vs Kalshi 74% · logloss 0.5236 vs 0.5237 · edge bets 32: won 47%, ROI -18% | 1929 windows · right 75% vs Kalshi 75% · logloss 0.5036 vs 0.5051 · edge bets 3: won 100%, ROI +80% | — |
| BNB | 598 windows · right 75% vs Kalshi 75% · logloss 0.5014 vs 0.4985 · edge bets 53: won 55%, ROI +1% | 1927 windows · right 76% vs Kalshi 76% · logloss 0.4917 vs 0.4925 · edge bets 30: won 63%, ROI +21% | — |
| ZEC | 597 windows · right 76% vs Kalshi 76% · logloss 0.4851 vs 0.4834 · edge bets 22: won 68%, ROI +17% | 1776 windows · right 75% vs Kalshi 75% · logloss 0.5028 vs 0.5036 · edge bets 1: won 0%, ROI -100% | — |

**All weeks:** 5379 windows · right 74% vs Kalshi 74% · logloss 0.5119 vs 0.5108 · edge bets 368: won 53%, ROI -4%

**All months:** 17216 windows · right 75% vs Kalshi 75% · logloss 0.4975 vs 0.498 · edge bets 96: won 68%, ROI +23%

| Month | Result |
|---|---|
| 2026-09 | 822 windows · right 76% vs Kalshi 76% · logloss 0.4791 vs 0.4813 · edge bets 5: won 60%, ROI +23% |
| 2026-10 | 8744 windows · right 76% vs Kalshi 75% · logloss 0.4947 vs 0.4954 · edge bets 42: won 67%, ROI +20% |
| 2026-11 | 7650 windows · right 75% vs Kalshi 75% · logloss 0.5026 vs 0.5029 · edge bets 49: won 69%, ROI +26% |

Strongest signals: `sgap` +0.067, `tleft` -0.041, `s_US` -0.039, `dmid5` +0.032, `s_ASIA` +0.028

## Cheap-spike alerts
Contracts at 20¢ or less, 2-13 min left. Buy at the ask + fee, sell at 2x (at least +10¢) if the bid gets there before the close, otherwise hold to settlement. Alert when expected profit ≥ 3¢ per contract.

| Market | Weeks test | Months test | Proven |
|---|---|---|---|
| DOGE | setups 2,288, target reached normally 22% | setups 8,682, target reached normally 21% | — |
| XRP | setups 2,393, target reached normally 23% | setups 8,514, target reached normally 22% | — |
| ETH | setups 2,265, target reached normally 21% | setups 8,044, target reached normally 23% | — |
| BTC | setups 2,310, target reached normally 22% | setups 7,792, target reached normally 22% | — |
| SOL | setups 2,370, target reached normally 23% | setups 8,286, target reached normally 22% | — |
| NEAR | setups 2,469, target reached normally 24% | setups 8,275, target reached normally 22% | — |
| HYPE | setups 2,250, target reached normally 21% | setups 8,248, target reached normally 23% | — |
| BNB | setups 2,373, target reached normally 20% | setups 8,022, target reached normally 21% | — |
| ZEC | setups 2,461, target reached normally 21% | setups 7,719, target reached normally 21% | — |

**All weeks:** setups 21,179, target reached normally 22%

**All months:** setups 73,582, target reached normally 22%

## Wave alerts (buy near the low, cash out before the close)
Either side at 12-60¢ with 4-13 min left. Buy at the ask + fee, sell when the bid is 12¢ higher, otherwise hold to settlement. Alert when expected profit ≥ 3¢.

| Market | Weeks test | Months test | Proven |
|---|---|---|---|
| DOGE | setups 6,066, target reached normally 57% | setups 18,023, target reached normally 55% | — |
| XRP | setups 5,890, target reached normally 59% | setups 18,131, target reached normally 55% | — |
| ETH | setups 6,010, target reached normally 56% | setups 18,743, target reached normally 56% | — |
| BTC | setups 6,296, target reached normally 58% | setups 19,353, target reached normally 56% | — |
| SOL | setups 5,956, target reached normally 56% | setups 18,321, target reached normally 56% | — |
| NEAR | setups 5,842, target reached normally 58% | setups 18,277, target reached normally 56% | — |
| HYPE | setups 6,028, target reached normally 57% | setups 18,199, target reached normally 56% | — |
| BNB | setups 6,015, target reached normally 57% | setups 18,219, target reached normally 55% | — |
| ZEC | setups 5,745, target reached normally 56% | setups 16,688, target reached normally 56% | — |
