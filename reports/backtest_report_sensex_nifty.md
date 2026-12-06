# Backtest report: strategies on the Sensex and Nifty 50

Date: 6 Dec 2026. Data: Yahoo Finance daily bars (open, high, low, close), about 14 years.
**For information only. Not investment advice.** Follows the earlier reports in this folder.

## 1. Verdict
- **The index itself:** the best entries win about **59-62%** of the time, and the baseline (buy any day in an
  uptrend) wins about 53%. Average gains are small (+0.3% to +0.5% per trade).
- **Your weekly %R + MACD + breakout rule has no edge** on the Sensex (47.6% wins over 5 days, about 0% average).
- **Buying calls wins less than half the time** (36-44%) even on the best signals.
- **Put credit spreads win 73-84%** but earn little on average and can lose the full risk on a trade.

## 2. Data and method
- **Sensex (^BSESN):** 27 Dec 2012 to 4 Dec 2026, 3,684 days. **Nifty 50 (^NSEI):** 2 Jan 2013 to 4 Dec 2026, 3,682 days.
- First 260 days used for indicator warm-up. The remaining period was split into **three equal eras**
  (Sensex: to 23 Aug 2017, to 11 Apr 2022, to Dec 2026) to check that results hold in each.
- **Entry:** the next day's open after the signal. **Exit:** the close of the 1st, 3rd or 5th trading day.
- Win = the trade made money (long: index higher; short: index lower). PF = profit factor (total gains / total losses).
- No trading costs are included in the index-level results.

Strategy definitions ("uptrend" = close above the 200-day average and 20-day average above the 50-day;
"downtrend" = close below the 200-day average):

| Code | Rule |
|---|---|
| A | Uptrend (baseline: buy every such day) |
| B | Uptrend and RSI-2 below 10 |
| C | Uptrend and RSI-2 below 5 |
| D | Uptrend and 3 consecutive down closes |
| E | Uptrend and close below the lower Bollinger band (20, 2) |
| F | Uptrend and the open gaps down more than 0.5% below the previous close |
| G | Close above the previous 20-day high and above the 50-day average |
| H | Your rule: weekly Williams %R(200) above -20, weekly MACD(24,52,14) above signal and above 0, plus a 20-day breakout |
| P | Short: downtrend and RSI-2 above 90 |
| Q | Short: close below the previous 20-day low, in a downtrend |

## 3. Results: the Sensex itself
| Strategy | Hold | Trades | Win rate | Average | PF | Win rate by era (1 / 2 / 3) |
|---|---|---|---|---|---|---|
| A baseline | 1 day | 2,245 | 45.3% | -0.09% | 0.71 | 42 / 46 / 48 |
| A baseline | 3 days | 2,245 | 52.7% | 0.00% | 1.00 | 50 / 55 / 53 |
| A baseline | 5 days | 2,245 | 53.4% | +0.08% | 1.11 | 51 / 55 / 53 |
| B RSI-2 < 10 | 3 days | 240 | 53.8% | +0.11% | 1.18 | 49 / 55 / 58 |
| B RSI-2 < 10 | 5 days | 240 | 56.2% | +0.34% | 1.58 | 57 / 56 / 55 |
| C RSI-2 < 5 | 3 days | 133 | 54.9% | +0.29% | 1.55 | 51 / 57 / 59 |
| C RSI-2 < 5 | 5 days | 133 | 59.4% | +0.54% | 2.08 | 64 / 59 / 52 |
| D 3 down days | 5 days | 245 | 51.8% | +0.15% | 1.21 | 54 / 47 / 56 |
| E Bollinger | 3 days | 61 | 60.7% | +0.44% | 1.78 | 73 / 56 / 50 |
| E Bollinger | 5 days | 61 | 59.0% | +0.50% | 1.99 | 77 / 48 / 50 |
| F gap-down open | 3 days | 105 | 60.0% | +0.26% | 1.54 | 62 / 63 / 57 |
| **F gap-down open** | **5 days** | **105** | **61.0%** | **+0.36%** | **1.62** | **67 / 60 / 59** |
| G 20-day breakout | 5 days | 381 | 51.2% | +0.09% | 1.16 | 49 / 51 / 54 |
| **H your rule** | 3 days | 189 | 50.3% | -0.03% | 0.93 | 42 / 57 / 43 |
| **H your rule** | 5 days | 189 | **47.6%** | +0.02% | 1.04 | 38 / 52 / 44 |
| P short RSI-2 > 90 | 3 days | 60 | 61.7% | +0.23% | 1.39 | 77 / 50 / 54 |
| Q short breakdown | 5 days | 94 | 38.3% | -0.29% | 0.79 | 31 / 36 / 45 |

All strategies lose or break even when held for only 1 day (win rates 40-46%, except short P at 56.7%).

## 4. Results: the Nifty 50 (selected rows)
| Strategy | Hold | Trades | Win rate | Average | PF | Win rate by era |
|---|---|---|---|---|---|---|
| A baseline | 5 days | 2,256 | 54.0% | +0.11% | 1.17 | 53 / 55 / 53 |
| C RSI-2 < 5 | 5 days | 121 | 57.9% | +0.59% | 2.26 | 64 / 57 / 50 |
| E Bollinger | 3 days | 65 | **72.3%** | +0.73% | 3.31 | 82 / 68 / 67 |
| F gap-down open | 5 days | 138 | 61.6% | +0.34% | 1.54 | 58 / 64 / 63 |
| H your rule | 5 days | 215 | 51.6% | +0.09% | 1.19 | 50 / 60 / 41 |

## 5. Results: simulated options
Pricing: Black-Scholes, 30 days to expiry, volatility = 20-day realised volatility x 1.1 (minimum 10%),
6.5% interest, 1% cost on each leg traded, no volatility skew. ATM call: bought at the next open, sold at the close of
day 3. Put credit spread: sell a put 0.5 standard deviations (sd) below, buy one 0.5 sd lower, held to expiry (21 trading days).
Spread return is % of maximum risk.

| Index | Signal | ATM call 3 days: win / average / worst | Put credit spread: win / average / worst |
|---|---|---|---|
| Sensex | A baseline | 41.6% / -4.9% / -98% | 77.9% / +0.7% / -100% |
| Sensex | B RSI-2 < 10 | 43.3% / -0.1% / -89% | 72.9% / -3.0% / -100% |
| Sensex | C RSI-2 < 5 | 43.6% / +4.0% / -79% | 74.4% / -0.6% / -100% |
| Sensex | D 3 down days | 40.4% / -4.3% / -94% | 72.7% / -4.5% / -100% |
| Sensex | H your rule | **36.0% / -8.4%** / -75% | **81.0% / +4.0%** / -100% |
| Nifty | A baseline | 42.6% / -4.5% / -98% | 79.1% / +1.8% / -100% |
| Nifty | C RSI-2 < 5 | 43.8% / +4.4% / -78% | 75.2% / -3.4% / -100% |
| Nifty | H your rule | 40.5% / -7.1% / -87% | 83.7% / +6.7% / -100% |

## 6. Findings
1. **Dip and gap-down entries in an uptrend beat the baseline** by about 5-8 win-rate points over 5 days.
   The gap-down entry (F) was the most consistent across eras (67 / 60 / 59% on the Sensex).
2. **Your weekly %R + MACD + breakout rule shows no edge** on either index, and it is the worst for call buyers.
3. **Call buyers win less than 45% of the time** because of time decay, even when the index entry wins 55-60%.
4. **Put spreads win 73-84% of trades, but the average return is small.** Their positive averages are close to
   what a rising market gives on any day (baseline +0.7% to +1.8%), so the signal adds little.
5. **Every spread row has a worst trade of -100%** of the risked amount.

## 7. Limits of this test
- Options are modelled, not real quotes. Real skew, bid-ask spreads and liquidity are not included.
- **The put-spread drawdown was not measured.** Losses cluster in sharp falls, so real worst periods could be large.
- 2012-2026 was mostly a rising market, which favours buying dips and selling puts.
- Many strategies were tried, so the best-looking rows (small trade counts such as 61 and 65) may be partly luck.
- Entry at the next open, exit at a close; no brokerage, taxes or margin are included, and no stop-loss was tested.
- Sensex option prices and lot sizes were not available from NSE's files.
- Past results do not predict future results.

## 8. Files
- `reports/backtest_sensex_nifty_strategies.py`: this test
- Earlier tests: `backtest_wr_macd_breakout.py`, `backtest_improvements_stop_target.py`, `backtest_bull_call_spread.py`, `backtest_put_credit_spread.py`
