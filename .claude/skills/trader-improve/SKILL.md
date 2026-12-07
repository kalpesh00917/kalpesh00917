---
name: trader-improve
description: >-
  Self-improvement gate. Decides whether a trading idea or a change to a strategy is allowed to be used,
  using strict rules instead of hope: enough trades, positive after costs, profit factor, positive in BOTH
  halves of the data, a t-statistic that is raised for every variant tried (multiple-testing penalty), and a
  maximum drawdown. Outputs ADOPT or REJECT with reasons and writes approved strategies to
  trader/strategies.json. Use when the user says "improve the strategy", "test this idea", "is this strategy
  good", "make it more profitable", "add a filter", "optimise", or after trader-learn shows a strategy losing.
argument-hint: "[results.json] [--variants N]"
---

# trader-improve

Most "improvements" are overfitting: try 20 variants and one looks great by luck. This skill makes that visible.

## The loop
1. **State the idea in one sentence** and the reason it should work (who loses money so that you can win?).
   No reason, no test.
2. **Write down the rules before looking at results.** Count every variant you try (`--variants`).
3. **Backtest with the repo's scripts** (see `reports/` and `/trader-coder`). Rules: entry at the NEXT open,
   costs included, no look-ahead, test period split in two halves, one trade per day.
4. **Save per-trade results** as JSON: `[{"date": "2026-01-05", "r": 0.8}, ...]`, where `r` is the result in R
   (profit divided by the amount risked) after costs.
5. **Run the gate:**
   ```bash
   python3 "${CLAUDE_SKILL_DIR}/gate.py" results.json --name dip_uptrend --variants 12
   python3 "${CLAUDE_SKILL_DIR}/gate.py" results.json --name dip_uptrend --variants 12 --approve   # records ADOPT
   ```
6. **ADOPT is only permission to paper-trade.** Real money needs 30+ paper or tiny-size trades via
   `/trader-learn` that agree with the backtest.
7. **REJECT means stop.** Do not loosen the thresholds to make something pass.

## Rules for Claude
- Never report a best-looking row as "the strategy works". Report the gate verdict and the variant count.
- Say what the data cannot show (one market regime, modelled options, no skew).
- Prefer removing a rule over adding one. Filters that did not help in earlier tests (weekly %R and MACD) stay out.
- "Always profitable" does not exist. A passing gate means "no evidence of failure so far", nothing more.
