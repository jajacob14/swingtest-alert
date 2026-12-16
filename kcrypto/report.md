# Kalshi crypto 15-min model report
Trained 2026-12-16 01:05 ET

Model = Kalshi's own price + what it misses (quote changes, spread, volume, order flow, big-money flow, time left, session, market).
**Weeks** = trained on the older 70% of the last 3 weeks, tested on the newest 30%. **Months** = trained on the 3 weeks, tested on older months it never saw. Edge bets buy at the ask + fee when the model beats it by 4+ pts (≤70¢), held to settlement.
Order-flow coverage: 0% of rows · commodity whale events on file: 892419

| Market | Weeks test | Months test | Proven |
|---|---|---|---|
| DOGE | 598 windows · right 73% vs Kalshi 73% · logloss 0.5399 vs 0.539 · edge bets 17: won 71%, ROI +15% | 4960 windows · right 76% vs Kalshi 76% · logloss 0.4936 vs 0.4918 · edge bets 1: won 0%, ROI -100% | — |
| XRP | 597 windows · right 72% vs Kalshi 72% · logloss 0.5229 vs 0.5217 · edge bets 14: won 57%, ROI -4% | 4961 windows · right 76% vs Kalshi 76% · logloss 0.4959 vs 0.4957 | — |
| ETH | 597 windows · right 77% vs Kalshi 77% · logloss 0.4857 vs 0.487 · edge bets 18: won 61%, ROI +9% | 4960 windows · right 76% vs Kalshi 76% · logloss 0.4936 vs 0.4932 · edge bets 1: won 0%, ROI -100% | — |
| BTC | 598 windows · right 77% vs Kalshi 76% · logloss 0.4886 vs 0.4876 · edge bets 36: won 69%, ROI +12% | 4965 windows · right 74% vs Kalshi 74% · logloss 0.5105 vs 0.5078 · edge bets 23: won 48%, ROI -17% | — |
| SOL | 598 windows · right 73% vs Kalshi 73% · logloss 0.5385 vs 0.534 · edge bets 17: won 47%, ROI -25% | 4963 windows · right 75% vs Kalshi 76% · logloss 0.4955 vs 0.4943 | — |

**All weeks:** 2988 windows · right 74% vs Kalshi 74% · logloss 0.5151 vs 0.5139 · edge bets 102: won 63%, ROI +4%

**All months:** 24809 windows · right 75% vs Kalshi 75% · logloss 0.4979 vs 0.4966 · edge bets 25: won 44%, ROI -24%

| Month | Result |
|---|---|
| 2026-09 | 3755 windows · right 77% vs Kalshi 78% · logloss 0.4673 vs 0.4661 |
| 2026-10 | 9530 windows · right 75% vs Kalshi 75% · logloss 0.4978 vs 0.4969 · edge bets 12: won 42%, ROI -26% |
| 2026-11 | 11524 windows · right 75% vs Kalshi 75% · logloss 0.5082 vs 0.5066 · edge bets 13: won 46%, ROI -21% |

Strongest signals: `s_US` -0.027, `s_ASIA` +0.026, `svz` -0.022, `ext` +0.021, `dmid5` +0.016

## Cheap-spike alerts
Contracts at 20¢ or less, 2-13 min left. Buy at the ask + fee, sell at 2x (at least +10¢) if the bid gets there before the close, otherwise hold to settlement. Alert when expected profit ≥ 3¢ per contract.

| Market | Weeks test | Months test | Proven |
|---|---|---|---|
| DOGE | setups 2,205, target reached normally 25% | setups 21,369, target reached normally 21% | — |
| XRP | setups 2,215, target reached normally 24% | setups 21,395, target reached normally 22% | — |
| ETH | setups 2,265, target reached normally 21% | setups 20,697, target reached normally 22% | — |
| BTC | setups 2,196, target reached normally 22% | setups 19,996, target reached normally 21% | — |
| SOL | setups 2,251, target reached normally 25% | setups 21,009, target reached normally 22% | — |

**All weeks:** setups 11,132, target reached normally 24%

**All months:** setups 104,466, target reached normally 22%

## Wave alerts (buy near the low, cash out before the close)
Either side at 12-60¢ with 4-13 min left. Buy at the ask + fee, sell when the bid is 12¢ higher, otherwise hold to settlement. Alert when expected profit ≥ 3¢.

| Market | Weeks test | Months test | Proven |
|---|---|---|---|
| DOGE | setups 6,180, target reached normally 58% | setups 47,156, target reached normally 56% | — |
| XRP | setups 6,259, target reached normally 59% | setups 47,019, target reached normally 56% | — |
| ETH | setups 5,944, target reached normally 55% | setups 47,876, target reached normally 56% | — |
| BTC | setups 6,258, target reached normally 56% | setups 50,237, target reached normally 56% | — |
| SOL | setups 6,179, target reached normally 59% | setups 47,481, target reached normally 56% | — |
