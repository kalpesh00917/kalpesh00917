#!/usr/bin/env python3
"""Daily trading plan with hard risk limits. Reads trader/journal.json and trader/strategies.json."""
import argparse, json, datetime, os, sys
sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "trader-learn"))
from journal import load, pnl

ap = argparse.ArgumentParser(); ap.add_argument("--capital", type=float, required=True)
ap.add_argument("--risk-pct", type=float, default=1.0); ap.add_argument("--daily-pct", type=float, default=3.0)
ap.add_argument("--max-trades", type=int, default=3); ap.add_argument("--streak", type=int, default=3)
a = ap.parse_args()
today = str(datetime.date.today()); t = load()
try: strat = json.load(open("trader/strategies.json"))
except Exception: strat = {}
per = a.capital * a.risk_pct / 100; day_cap = a.capital * a.daily_pct / 100
todays = [x for x in t if x["date"] == today]; lost = -sum(pnl(x) for x in todays if pnl(x) < 0)
net = sum(pnl(x) for x in todays)
last = [pnl(x) for x in sorted(t, key=lambda x: x["date"])][-a.streak:]
print("Plan for %s | capital %.0f" % (today, a.capital))
print("  max loss per trade : %.0f (%.1f%%)" % (per, a.risk_pct))
print("  max loss for the day: %.0f (%.1f%%)  | today so far: %+.0f over %d trades" % (day_cap, a.daily_pct, net, len(todays)))
stop = []
if net <= -day_cap: stop.append("daily loss limit reached")
if len(todays) >= a.max_trades: stop.append("already made %d trades today" % len(todays))
if len(last) == a.streak and all(x < 0 for x in last): stop.append("%d losses in a row: stop for the day and review" % a.streak)
if not strat: stop.append("no approved strategy yet (run /trader-improve; only ADOPT results count)")
if stop:
    print("\nNO TRADE:"); [print(" -", s) for s in stop]; raise SystemExit(0)
print("\nAllowed strategies (paper stage means tiny size only):")
for k, v in strat.items(): print("  %-24s stage=%-6s avg %.3fR PF %.2f from %d trades" % (k, v["stage"], v["avg_r"], v["pf"], v["trades"]))
print("\nChecklist: scan -> real option price and lot cost -> risk within %.0f -> write stop, target, exit time -> log the trade." % per)
print("If nothing matches an approved strategy: NO TRADE.")
