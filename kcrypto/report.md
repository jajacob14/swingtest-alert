# Kalshi crypto 15-min model report
Trained 2026-12-09 02:49 ET

Model = Kalshi's own price + what it misses (quote changes, spread, volume, order flow, big-money flow, time left, session, market).
**Weeks** = trained on the older 70% of the last 3 weeks, tested on the newest 30%. **Months** = trained on the 3 weeks, tested on older months it never saw. Edge bets buy at the ask + fee when the model beats it by 4+ pts (≤70¢), held to settlement.
Order-flow coverage: 0% of rows · commodity whale events on file: 719083

| Market | Weeks test | Months test | Proven |
|---|---|---|---|
| DOGE | 598 windows · right 73% vs Kalshi 73% · logloss 0.5269 vs 0.5262 · edge bets 7: won 43%, ROI -24% | 4522 windows · right 76% vs Kalshi 76% · logloss 0.4894 vs 0.4876 · edge bets 9: won 44%, ROI -26% | — |
| XRP | 598 windows · right 71% vs Kalshi 71% · logloss 0.5371 vs 0.537 · edge bets 2: won 100%, ROI +80% | 4523 windows · right 76% vs Kalshi 76% · logloss 0.4915 vs 0.4909 | — |
| ETH | 597 windows · right 75% vs Kalshi 75% · logloss 0.5001 vs 0.4971 · edge bets 15: won 40%, ROI -28% | 4522 windows · right 76% vs Kalshi 76% · logloss 0.489 vs 0.4887 · edge bets 1: won 100%, ROI +113% | — |
| BTC | 597 windows · right 73% vs Kalshi 73% · logloss 0.5127 vs 0.5141 · edge bets 2: won 100%, ROI +102% | 4527 windows · right 74% vs Kalshi 75% · logloss 0.5063 vs 0.5045 | — |
| SOL | 598 windows · right 73% vs Kalshi 73% · logloss 0.5213 vs 0.521 · edge bets 2: won 0%, ROI -100% | 4525 windows · right 76% vs Kalshi 76% · logloss 0.4943 vs 0.4934 | — |

**All weeks:** 2988 windows · right 73% vs Kalshi 73% · logloss 0.5196 vs 0.5191 · edge bets 28: won 46%, ROI -16%

**All months:** 22619 windows · right 76% vs Kalshi 76% · logloss 0.4942 vs 0.4931 · edge bets 10: won 50%, ROI -15%

| Month | Result |
|---|---|
| 2026-08 | 107 windows · right 78% vs Kalshi 79% · logloss 0.4693 vs 0.4657 |
| 2026-09 | 4743 windows · right 77% vs Kalshi 77% · logloss 0.4732 vs 0.4719 |
| 2026-10 | 9530 windows · right 75% vs Kalshi 75% · logloss 0.4976 vs 0.4969 · edge bets 8: won 50%, ROI -14% |
| 2026-11 | 8239 windows · right 75% vs Kalshi 75% · logloss 0.503 vs 0.5017 · edge bets 2: won 50%, ROI -19% |

Strongest signals: `dmid5` +0.037, `s_US` -0.030, `s_ASIA` +0.028, `tleft` -0.027, `sgap` +0.023

## Cheap-spike alerts
Contracts at 20¢ or less, 2-13 min left. Buy at the ask + fee, sell at 2x (at least +10¢) if the bid gets there before the close, otherwise hold to settlement. Alert when expected profit ≥ 3¢ per contract.

| Market | Weeks test | Months test | Proven |
|---|---|---|---|
| DOGE | setups 2,280, target reached normally 22% | setups 19,682, target reached normally 21% | — |
| XRP | setups 2,187, target reached normally 22% | setups 19,591, target reached normally 21% | — |
| ETH | setups 2,208, target reached normally 21% | setups 18,940, target reached normally 22% | — |
| BTC | setups 2,210, target reached normally 20% | setups 18,282, target reached normally 20% | — |
| SOL | setups 2,231, target reached normally 22% | setups 19,303, target reached normally 22% | — |

**All weeks:** setups 11,116, target reached normally 21%

**All months:** setups 95,798, target reached normally 21%

## Wave alerts (buy near the low, cash out before the close)
Either side at 12-60¢ with 4-13 min left. Buy at the ask + fee, sell when the bid is 12¢ higher, otherwise hold to settlement. Alert when expected profit ≥ 3¢.

| Market | Weeks test | Months test | Proven |
|---|---|---|---|
| DOGE | setups 6,003, target reached normally 58% | setups 42,766, target reached normally 56% | — |
| XRP | setups 5,935, target reached normally 58% | setups 43,062, target reached normally 55% | — |
| ETH | setups 5,952, target reached normally 56% | setups 43,569, target reached normally 55% | — |
| BTC | setups 6,078, target reached normally 56% | setups 45,973, target reached normally 56% | — |
| SOL | setups 5,947, target reached normally 56% | setups 43,171, target reached normally 56% | — |
