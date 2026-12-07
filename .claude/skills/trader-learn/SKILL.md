---
name: trader-learn
description: >-
  Self-learning trade journal. Records every real or paper trade (symbol, side, instrument, entry, exit,
  quantity, strategy, notes), then computes the truth about each strategy: win rate, average result,
  profit factor, expectancy in R and max drawdown, and compares them with what the backtest promised.
  Use when the user says "log my trade", "I bought", "I sold", "I closed", "how am I doing", "my results",
  "which strategy works for me", "review my trades", or after any trade closes.
argument-hint: "[add | list | stats]"
---

# trader-learn

Learning only works from honest data. This skill keeps a journal in `trader/journal.json` and reports what
actually happened, not what was hoped for. It never places orders.

```bash
python3 "${CLAUDE_SKILL_DIR}/journal.py" add --symbol KOTAKBANK --strategy dip_uptrend --instrument option \
    --side long --entry 12.10 --exit 9.20 --qty 2000 --risk 24200 --notes "stopped out"
python3 "${CLAUDE_SKILL_DIR}/journal.py" list
python3 "${CLAUDE_SKILL_DIR}/journal.py" stats
```

`--risk` is the most money you could lose on the trade (what you risked). Result in R = profit divided by risk.
Add `--date YYYY-MM-DD` for older trades. Costs (brokerage, taxes) can go in `--costs`.

## What to do with the stats
1. Read `stats` per strategy. Fewer than 30 trades means "too early to know", say so plainly.
2. Compare each strategy's real average R with its backtest expectation. A big gap means the backtest was too optimistic.
3. If a strategy is negative after 30+ trades, tell the user to stop it, and hand it to `/trader-improve`.
4. Look for behaviour patterns in the notes (moving stops, averaging down, trading after a loss) and name them.
5. Never praise a lucky streak. Show the sample size next to every number.
