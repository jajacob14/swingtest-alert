# Kalshi crypto 15-min model report
Trained 2026-12-11 22:42 ET

Model = Kalshi's own price + what it misses (quote changes, spread, volume, order flow, big-money flow, time left, session, market).
**Weeks** = trained on the older 70% of the last 3 weeks, tested on the newest 30%. **Months** = trained on the 3 weeks, tested on older months it never saw. Edge bets buy at the ask + fee when the model beats it by 4+ pts (≤70¢), held to settlement.
Order-flow coverage: 0% of rows · commodity whale events on file: 450202

| Market | Weeks test | Months test | Proven |
|---|---|---|---|
| DOGE | 597 windows · right 72% vs Kalshi 72% · logloss 0.5415 vs 0.5413 · edge bets 3: won 33%, ROI -46% | 2836 windows · right 76% vs Kalshi 76% · logloss 0.492 vs 0.4913 | — |
| XRP | 597 windows · right 68% vs Kalshi 68% · logloss 0.5752 vs 0.5748 · edge bets 3: won 100%, ROI +86% | 2837 windows · right 76% vs Kalshi 76% · logloss 0.4957 vs 0.4959 | — |
| ETH | 598 windows · right 74% vs Kalshi 74% · logloss 0.5218 vs 0.5214 · edge bets 1: won 100%, ROI +96% | 2840 windows · right 75% vs Kalshi 75% · logloss 0.5004 vs 0.5005 | — |
| BTC | 598 windows · right 73% vs Kalshi 73% · logloss 0.5298 vs 0.5308 · edge bets 3: won 100%, ROI +79% | 2840 windows · right 74% vs Kalshi 74% · logloss 0.5121 vs 0.5117 | — |
| SOL | 597 windows · right 70% vs Kalshi 70% · logloss 0.5688 vs 0.5674 · edge bets 2: won 0%, ROI -100% | 2841 windows · right 75% vs Kalshi 75% · logloss 0.4997 vs 0.4998 | — |
| NEAR | 598 windows · right 74% vs Kalshi 74% · logloss 0.5073 vs 0.5082 · edge bets 1: won 0%, ROI -100% | 2838 windows · right 75% vs Kalshi 75% · logloss 0.5004 vs 0.5012 | — |
| HYPE | 598 windows · right 74% vs Kalshi 74% · logloss 0.5087 vs 0.5065 · edge bets 2: won 0%, ROI -100% | 2837 windows · right 75% vs Kalshi 75% · logloss 0.5105 vs 0.5103 | — |
| BNB | 598 windows · right 74% vs Kalshi 74% · logloss 0.5222 vs 0.5202 · edge bets 3: won 33%, ROI -36% | 2835 windows · right 75% vs Kalshi 75% · logloss 0.4999 vs 0.4999 | — |
| ZEC | 598 windows · right 74% vs Kalshi 74% · logloss 0.5225 vs 0.5209 · edge bets 4: won 25%, ROI -52% | 2684 windows · right 75% vs Kalshi 75% · logloss 0.5086 vs 0.5088 | — |

**All weeks:** 5379 windows · right 72% vs Kalshi 73% · logloss 0.5331 vs 0.5324 · edge bets 22: won 46%, ROI -17%

**All months:** 25388 windows · right 75% vs Kalshi 75% · logloss 0.5021 vs 0.5022

| Month | Result |
|---|---|
| 2026-09 | 822 windows · right 76% vs Kalshi 76% · logloss 0.4803 vs 0.4813 |
| 2026-10 | 8744 windows · right 76% vs Kalshi 75% · logloss 0.4954 vs 0.4954 |
| 2026-11 | 15822 windows · right 75% vs Kalshi 75% · logloss 0.507 vs 0.507 |

Strongest signals: `tleft` -0.031, `s_US` -0.025, `s_ASIA` +0.017, `m_NEAR` -0.015, `sgap` +0.015

## Cheap-spike alerts
Contracts at 20¢ or less, 2-13 min left. Buy at the ask + fee, sell at 2x (at least +10¢) if the bid gets there before the close, otherwise hold to settlement. Alert when expected profit ≥ 3¢ per contract.

| Market | Weeks test | Months test | Proven |
|---|---|---|---|
| DOGE | setups 2,133, target reached normally 22% | setups 12,509, target reached normally 22% | — |
| XRP | setups 2,038, target reached normally 25% | setups 12,384, target reached normally 22% | — |
| ETH | setups 2,120, target reached normally 24% | setups 11,732, target reached normally 24% | — |
| BTC | setups 2,077, target reached normally 24% | setups 11,573, target reached normally 22% | — |
| SOL | setups 2,150, target reached normally 26% | setups 12,075, target reached normally 22% | — |
| NEAR | setups 2,290, target reached normally 23% | setups 12,163, target reached normally 22% | — |
| HYPE | setups 2,231, target reached normally 21% | setups 12,026, target reached normally 24% | — |
| BNB | setups 2,236, target reached normally 24% | setups 11,819, target reached normally 21% | — |
| ZEC | setups 2,296, target reached normally 21% | setups 11,458, target reached normally 22% | — |

**All weeks:** setups 19,571, target reached normally 23%

**All months:** setups 107,739, target reached normally 22%

## Wave alerts (buy near the low, cash out before the close)
Either side at 12-60¢ with 4-13 min left. Buy at the ask + fee, sell when the bid is 12¢ higher, otherwise hold to settlement. Alert when expected profit ≥ 3¢.

| Market | Weeks test | Months test | Proven |
|---|---|---|---|
| DOGE | setups 6,283, target reached normally 59% | setups 26,558, target reached normally 55% | — |
| XRP | setups 6,363, target reached normally 61% | setups 26,502, target reached normally 55% | — |
| ETH | setups 6,091, target reached normally 57% | setups 27,392, target reached normally 56% | — |
| BTC | setups 6,373, target reached normally 58% | setups 28,166, target reached normally 56% | — |
| SOL | setups 6,212, target reached normally 60% | setups 27,036, target reached normally 56% | — |
| NEAR | setups 6,090, target reached normally 58% | setups 26,851, target reached normally 56% | — |
| HYPE | setups 6,082, target reached normally 55% | setups 26,748, target reached normally 56% | — |
| BNB | setups 5,994, target reached normally 57% | setups 26,848, target reached normally 55% | — |
| ZEC | setups 5,831, target reached normally 57% | setups 25,421, target reached normally 56% | — |
