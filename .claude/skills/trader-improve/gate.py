#!/usr/bin/env python3
"""Strict acceptance gate for a strategy's per-trade results (in R, after costs)."""
import argparse, json, math, os, statistics as st, datetime

ap = argparse.ArgumentParser()
ap.add_argument("results"); ap.add_argument("--name", default="strategy")
ap.add_argument("--variants", type=int, default=1, help="how many variants/filters you tried to get here")
ap.add_argument("--min-trades", type=int, default=100); ap.add_argument("--min-avg-r", type=float, default=0.05)
ap.add_argument("--min-pf", type=float, default=1.2); ap.add_argument("--max-dd", type=float, default=15.0)
ap.add_argument("--approve", action="store_true"); ap.add_argument("--store", default="trader/strategies.json")
a = ap.parse_args()
rows = sorted(json.load(open(a.results)), key=lambda x: x["date"]); r = [x["r"] for x in rows]; n = len(r)
reasons = []
if n < a.min_trades: reasons.append("only %d trades (need %d)" % (n, a.min_trades))
mean = sum(r) / n if n else 0.0
sd = st.pstdev(r) if n > 1 else 0.0
t = mean / (sd / math.sqrt(n)) if sd > 0 else 0.0
need_t = st.NormalDist().inv_cdf(1 - 0.025 / max(a.variants, 1))
wins = sum(x for x in r if x > 0); loss = -sum(x for x in r if x <= 0)
pf = wins / loss if loss > 0 else float("inf")
h1, h2 = r[: n // 2], r[n // 2:]
m1 = sum(h1) / len(h1) if h1 else 0.0; m2 = sum(h2) / len(h2) if h2 else 0.0
eq = peak = 1.0; dd = 0.0
for x in r: eq *= 1 + 0.01 * x; peak = max(peak, eq); dd = min(dd, eq / peak - 1)
dd *= 100
if mean < a.min_avg_r: reasons.append("average %.3fR is below %.2fR" % (mean, a.min_avg_r))
if pf < a.min_pf: reasons.append("profit factor %.2f is below %.2f" % (pf, a.min_pf))
if m1 <= 0 or m2 <= 0: reasons.append("not positive in both halves (%.3fR / %.3fR)" % (m1, m2))
if t < need_t: reasons.append("t-stat %.2f is below %.2f needed after %d variants" % (t, need_t, a.variants))
if -dd > a.max_dd: reasons.append("max drawdown %.1f%% is worse than -%.0f%%" % (dd, a.max_dd))
print("%s: %d trades | avg %.3fR | PF %.2f | halves %.3fR / %.3fR | t %.2f (need %.2f) | max DD %.1f%%" % (
    a.name, n, mean, pf, m1, m2, t, need_t, dd))
if reasons:
    print("REJECT"); [print(" -", x) for x in reasons]; raise SystemExit(1)
print("ADOPT for paper trading only. Real money needs 30+ live/paper trades that agree with this.")
if a.approve:
    os.makedirs(os.path.dirname(a.store) or ".", exist_ok=True)
    try: s = json.load(open(a.store))
    except Exception: s = {}
    s[a.name] = dict(approved=str(datetime.date.today()), trades=n, avg_r=round(mean, 4), pf=round(pf, 2), variants=a.variants, stage="paper")
    json.dump(s, open(a.store, "w"), indent=1); print("recorded in", a.store)
