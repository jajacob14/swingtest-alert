# Kalshi crypto 15-min model report
Trained 2026-12-13 21:04 ET

Model = Kalshi's own price + what it misses (quote changes, spread, volume, order flow, big-money flow, time left, session, market).
**Weeks** = trained on the older 70% of the last 3 weeks, tested on the newest 30%. **Months** = trained on the 3 weeks, tested on older months it never saw. Edge bets buy at the ask + fee when the model beats it by 4+ pts (≤70¢), held to settlement.
Order-flow coverage: 0% of rows · commodity whale events on file: 497649

| Market | Weeks test | Months test | Proven |
|---|---|---|---|
| DOGE | 598 windows · right 72% vs Kalshi 72% · logloss 0.5368 vs 0.536 · edge bets 2: won 100%, ROI +55% | 3022 windows · right 76% vs Kalshi 76% · logloss 0.49 vs 0.4888 | — |
| XRP | 597 windows · right 70% vs Kalshi 69% · logloss 0.5558 vs 0.5565 · edge bets 1: won 100%, ROI +72% | 3023 windows · right 76% vs Kalshi 76% · logloss 0.4933 vs 0.4933 | — |
| ETH | 598 windows · right 75% vs Kalshi 75% · logloss 0.5115 vs 0.511 · edge bets 1: won 100%, ROI +96% | 3026 windows · right 75% vs Kalshi 75% · logloss 0.5 vs 0.4996 | — |
| BTC | 597 windows · right 74% vs Kalshi 73% · logloss 0.521 vs 0.522 · edge bets 1: won 100%, ROI +49% | 3026 windows · right 74% vs Kalshi 74% · logloss 0.5139 vs 0.5111 · edge bets 9: won 56%, ROI +5% | — |
| SOL | 598 windows · right 72% vs Kalshi 72% · logloss 0.5419 vs 0.5402 · edge bets 1: won 0%, ROI -100% | 3027 windows · right 75% vs Kalshi 75% · logloss 0.4974 vs 0.4972 | — |
| NEAR | 598 windows · right 73% vs Kalshi 73% · logloss 0.5239 vs 0.5236 | 3024 windows · right 75% vs Kalshi 75% · logloss 0.5008 vs 0.501 | — |
| HYPE | 598 windows · right 74% vs Kalshi 74% · logloss 0.5173 vs 0.5137 · edge bets 1: won 0%, ROI -100% | 3023 windows · right 75% vs Kalshi 75% · logloss 0.5097 vs 0.509 | — |
| BNB | 597 windows · right 75% vs Kalshi 75% · logloss 0.5084 vs 0.5052 · edge bets 7: won 29%, ROI -43% | 3021 windows · right 75% vs Kalshi 75% · logloss 0.4986 vs 0.4979 | — |
| ZEC | 598 windows · right 75% vs Kalshi 75% · logloss 0.4976 vs 0.4969 · edge bets 4: won 50%, ROI -3% | 2870 windows · right 74% vs Kalshi 74% · logloss 0.5086 vs 0.5088 | — |

**All weeks:** 5379 windows · right 73% vs Kalshi 73% · logloss 0.5239 vs 0.5229 · edge bets 18: won 50%, ROI -6%

**All months:** 27062 windows · right 75% vs Kalshi 75% · logloss 0.5014 vs 0.5007 · edge bets 9: won 56%, ROI +5%

| Month | Result |
|---|---|
| 2026-09 | 822 windows · right 76% vs Kalshi 76% · logloss 0.4801 vs 0.4813 |
| 2026-10 | 8744 windows · right 76% vs Kalshi 75% · logloss 0.4957 vs 0.4954 · edge bets 5: won 60%, ROI +10% |
| 2026-11 | 17496 windows · right 75% vs Kalshi 75% · logloss 0.5052 vs 0.5043 · edge bets 4: won 50%, ROI -2% |

Strongest signals: `tleft` -0.025, `svz` -0.024, `s_US` -0.021, `s_ASIA` +0.020, `m_NEAR` -0.014

## Cheap-spike alerts
Contracts at 20¢ or less, 2-13 min left. Buy at the ask + fee, sell at 2x (at least +10¢) if the bid gets there before the close, otherwise hold to settlement. Alert when expected profit ≥ 3¢ per contract.

| Market | Weeks test | Months test | Proven |
|---|---|---|---|
| DOGE | setups 2,099, target reached normally 21% | setups 13,271, target reached normally 22% | — |
| XRP | setups 2,041, target reached normally 22% | setups 13,201, target reached normally 22% | — |
| ETH | setups 2,125, target reached normally 22% | setups 12,480, target reached normally 24% | — |
| BTC | setups 2,016, target reached normally 22% | setups 12,310, target reached normally 22% | — |
| SOL | setups 2,156, target reached normally 23% | setups 12,845, target reached normally 22% | — |
| NEAR | setups 2,169, target reached normally 22% | setups 12,909, target reached normally 22% | — |
| HYPE | setups 2,205, target reached normally 22% | setups 12,747, target reached normally 24% | — |
| BNB | setups 2,186, target reached normally 23% | setups 12,597, target reached normally 21% | — |
| ZEC | setups 2,291, target reached normally 20% | setups 12,186, target reached normally 22% | — |

**All weeks:** setups 19,288, target reached normally 22%

**All months:** setups 114,546, target reached normally 22%

## Wave alerts (buy near the low, cash out before the close)
Either side at 12-60¢ with 4-13 min left. Buy at the ask + fee, sell when the bid is 12¢ higher, otherwise hold to settlement. Alert when expected profit ≥ 3¢.

| Market | Weeks test | Months test | Proven |
|---|---|---|---|
| DOGE | setups 6,337, target reached normally 58% | setups 28,384, target reached normally 55% | — |
| XRP | setups 6,439, target reached normally 60% | setups 28,242, target reached normally 55% | — |
| ETH | setups 6,194, target reached normally 56% | setups 29,272, target reached normally 56% | — |
| BTC | setups 6,546, target reached normally 58% | setups 30,077, target reached normally 57% | — |
| SOL | setups 6,312, target reached normally 60% | setups 28,875, target reached normally 56% | — |
| NEAR | setups 6,206, target reached normally 58% | setups 28,748, target reached normally 56% | — |
| HYPE | setups 6,229, target reached normally 56% | setups 28,625, target reached normally 56% | — |
| BNB | setups 6,090, target reached normally 57% | setups 28,586, target reached normally 55% | — |
| ZEC | setups 5,938, target reached normally 56% | setups 27,304, target reached normally 56% | — |
