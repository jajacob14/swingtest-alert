# Kalshi crypto 15-min model report
Trained 2026-12-02 19:49 ET

Model = Kalshi's own price + what it misses (quote changes, spread, volume, order flow, big-money flow, time left, session, market).
**Weeks** = trained on the older 70% of the last 3 weeks, tested on the newest 30%. **Months** = trained on the 3 weeks, tested on older months it never saw. Edge bets buy at the ask + fee when the model beats it by 4+ pts (≤70¢), held to settlement.
Order-flow coverage: 0% of rows · commodity whale events on file: 553234

| Market | Weeks test | Months test | Proven |
|---|---|---|---|
| DOGE | 597 windows · right 73% vs Kalshi 73% · logloss 0.5224 vs 0.5237 · edge bets 2: won 50%, ROI -10% | 4125 windows · right 76% vs Kalshi 76% · logloss 0.4812 vs 0.4821 · edge bets 1: won 0%, ROI -100% | — |
| XRP | 598 windows · right 72% vs Kalshi 72% · logloss 0.5271 vs 0.5257 · edge bets 3: won 33%, ROI -33% | 4124 windows · right 76% vs Kalshi 76% · logloss 0.4904 vs 0.4909 | — |
| ETH | 598 windows · right 74% vs Kalshi 74% · logloss 0.498 vs 0.4965 · edge bets 8: won 12%, ROI -75% | 4125 windows · right 76% vs Kalshi 76% · logloss 0.4867 vs 0.4864 · edge bets 1: won 100%, ROI +45% | — |
| BTC | 598 windows · right 72% vs Kalshi 72% · logloss 0.5299 vs 0.5268 · edge bets 19: won 58%, ROI +1% | 4129 windows · right 74% vs Kalshi 74% · logloss 0.506 vs 0.5059 · edge bets 5: won 20%, ROI -68% | — |
| SOL | 597 windows · right 73% vs Kalshi 73% · logloss 0.5233 vs 0.5236 · edge bets 7: won 71%, ROI +19% | 4127 windows · right 76% vs Kalshi 76% · logloss 0.4923 vs 0.4924 | — |

**All weeks:** 2988 windows · right 73% vs Kalshi 73% · logloss 0.5202 vs 0.5193 · edge bets 39: won 49%, ROI -12%

**All months:** 20630 windows · right 76% vs Kalshi 76% · logloss 0.4914 vs 0.4916 · edge bets 7: won 29%, ROI -54%

| Month | Result |
|---|---|
| 2026-08 | 1098 windows · right 77% vs Kalshi 77% · logloss 0.4731 vs 0.4729 |
| 2026-09 | 4743 windows · right 77% vs Kalshi 77% · logloss 0.4719 vs 0.4719 · edge bets 1: won 0%, ROI -100% |
| 2026-10 | 9530 windows · right 75% vs Kalshi 75% · logloss 0.4966 vs 0.4969 · edge bets 3: won 33%, ROI -46% |
| 2026-11 | 5259 windows · right 75% vs Kalshi 75% · logloss 0.504 vs 0.5044 · edge bets 3: won 33%, ROI -49% |

Strongest signals: `sgap` +0.055, `dmid5` +0.038, `s_US` -0.030, `tleft` -0.029, `kvol` -0.021

## Cheap-spike alerts
Contracts at 20¢ or less, 2-13 min left. Buy at the ask + fee, sell at 2x (at least +10¢) if the bid gets there before the close, otherwise hold to settlement. Alert when expected profit ≥ 3¢ per contract.

| Market | Weeks test | Months test | Proven |
|---|---|---|---|
| DOGE | setups 2,304, target reached normally 22% | setups 17,950, target reached normally 20% | — |
| XRP | setups 2,336, target reached normally 22% | setups 17,851, target reached normally 21% | — |
| ETH | setups 2,270, target reached normally 21% | setups 17,373, target reached normally 21% | — |
| BTC | setups 2,299, target reached normally 22% | setups 16,629, target reached normally 20% | — |
| SOL | setups 2,329, target reached normally 23% | setups 17,613, target reached normally 21% | — |

**All weeks:** setups 11,538, target reached normally 22%

**All months:** setups 87,416, target reached normally 21%

## Wave alerts (buy near the low, cash out before the close)
Either side at 12-60¢ with 4-13 min left. Buy at the ask + fee, sell when the bid is 12¢ higher, otherwise hold to settlement. Alert when expected profit ≥ 3¢.

| Market | Weeks test | Months test | Proven |
|---|---|---|---|
| DOGE | setups 6,049, target reached normally 57% | setups 39,155, target reached normally 55% | — |
| XRP | setups 5,937, target reached normally 59% | setups 39,498, target reached normally 56% | — |
| ETH | setups 5,983, target reached normally 56% | setups 39,902, target reached normally 55% | — |
| BTC | setups 6,303, target reached normally 58% | setups 42,221, target reached normally 56% | — |
| SOL | setups 5,986, target reached normally 57% | setups 39,337, target reached normally 56% | — |
