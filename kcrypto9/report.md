# Kalshi crypto 15-min model report
Trained 2026-12-09 13:07 ET

Model = Kalshi's own price + what it misses (quote changes, spread, volume, order flow, big-money flow, time left, session, market).
**Weeks** = trained on the older 70% of the last 3 weeks, tested on the newest 30%. **Months** = trained on the 3 weeks, tested on older months it never saw. Edge bets buy at the ask + fee when the model beats it by 4+ pts (≤70¢), held to settlement.
Order-flow coverage: 0% of rows · commodity whale events on file: 386487

| Market | Weeks test | Months test | Proven |
|---|---|---|---|
| DOGE | 597 windows · right 74% vs Kalshi 73% · logloss 0.5176 vs 0.5182 · edge bets 5: won 40%, ROI -29% | 2614 windows · right 76% vs Kalshi 76% · logloss 0.4922 vs 0.491 | — |
| XRP | 597 windows · right 72% vs Kalshi 72% · logloss 0.5293 vs 0.5295 · edge bets 4: won 100%, ROI +84% | 2615 windows · right 76% vs Kalshi 76% · logloss 0.4932 vs 0.493 | — |
| ETH | 598 windows · right 76% vs Kalshi 76% · logloss 0.4943 vs 0.4931 · edge bets 4: won 50%, ROI -7% | 2618 windows · right 75% vs Kalshi 76% · logloss 0.4978 vs 0.4975 | — |
| BTC | 598 windows · right 74% vs Kalshi 73% · logloss 0.5156 vs 0.5169 · edge bets 4: won 100%, ROI +69% | 2618 windows · right 74% vs Kalshi 74% · logloss 0.5099 vs 0.5097 | — |
| SOL | 598 windows · right 73% vs Kalshi 73% · logloss 0.5238 vs 0.5239 · edge bets 2: won 0%, ROI -100% | 2619 windows · right 76% vs Kalshi 75% · logloss 0.4964 vs 0.4965 | — |
| NEAR | 597 windows · right 74% vs Kalshi 75% · logloss 0.5032 vs 0.5017 · edge bets 6: won 67%, ROI +26% | 2616 windows · right 75% vs Kalshi 75% · logloss 0.5 vs 0.5003 | — |
| HYPE | 598 windows · right 74% vs Kalshi 74% · logloss 0.5117 vs 0.5087 · edge bets 2: won 0%, ROI -100% | 2615 windows · right 75% vs Kalshi 75% · logloss 0.5095 vs 0.5092 | — |
| BNB | 598 windows · right 75% vs Kalshi 76% · logloss 0.501 vs 0.4985 · edge bets 5: won 60%, ROI +10% | 2613 windows · right 75% vs Kalshi 75% · logloss 0.5004 vs 0.4999 | — |
| ZEC | 597 windows · right 74% vs Kalshi 74% · logloss 0.5061 vs 0.5043 · edge bets 3: won 33%, ROI -39% | 2462 windows · right 74% vs Kalshi 75% · logloss 0.5095 vs 0.5098 | — |

**All weeks:** 5378 windows · right 74% vs Kalshi 74% · logloss 0.5114 vs 0.5105 · edge bets 35: won 57%, ROI +4%

**All months:** 23390 windows · right 75% vs Kalshi 75% · logloss 0.501 vs 0.5007

| Month | Result |
|---|---|
| 2026-09 | 822 windows · right 76% vs Kalshi 76% · logloss 0.4796 vs 0.4813 |
| 2026-10 | 8744 windows · right 76% vs Kalshi 75% · logloss 0.4953 vs 0.4954 |
| 2026-11 | 13824 windows · right 75% vs Kalshi 75% · logloss 0.5058 vs 0.5052 |

Strongest signals: `tleft` -0.039, `s_US` -0.026, `s_ASIA` +0.026, `dmid5` +0.021, `sgap` +0.019

## Cheap-spike alerts
Contracts at 20¢ or less, 2-13 min left. Buy at the ask + fee, sell at 2x (at least +10¢) if the bid gets there before the close, otherwise hold to settlement. Alert when expected profit ≥ 3¢ per contract.

| Market | Weeks test | Months test | Proven |
|---|---|---|---|
| DOGE | setups 2,251, target reached normally 21% | setups 11,593, target reached normally 22% | — |
| XRP | setups 2,155, target reached normally 21% | setups 11,447, target reached normally 22% | — |
| ETH | setups 2,195, target reached normally 20% | setups 10,834, target reached normally 24% | — |
| BTC | setups 2,185, target reached normally 20% | setups 10,621, target reached normally 22% | — |
| SOL | setups 2,180, target reached normally 21% | setups 11,180, target reached normally 22% | — |
| NEAR | setups 2,286, target reached normally 21% | setups 11,197, target reached normally 22% | — |
| HYPE | setups 2,178, target reached normally 18% | setups 11,086, target reached normally 24% | — |
| BNB | setups 2,201, target reached normally 22% | setups 10,886, target reached normally 21% | — |
| ZEC | setups 2,423, target reached normally 19% | setups 10,620, target reached normally 22% | — |

**All weeks:** setups 20,054, target reached normally 20%

**All months:** setups 99,464, target reached normally 22%

## Wave alerts (buy near the low, cash out before the close)
Either side at 12-60¢ with 4-13 min left. Buy at the ask + fee, sell when the bid is 12¢ higher, otherwise hold to settlement. Alert when expected profit ≥ 3¢.

| Market | Weeks test | Months test | Proven |
|---|---|---|---|
| DOGE | setups 6,031, target reached normally 58% | setups 24,431, target reached normally 55% | — |
| XRP | setups 5,991, target reached normally 57% | setups 24,484, target reached normally 55% | — |
| ETH | setups 5,947, target reached normally 55% | setups 25,196, target reached normally 56% | — |
| BTC | setups 6,113, target reached normally 55% | setups 26,028, target reached normally 56% | — |
| SOL | setups 6,032, target reached normally 57% | setups 24,899, target reached normally 56% | — |
| NEAR | setups 5,979, target reached normally 58% | setups 24,806, target reached normally 56% | — |
| HYPE | setups 6,040, target reached normally 55% | setups 24,697, target reached normally 56% | — |
| BNB | setups 5,925, target reached normally 56% | setups 24,773, target reached normally 55% | — |
| ZEC | setups 5,708, target reached normally 56% | setups 23,208, target reached normally 56% | — |
