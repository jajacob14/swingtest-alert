# Kalshi crypto 15-min model report
Trained 2026-12-15 02:23 ET

Model = Kalshi's own price + what it misses (quote changes, spread, volume, order flow, big-money flow, time left, session, market).
**Weeks** = trained on the older 70% of the last 3 weeks, tested on the newest 30%. **Months** = trained on the 3 weeks, tested on older months it never saw. Edge bets buy at the ask + fee when the model beats it by 4+ pts (≤70¢), held to settlement.
Order-flow coverage: 0% of rows · commodity whale events on file: 529304

| Market | Weeks test | Months test | Proven |
|---|---|---|---|
| DOGE | 598 windows · right 72% vs Kalshi 72% · logloss 0.538 vs 0.5369 · edge bets 3: won 0%, ROI -100% | 3139 windows · right 76% vs Kalshi 76% · logloss 0.4915 vs 0.4903 | — |
| XRP | 597 windows · right 72% vs Kalshi 71% · logloss 0.5322 vs 0.5327 · edge bets 1: won 0%, ROI -100% | 3140 windows · right 76% vs Kalshi 76% · logloss 0.4952 vs 0.4952 | — |
| ETH | 598 windows · right 75% vs Kalshi 75% · logloss 0.5097 vs 0.5106 | 3143 windows · right 75% vs Kalshi 75% · logloss 0.4995 vs 0.4991 | — |
| BTC | 598 windows · right 75% vs Kalshi 75% · logloss 0.5067 vs 0.5072 · edge bets 2: won 100%, ROI +84% | 3143 windows · right 74% vs Kalshi 74% · logloss 0.5132 vs 0.5108 · edge bets 6: won 50%, ROI -2% | — |
| SOL | 598 windows · right 72% vs Kalshi 72% · logloss 0.5424 vs 0.5407 | 3144 windows · right 75% vs Kalshi 75% · logloss 0.498 vs 0.4977 | — |
| NEAR | 597 windows · right 72% vs Kalshi 72% · logloss 0.5251 vs 0.5249 | 3141 windows · right 75% vs Kalshi 75% · logloss 0.4985 vs 0.4985 | — |
| HYPE | 598 windows · right 74% vs Kalshi 75% · logloss 0.5078 vs 0.5036 · edge bets 4: won 100%, ROI +91% | 3140 windows · right 75% vs Kalshi 74% · logloss 0.5123 vs 0.5115 | — |
| BNB | 597 windows · right 75% vs Kalshi 75% · logloss 0.5077 vs 0.5065 · edge bets 1: won 100%, ROI +61% | 3138 windows · right 75% vs Kalshi 75% · logloss 0.4983 vs 0.4973 | — |
| ZEC | 598 windows · right 77% vs Kalshi 77% · logloss 0.4758 vs 0.4768 | 2987 windows · right 74% vs Kalshi 74% · logloss 0.5083 vs 0.5082 | — |

**All weeks:** 5379 windows · right 74% vs Kalshi 74% · logloss 0.5163 vs 0.5156 · edge bets 11: won 64%, ROI +13%

**All months:** 28115 windows · right 75% vs Kalshi 75% · logloss 0.5016 vs 0.5009 · edge bets 6: won 50%, ROI -2%

| Month | Result |
|---|---|
| 2026-09 | 822 windows · right 76% vs Kalshi 76% · logloss 0.4803 vs 0.4813 |
| 2026-10 | 8744 windows · right 76% vs Kalshi 75% · logloss 0.4958 vs 0.4954 · edge bets 4: won 50%, ROI -6% |
| 2026-11 | 18549 windows · right 75% vs Kalshi 75% · logloss 0.5053 vs 0.5044 · edge bets 2: won 50%, ROI +8% |

Strongest signals: `s_US` -0.024, `svz` -0.024, `s_ASIA` +0.024, `tleft` -0.023, `m_NEAR` -0.015

## Cheap-spike alerts
Contracts at 20¢ or less, 2-13 min left. Buy at the ask + fee, sell at 2x (at least +10¢) if the bid gets there before the close, otherwise hold to settlement. Alert when expected profit ≥ 3¢ per contract.

| Market | Weeks test | Months test | Proven |
|---|---|---|---|
| DOGE | setups 2,120, target reached normally 24% | setups 13,748, target reached normally 22% | — |
| XRP | setups 2,149, target reached normally 23% | setups 13,680, target reached normally 22% | — |
| ETH | setups 2,200, target reached normally 23% | setups 12,964, target reached normally 24% | — |
| BTC | setups 2,114, target reached normally 22% | setups 12,751, target reached normally 22% | — |
| SOL | setups 2,213, target reached normally 25% | setups 13,335, target reached normally 22% | — |
| NEAR | setups 2,121, target reached normally 21% | setups 13,441, target reached normally 22% | — |
| HYPE | setups 2,297, target reached normally 22% | setups 13,217, target reached normally 24% | — |
| BNB | setups 2,277, target reached normally 25% | setups 13,073, target reached normally 21% | — |
| ZEC | setups 2,360, target reached normally 21% | setups 12,662, target reached normally 22% | — |

**All weeks:** setups 19,851, target reached normally 23%

**All months:** setups 118,871, target reached normally 22%

## Wave alerts (buy near the low, cash out before the close)
Either side at 12-60¢ with 4-13 min left. Buy at the ask + fee, sell when the bid is 12¢ higher, otherwise hold to settlement. Alert when expected profit ≥ 3¢.

| Market | Weeks test | Months test | Proven |
|---|---|---|---|
| DOGE | setups 6,303, target reached normally 58% | setups 29,555, target reached normally 56% | — |
| XRP | setups 6,377, target reached normally 59% | setups 29,404, target reached normally 55% | — |
| ETH | setups 6,014, target reached normally 56% | setups 30,429, target reached normally 56% | — |
| BTC | setups 6,370, target reached normally 56% | setups 31,236, target reached normally 57% | — |
| SOL | setups 6,251, target reached normally 59% | setups 30,040, target reached normally 56% | — |
| NEAR | setups 6,225, target reached normally 58% | setups 29,811, target reached normally 56% | — |
| HYPE | setups 6,050, target reached normally 56% | setups 29,806, target reached normally 57% | — |
| BNB | setups 5,997, target reached normally 57% | setups 29,735, target reached normally 55% | — |
| ZEC | setups 5,807, target reached normally 55% | setups 28,419, target reached normally 56% | — |
