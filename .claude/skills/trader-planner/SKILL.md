---
name: trader-planner
description: >-
  Self-planner for the trading day. Builds today's plan from your journal and approved strategies: the risk
  budget (per-trade and daily loss limits), the maximum number of trades, which strategies are allowed, and a
  checklist. The default answer is NO TRADE unless an approved strategy has a signal, the daily limit is not
  hit, and you are not on a losing streak. Use when the user says "plan my day", "what should I trade",
  "pre-market plan", "next trade", "can I trade today", "daily plan", "weekly review", or before any scan.
argument-hint: "[--capital N]"
---

# trader-planner

```bash
python3 "${CLAUDE_SKILL_DIR}/plan.py" --capital 200000
```

Reads `trader/journal.json` (from `/trader-learn`) and `trader/strategies.json` (from `/trader-improve`).

## Daily routine
1. **Run the planner.** If it says NO TRADE, stop. Not trading is a position.
2. **Scan only for approved strategies** (`/trader-scanner` for US stocks, `nse_scan.py`, `nse_best.py`,
   `nse_intraday.py` for NSE). A scan that matches no approved strategy gives no trade.
3. **Check real prices and lot cost** from NSE's files before sizing. If one lot risks more than the per-trade
   limit, skip the trade; do not shrink the stop to fit.
4. **Write the exit before the entry:** stop, target, and the time you will exit. Log it with `/trader-learn`.
5. **After the close,** log the result. On Fridays run `journal.py stats` and review.

## Rules for Claude
- Default to "no trade". Say it plainly and early.
- Never suggest adding to a losing position, widening a stop, or trading to win back a loss.
- Show costs per lot in rupees. Show the worst case in rupees.
- Be honest that "profitable every day" does not exist; plan for losing days and keep them small.
