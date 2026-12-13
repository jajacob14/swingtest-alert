# Kalshi crypto 15-min model report
Trained 2026-12-13 09:14 ET

Model = Kalshi's own price + what it misses (quote changes, spread, volume, order flow, big-money flow, time left, session, market).
**Weeks** = trained on the older 70% of the last 3 weeks, tested on the newest 30%. **Months** = trained on the 3 weeks, tested on older months it never saw. Edge bets buy at the ask + fee when the model beats it by 4+ pts (≤70¢), held to settlement.
Order-flow coverage: 0% of rows · commodity whale events on file: 826906

| Market | Weeks test | Months test | Proven |
|---|---|---|---|
| DOGE | 598 windows · right 71% vs Kalshi 71% · logloss 0.5437 vs 0.5444 · edge bets 5: won 60%, ROI -1% | 4790 windows · right 76% vs Kalshi 76% · logloss 0.49 vs 0.4885 · edge bets 1: won 0%, ROI -100% | — |
| XRP | 597 windows · right 69% vs Kalshi 69% · logloss 0.5671 vs 0.5674 · edge bets 1: won 100%, ROI +72% | 4790 windows · right 76% vs Kalshi 76% · logloss 0.4929 vs 0.4926 · edge bets 2: won 50%, ROI +0% | — |
| ETH | 598 windows · right 74% vs Kalshi 74% · logloss 0.5186 vs 0.5194 | 4790 windows · right 76% vs Kalshi 76% · logloss 0.4919 vs 0.4917 | — |
| BTC | 597 windows · right 74% vs Kalshi 73% · logloss 0.5192 vs 0.5214 · edge bets 2: won 100%, ROI +67% | 4794 windows · right 74% vs Kalshi 74% · logloss 0.5099 vs 0.5069 · edge bets 85: won 54%, ROI -9% | — |
| SOL | 598 windows · right 71% vs Kalshi 71% · logloss 0.5525 vs 0.5508 · edge bets 1: won 0%, ROI -100% | 4792 windows · right 75% vs Kalshi 75% · logloss 0.4952 vs 0.4942 | — |

**All weeks:** 2988 windows · right 72% vs Kalshi 72% · logloss 0.5402 vs 0.5407 · edge bets 9: won 67%, ROI +13%

**All months:** 23956 windows · right 75% vs Kalshi 75% · logloss 0.4961 vs 0.4949 · edge bets 88: won 53%, ROI -10%

| Month | Result |
|---|---|
| 2026-09 | 4182 windows · right 77% vs Kalshi 77% · logloss 0.4712 vs 0.4698 · edge bets 15: won 47%, ROI -21% |
| 2026-10 | 9530 windows · right 75% vs Kalshi 75% · logloss 0.4978 vs 0.4969 · edge bets 46: won 56%, ROI -5% |
| 2026-11 | 10244 windows · right 75% vs Kalshi 75% · logloss 0.5049 vs 0.5035 · edge bets 27: won 52%, ROI -11% |

Strongest signals: `s_US` -0.030, `dmid5` +0.029, `s_ASIA` +0.028, `svz` -0.020, `tleft` -0.018

## Cheap-spike alerts
Contracts at 20¢ or less, 2-13 min left. Buy at the ask + fee, sell at 2x (at least +10¢) if the bid gets there before the close, otherwise hold to settlement. Alert when expected profit ≥ 3¢ per contract.

| Market | Weeks test | Months test | Proven |
|---|---|---|---|
| DOGE | setups 2,083, target reached normally 20% | setups 20,714, target reached normally 21% | — |
| XRP | setups 2,002, target reached normally 23% | setups 20,686, target reached normally 22% | — |
| ETH | setups 2,083, target reached normally 22% | setups 19,984, target reached normally 22% | — |
| BTC | setups 2,031, target reached normally 22% | setups 19,351, target reached normally 21% | — |
| SOL | setups 2,159, target reached normally 25% | setups 20,364, target reached normally 21% | — |

**All weeks:** setups 10,358, target reached normally 23%

**All months:** setups 101,099, target reached normally 22%

## Wave alerts (buy near the low, cash out before the close)
Either side at 12-60¢ with 4-13 min left. Buy at the ask + fee, sell when the bid is 12¢ higher, otherwise hold to settlement. Alert when expected profit ≥ 3¢.

| Market | Weeks test | Months test | Proven |
|---|---|---|---|
| DOGE | setups 6,344, target reached normally 59% | setups 45,366, target reached normally 56% | — |
| XRP | setups 6,460, target reached normally 60% | setups 45,394, target reached normally 56% | — |
| ETH | setups 6,232, target reached normally 57% | setups 46,253, target reached normally 56% | — |
| BTC | setups 6,536, target reached normally 58% | setups 48,608, target reached normally 56% | — |
| SOL | setups 6,288, target reached normally 60% | setups 45,726, target reached normally 56% | — |
