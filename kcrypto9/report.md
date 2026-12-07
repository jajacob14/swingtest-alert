# Kalshi crypto 15-min model report
Trained 2026-12-07 07:36 ET

Model = Kalshi's own price + what it misses (quote changes, spread, volume, order flow, big-money flow, time left, session, market).
**Weeks** = trained on the older 70% of the last 3 weeks, tested on the newest 30%. **Months** = trained on the 3 weeks, tested on older months it never saw. Edge bets buy at the ask + fee when the model beats it by 4+ pts (≤70¢), held to settlement.
Order-flow coverage: 0% of rows · commodity whale events on file: 327615

| Market | Weeks test | Months test | Proven |
|---|---|---|---|
| DOGE | 598 windows · right 73% vs Kalshi 73% · logloss 0.5285 vs 0.5264 · edge bets 25: won 44%, ROI -20% | 2400 windows · right 76% vs Kalshi 76% · logloss 0.4883 vs 0.4883 · edge bets 1: won 100%, ROI +108% | — |
| XRP | 597 windows · right 73% vs Kalshi 73% · logloss 0.5144 vs 0.5112 · edge bets 13: won 54%, ROI -5% | 2401 windows · right 76% vs Kalshi 76% · logloss 0.49 vs 0.4901 | — |
| ETH | 598 windows · right 75% vs Kalshi 75% · logloss 0.4948 vs 0.4891 · edge bets 63: won 48%, ROI -13% | 2404 windows · right 75% vs Kalshi 76% · logloss 0.4982 vs 0.498 | — |
| BTC | 597 windows · right 74% vs Kalshi 74% · logloss 0.5101 vs 0.5104 · edge bets 11: won 27%, ROI -52% | 2404 windows · right 74% vs Kalshi 74% · logloss 0.5113 vs 0.5119 · edge bets 2: won 50%, ROI -11% | — |
| SOL | 597 windows · right 74% vs Kalshi 74% · logloss 0.5182 vs 0.5181 · edge bets 20: won 55%, ROI +3% | 2405 windows · right 76% vs Kalshi 75% · logloss 0.4957 vs 0.496 | — |
| NEAR | 598 windows · right 74% vs Kalshi 75% · logloss 0.5005 vs 0.4986 · edge bets 6: won 100%, ROI +76% | 2402 windows · right 75% vs Kalshi 75% · logloss 0.5006 vs 0.5016 | — |
| HYPE | 598 windows · right 74% vs Kalshi 74% · logloss 0.5029 vs 0.5024 · edge bets 10: won 40%, ROI -28% | 2401 windows · right 75% vs Kalshi 75% · logloss 0.5066 vs 0.5069 | — |
| BNB | 598 windows · right 76% vs Kalshi 76% · logloss 0.4868 vs 0.4828 · edge bets 24: won 38%, ROI -31% | 2399 windows · right 75% vs Kalshi 75% · logloss 0.5021 vs 0.5026 | — |
| ZEC | 598 windows · right 75% vs Kalshi 75% · logloss 0.501 vs 0.4985 · edge bets 2: won 50%, ROI -24% | 2248 windows · right 75% vs Kalshi 75% · logloss 0.5086 vs 0.5091 | — |

**All weeks:** 5379 windows · right 74% vs Kalshi 74% · logloss 0.5064 vs 0.5042 · edge bets 174: won 47%, ROI -15%

**All months:** 21464 windows · right 75% vs Kalshi 75% · logloss 0.5001 vs 0.5005 · edge bets 3: won 67%, ROI +25%

| Month | Result |
|---|---|
| 2026-09 | 822 windows · right 76% vs Kalshi 76% · logloss 0.4795 vs 0.4813 · edge bets 1: won 100%, ROI +108% |
| 2026-10 | 8744 windows · right 76% vs Kalshi 75% · logloss 0.4949 vs 0.4954 · edge bets 2: won 50%, ROI -11% |
| 2026-11 | 11898 windows · right 75% vs Kalshi 75% · logloss 0.5054 vs 0.5055 |

Strongest signals: `sgap` +0.043, `tleft` -0.042, `s_US` -0.029, `dmid5` +0.022, `m_BTC` +0.020

## Cheap-spike alerts
Contracts at 20¢ or less, 2-13 min left. Buy at the ask + fee, sell at 2x (at least +10¢) if the bid gets there before the close, otherwise hold to settlement. Alert when expected profit ≥ 3¢ per contract.

| Market | Weeks test | Months test | Proven |
|---|---|---|---|
| DOGE | setups 2,303, target reached normally 24% | setups 10,715, target reached normally 22% | — |
| XRP | setups 2,256, target reached normally 21% | setups 10,562, target reached normally 21% | — |
| ETH | setups 2,306, target reached normally 21% | setups 9,948, target reached normally 24% | — |
| BTC | setups 2,346, target reached normally 20% | setups 9,754, target reached normally 22% | — |
| SOL | setups 2,233, target reached normally 22% | setups 10,277, target reached normally 22% | — |
| NEAR | setups 2,363, target reached normally 22% | setups 10,244, target reached normally 22% | — |
| HYPE | setups 2,310, target reached normally 18% | setups 10,231, target reached normally 24% | — |
| BNB | setups 2,363, target reached normally 22% | setups 9,980, target reached normally 21% | — |
| ZEC | setups 2,501, target reached normally 21% | setups 9,719, target reached normally 22% | — |

**All weeks:** setups 20,981, target reached normally 21%

**All months:** setups 91,430, target reached normally 22%

## Wave alerts (buy near the low, cash out before the close)
Either side at 12-60¢ with 4-13 min left. Buy at the ask + fee, sell when the bid is 12¢ higher, otherwise hold to settlement. Alert when expected profit ≥ 3¢.

| Market | Weeks test | Months test | Proven |
|---|---|---|---|
| DOGE | setups 5,970, target reached normally 57% | setups 22,437, target reached normally 55% | — |
| XRP | setups 5,867, target reached normally 56% | setups 22,544, target reached normally 55% | — |
| ETH | setups 5,865, target reached normally 55% | setups 23,256, target reached normally 56% | — |
| BTC | setups 5,923, target reached normally 56% | setups 23,967, target reached normally 56% | — |
| SOL | setups 5,949, target reached normally 56% | setups 22,872, target reached normally 56% | — |
| NEAR | setups 5,799, target reached normally 57% | setups 22,868, target reached normally 56% | — |
| HYPE | setups 5,836, target reached normally 55% | setups 22,644, target reached normally 56% | — |
| BNB | setups 5,756, target reached normally 55% | setups 22,699, target reached normally 55% | — |
| ZEC | setups 5,595, target reached normally 56% | setups 21,208, target reached normally 56% | — |
