#!/usr/bin/env python3
"""Trade journal and honest statistics. Data file: trader/journal.json (override with JOURNAL env var)."""
import argparse, json, os, datetime, math

PATH = os.environ.get("JOURNAL", "trader/journal.json")


def load():
    try:
        return json.load(open(PATH))
    except Exception:
        return []


def save(t):
    os.makedirs(os.path.dirname(PATH) or ".", exist_ok=True)
    json.dump(t, open(PATH, "w"), indent=1)


def pnl(t):
    sign = 1 if t["side"] == "long" else -1
    return sign * (t["exit"] - t["entry"]) * t["qty"] - t.get("costs", 0.0)


def stats(rows):
    if not rows:
        return None
    p = [pnl(t) for t in rows]; r = [x / t["risk"] for x, t in zip(p, rows) if t.get("risk")]
    wins = [x for x in p if x > 0]; loss = [x for x in p if x <= 0]
    pf = sum(wins) / -sum(loss) if loss and sum(loss) < 0 else float("inf")
    eq = peak = 1.0; dd = 0.0
    for x in r:
        eq *= 1 + 0.01 * x; peak = max(peak, eq); dd = min(dd, eq / peak - 1)
    return dict(n=len(rows), win=100 * len(wins) / len(rows), total=sum(p), avg=sum(p) / len(p),
                avg_r=(sum(r) / len(r)) if r else float("nan"), pf=pf, dd=100 * dd)


def main():
    ap = argparse.ArgumentParser(); sub = ap.add_subparsers(dest="cmd", required=True)
    a = sub.add_parser("add")
    a.add_argument("--symbol", required=True); a.add_argument("--strategy", default="manual")
    a.add_argument("--instrument", default="stock"); a.add_argument("--side", choices=["long", "short"], default="long")
    a.add_argument("--entry", type=float, required=True); a.add_argument("--exit", type=float, required=True)
    a.add_argument("--qty", type=float, required=True); a.add_argument("--risk", type=float, default=0.0)
    a.add_argument("--costs", type=float, default=0.0); a.add_argument("--notes", default="")
    a.add_argument("--date", default=str(datetime.date.today()))
    sub.add_parser("list"); sub.add_parser("stats")
    x = ap.parse_args(); t = load()
    if x.cmd == "add":
        t.append({k: v for k, v in vars(x).items() if k != "cmd"}); save(t)
        print("saved. trade result: %+.2f" % pnl(t[-1])); return
    if not t:
        print("journal is empty"); return
    if x.cmd == "list":
        for i, r in enumerate(t, 1):
            print("%3d %s %-12s %-14s %-6s %-6s entry %.2f exit %.2f qty %g  result %+.2f  %s" % (
                i, r["date"], r["symbol"], r["strategy"], r["instrument"], r["side"], r["entry"], r["exit"], r["qty"], pnl(r), r.get("notes", "")))
        return
    print("%-22s %4s %6s %10s %8s %6s %8s" % ("strategy", "N", "WIN%", "TOTAL", "AVG R", "PF", "MAXDD%"))
    for s in ["ALL"] + sorted({r["strategy"] for r in t}):
        k = stats(t if s == "ALL" else [r for r in t if r["strategy"] == s])
        note = "  <- too few trades to judge (need 30+)" if k["n"] < 30 else ""
        print("%-22s %4d %6.1f %10.0f %8.2f %6.2f %8.1f%s" % (s, k["n"], k["win"], k["total"], k["avg_r"], k["pf"], k["dd"], note))


if __name__ == "__main__":
    main()
