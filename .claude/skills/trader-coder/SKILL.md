---
name: trader-coder
description: >-
  Self-coder for trading tools. Writes, fixes and extends the scanners and backtests in this repo safely:
  reuse the existing scripts, avoid look-ahead bias, include costs, test before trusting, and commit to the
  working branch. Never writes code that places orders. Use when the user says "write a scanner", "code this
  strategy", "backtest this", "fix the scan", "add an indicator", "automate this", or "make a tool".
argument-hint: "[what to build]"
---

# trader-coder

## Where things are
- Scanners: `nse_scan.py`, `nse_best.py`, `nse_intraday.py`, `nse_wr_macd.py`, `.claude/skills/trader-scanner/`
- Backtests and reports: `reports/` (scripts and `.md` reports)
- NSE official lists and files: `data/nse_fno_lots.json`; daily files on `nsearchives.nseindia.com` (public downloads only)
- Skills: `.claude/skills/trader-*` (learn, improve, planner, coder)

## Rules for every script
1. **No orders, ever.** Tools read data and print results. Placing trades stays with the user in their broker app.
2. **No look-ahead.** A signal on day D uses data up to the close of D; the entry is the next open (or the same close only if the user trades near the close, and say so).
3. **Costs in.** Include brokerage, taxes, slippage and bid-ask spread assumptions; state them.
4. **Split the data.** Report each half separately, and the number of variants tried (feeds `/trader-improve`).
5. **Check the data is current.** Yahoo can lag by a day; compare dates against NSE's end-of-day file and say which was used.
6. **Respect rate limits.** Add pauses, cache downloads, never hammer NSE or Yahoo; use only public download files from NSE.
7. **Test before trusting.** Run on a small known case, print counts, and sanity-check one result by hand.
8. **Commit and push** to the session's working branch with a clear message. Keep the script and a short report together.
9. **Say what is not covered** (modelled options, one market regime, missing symbols).

## Output
Finish with: what was built, one example run, the honest limits, and the next test that would prove or kill the idea.
