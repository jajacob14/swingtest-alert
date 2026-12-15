# Kalshi crypto 15-min model report
Trained 2026-12-15 02:22 ET

Model = Kalshi's own price + what it misses (quote changes, spread, volume, order flow, big-money flow, time left, session, market).
**Weeks** = trained on the older 70% of the last 3 weeks, tested on the newest 30%. **Months** = trained on the 3 weeks, tested on older months it never saw. Edge bets buy at the ask + fee when the model beats it by 4+ pts (≤70¢), held to settlement.
Order-flow coverage: 0% of rows · commodity whale events on file: 868960

| Market | Weeks test | Months test | Proven |
|---|---|---|---|
| DOGE | 597 windows · right 72% vs Kalshi 72% · logloss 0.538 vs 0.5373 · edge bets 13: won 69%, ROI +13% | 4900 windows · right 76% vs Kalshi 76% · logloss 0.49 vs 0.4883 · edge bets 1: won 0%, ROI -100% | — |
| XRP | 598 windows · right 72% vs Kalshi 71% · logloss 0.5318 vs 0.5324 · edge bets 12: won 42%, ROI -23% | 4900 windows · right 76% vs Kalshi 76% · logloss 0.4934 vs 0.493 · edge bets 3: won 33%, ROI -34% | — |
| ETH | 598 windows · right 75% vs Kalshi 75% · logloss 0.5098 vs 0.5106 · edge bets 34: won 62%, ROI +18% | 4900 windows · right 76% vs Kalshi 76% · logloss 0.4913 vs 0.4909 · edge bets 2: won 0%, ROI -100% | — |
| BTC | 598 windows · right 75% vs Kalshi 75% · logloss 0.507 vs 0.5072 · edge bets 13: won 92%, ROI +45% | 4904 windows · right 74% vs Kalshi 74% · logloss 0.5098 vs 0.5068 · edge bets 17: won 35%, ROI -37% | — |
| SOL | 597 windows · right 72% vs Kalshi 72% · logloss 0.5438 vs 0.5409 · edge bets 3: won 67%, ROI +12% | 4902 windows · right 75% vs Kalshi 76% · logloss 0.4954 vs 0.4943 | — |

**All weeks:** 2988 windows · right 73% vs Kalshi 73% · logloss 0.5261 vs 0.5257 · edge bets 75: won 65%, ROI +16%

**All months:** 24506 windows · right 75% vs Kalshi 76% · logloss 0.4961 vs 0.4947 · edge bets 23: won 30%, ROI -45%

| Month | Result |
|---|---|
| 2026-09 | 3907 windows · right 77% vs Kalshi 77% · logloss 0.4685 vs 0.4669 · edge bets 3: won 0%, ROI -100% |
| 2026-10 | 9530 windows · right 75% vs Kalshi 75% · logloss 0.4978 vs 0.4969 · edge bets 10: won 10%, ROI -82% |
| 2026-11 | 11069 windows · right 75% vs Kalshi 75% · logloss 0.5045 vs 0.5029 · edge bets 10: won 60%, ROI +7% |

Strongest signals: `s_ASIA` +0.029, `s_US` -0.027, `svz` -0.022, `dmid5` +0.019, `ext` +0.019

## Cheap-spike alerts
Contracts at 20¢ or less, 2-13 min left. Buy at the ask + fee, sell at 2x (at least +10¢) if the bid gets there before the close, otherwise hold to settlement. Alert when expected profit ≥ 3¢ per contract.

| Market | Weeks test | Months test | Proven |
|---|---|---|---|
| DOGE | setups 2,120, target reached normally 24% | setups 21,182, target reached normally 21% | — |
| XRP | setups 2,149, target reached normally 23% | setups 21,154, target reached normally 22% | — |
| ETH | setups 2,200, target reached normally 23% | setups 20,446, target reached normally 22% | — |
| BTC | setups 2,114, target reached normally 22% | setups 19,753, target reached normally 21% | — |
| SOL | setups 2,213, target reached normally 25% | setups 20,797, target reached normally 22% | — |

**All weeks:** setups 10,796, target reached normally 23%

**All months:** setups 103,332, target reached normally 22%

## Wave alerts (buy near the low, cash out before the close)
Either side at 12-60¢ with 4-13 min left. Buy at the ask + fee, sell when the bid is 12¢ higher, otherwise hold to settlement. Alert when expected profit ≥ 3¢.

| Market | Weeks test | Months test | Proven |
|---|---|---|---|
| DOGE | setups 6,303, target reached normally 58% | setups 46,436, target reached normally 56% | — |
| XRP | setups 6,377, target reached normally 59% | setups 46,410, target reached normally 56% | — |
| ETH | setups 6,005, target reached normally 56% | setups 47,291, target reached normally 56% | — |
| BTC | setups 6,379, target reached normally 56% | setups 49,632, target reached normally 56% | — |
| SOL | setups 6,251, target reached normally 59% | setups 46,810, target reached normally 56% | — |
