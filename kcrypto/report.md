# Kalshi crypto 15-min model report
Trained 2026-11-30 18:27 ET

Model = Kalshi's own price + what it misses (quote changes, spread, volume, order flow, big-money flow, time left, session, market).
**Weeks** = trained on the older 70% of the last 3 weeks, tested on the newest 30%. **Months** = trained on the 3 weeks, tested on older months it never saw. Edge bets buy at the ask + fee when the model beats it by 4+ pts (≤70¢), held to settlement.
Order-flow coverage: 0% of rows · commodity whale events on file: 501569

| Market | Weeks test | Months test | Proven |
|---|---|---|---|
| DOGE | 597 windows · right 72% vs Kalshi 72% · logloss 0.5335 vs 0.5348 · edge bets 18: won 44%, ROI -19% | 3993 windows · right 76% vs Kalshi 76% · logloss 0.479 vs 0.4802 · edge bets 1: won 100%, ROI +75% | — |
| XRP | 598 windows · right 72% vs Kalshi 72% · logloss 0.5229 vs 0.5207 · edge bets 9: won 33%, ROI -36% | 3992 windows · right 76% vs Kalshi 76% · logloss 0.4884 vs 0.4887 · edge bets 1: won 100%, ROI +41% | — |
| ETH | 598 windows · right 73% vs Kalshi 73% · logloss 0.5212 vs 0.5199 · edge bets 15: won 47%, ROI -14% | 3993 windows · right 76% vs Kalshi 76% · logloss 0.4834 vs 0.483 | — |
| BTC | 598 windows · right 72% vs Kalshi 73% · logloss 0.5261 vs 0.5226 · edge bets 47: won 40%, ROI -28% | 3997 windows · right 74% vs Kalshi 74% · logloss 0.5053 vs 0.5056 · edge bets 6: won 17%, ROI -74% | — |
| SOL | 597 windows · right 74% vs Kalshi 74% · logloss 0.5143 vs 0.5146 · edge bets 16: won 75%, ROI +36% | 3994 windows · right 76% vs Kalshi 76% · logloss 0.4919 vs 0.492 · edge bets 1: won 100%, ROI +79% | — |

**All weeks:** 2988 windows · right 73% vs Kalshi 73% · logloss 0.5236 vs 0.5225 · edge bets 105: won 47%, ROI -15%

**All months:** 19969 windows · right 76% vs Kalshi 76% · logloss 0.4897 vs 0.49 · edge bets 9: won 44%, ROI -29%

| Month | Result |
|---|---|
| 2026-08 | 1427 windows · right 78% vs Kalshi 78% · logloss 0.4636 vs 0.4634 |
| 2026-09 | 4743 windows · right 77% vs Kalshi 77% · logloss 0.4718 vs 0.4719 · edge bets 4: won 100%, ROI +62% |
| 2026-10 | 9530 windows · right 75% vs Kalshi 75% · logloss 0.4967 vs 0.4969 · edge bets 2: won 0%, ROI -100% |
| 2026-11 | 4269 windows · right 75% vs Kalshi 75% · logloss 0.5037 vs 0.5045 · edge bets 3: won 0%, ROI -100% |

Strongest signals: `sgap` +0.050, `dmid5` +0.043, `s_US` -0.031, `s_EU` +0.028, `tleft` -0.021

## Cheap-spike alerts
Contracts at 20¢ or less, 2-13 min left. Buy at the ask + fee, sell at 2x (at least +10¢) if the bid gets there before the close, otherwise hold to settlement. Alert when expected profit ≥ 3¢ per contract.

| Market | Weeks test | Months test | Proven |
|---|---|---|---|
| DOGE | setups 2,300, target reached normally 23% | setups 17,302, target reached normally 20% | — |
| XRP | setups 2,473, target reached normally 24% | setups 17,293, target reached normally 21% | — |
| ETH | setups 2,234, target reached normally 22% | setups 16,818, target reached normally 20% | — |
| BTC | setups 2,250, target reached normally 22% | setups 16,023, target reached normally 20% | — |
| SOL | setups 2,423, target reached normally 22% | setups 17,022, target reached normally 21% | — |

**All weeks:** setups 11,680, target reached normally 22%

**All months:** setups 84,458, target reached normally 20%

## Wave alerts (buy near the low, cash out before the close)
Either side at 12-60¢ with 4-13 min left. Buy at the ask + fee, sell when the bid is 12¢ higher, otherwise hold to settlement. Alert when expected profit ≥ 3¢.

| Market | Weeks test | Months test | Proven |
|---|---|---|---|
| DOGE | setups 6,205, target reached normally 59% | setups 38,017, target reached normally 55% | — |
| XRP | setups 5,852, target reached normally 59% | setups 38,311, target reached normally 56% | — |
| ETH | setups 6,111, target reached normally 58% | setups 38,684, target reached normally 55% | — |
| BTC | setups 6,362, target reached normally 57% | setups 41,102, target reached normally 56% | — |
| SOL | setups 5,974, target reached normally 56% | setups 38,148, target reached normally 56% | — |
