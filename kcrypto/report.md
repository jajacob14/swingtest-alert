# Kalshi crypto 15-min model report
Trained 2026-12-06 22:50 ET

Model = Kalshi's own price + what it misses (quote changes, spread, volume, order flow, big-money flow, time left, session, market).
**Weeks** = trained on the older 70% of the last 3 weeks, tested on the newest 30%. **Months** = trained on the 3 weeks, tested on older months it never saw. Edge bets buy at the ask + fee when the model beats it by 4+ pts (≤70¢), held to settlement.
Order-flow coverage: 0% of rows · commodity whale events on file: 661347

| Market | Weeks test | Months test | Proven |
|---|---|---|---|
| DOGE | 598 windows · right 74% vs Kalshi 74% · logloss 0.5204 vs 0.5193 · edge bets 1: won 0%, ROI -100% | 4384 windows · right 76% vs Kalshi 76% · logloss 0.4876 vs 0.4874 | — |
| XRP | 598 windows · right 73% vs Kalshi 73% · logloss 0.5075 vs 0.5059 · edge bets 2: won 100%, ROI +87% | 4384 windows · right 76% vs Kalshi 76% · logloss 0.49 vs 0.4901 | — |
| ETH | 598 windows · right 76% vs Kalshi 76% · logloss 0.4896 vs 0.4867 · edge bets 3: won 67%, ROI +19% | 4384 windows · right 76% vs Kalshi 76% · logloss 0.4882 vs 0.4883 | — |
| BTC | 598 windows · right 73% vs Kalshi 74% · logloss 0.5123 vs 0.5122 | 4388 windows · right 74% vs Kalshi 74% · logloss 0.5057 vs 0.5053 | — |
| SOL | 596 windows · right 74% vs Kalshi 74% · logloss 0.5169 vs 0.5171 | 4386 windows · right 76% vs Kalshi 76% · logloss 0.494 vs 0.4939 | — |

**All weeks:** 2988 windows · right 74% vs Kalshi 74% · logloss 0.5094 vs 0.5083 · edge bets 6: won 67%, ROI +20%

**All months:** 21926 windows · right 76% vs Kalshi 76% · logloss 0.4932 vs 0.4931

| Month | Result |
|---|---|
| 2026-08 | 454 windows · right 76% vs Kalshi 77% · logloss 0.4883 vs 0.486 |
| 2026-09 | 4743 windows · right 77% vs Kalshi 77% · logloss 0.4721 vs 0.4719 |
| 2026-10 | 9530 windows · right 75% vs Kalshi 75% · logloss 0.4969 vs 0.4969 |
| 2026-11 | 7199 windows · right 75% vs Kalshi 75% · logloss 0.5027 vs 0.5028 |

Strongest signals: `dmid5` +0.035, `sgap` +0.034, `s_US` -0.030, `tleft` -0.029, `s_EU` +0.016

## Cheap-spike alerts
Contracts at 20¢ or less, 2-13 min left. Buy at the ask + fee, sell at 2x (at least +10¢) if the bid gets there before the close, otherwise hold to settlement. Alert when expected profit ≥ 3¢ per contract.

| Market | Weeks test | Months test | Proven |
|---|---|---|---|
| DOGE | setups 2,311, target reached normally 24% | setups 19,092, target reached normally 21% | — |
| XRP | setups 2,268, target reached normally 21% | setups 19,013, target reached normally 21% | — |
| ETH | setups 2,341, target reached normally 22% | setups 18,378, target reached normally 21% | — |
| BTC | setups 2,381, target reached normally 21% | setups 17,723, target reached normally 21% | — |
| SOL | setups 2,236, target reached normally 22% | setups 18,729, target reached normally 21% | — |

**All weeks:** setups 11,537, target reached normally 22%

**All months:** setups 92,935, target reached normally 21%

## Wave alerts (buy near the low, cash out before the close)
Either side at 12-60¢ with 4-13 min left. Buy at the ask + fee, sell when the bid is 12¢ higher, otherwise hold to settlement. Alert when expected profit ≥ 3¢.

| Market | Weeks test | Months test | Proven |
|---|---|---|---|
| DOGE | setups 5,929, target reached normally 56% | setups 41,569, target reached normally 56% | — |
| XRP | setups 5,812, target reached normally 56% | setups 41,882, target reached normally 55% | — |
| ETH | setups 5,755, target reached normally 55% | setups 42,394, target reached normally 55% | — |
| BTC | setups 5,854, target reached normally 56% | setups 44,697, target reached normally 56% | — |
| SOL | setups 5,881, target reached normally 56% | setups 41,864, target reached normally 56% | — |
