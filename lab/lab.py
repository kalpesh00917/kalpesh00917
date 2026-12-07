#!/usr/bin/env python3
"""Trading lab: self-learning strategy research with strict honesty gates. PAPER ONLY, never places orders.

  python3 lab/lab.py learn     # invent rule combinations, pick on old data, test once on unseen newer data
  python3 lab/lab.py plan      # tomorrow's plan from promoted rules, or NO TRADE
  python3 lab/lab.py update    # fill in results of past paper trades
  python3 lab/lab.py review    # live paper record; demotes a rule that stops working

Nothing here guarantees profit. The point is to stop trading ideas that only looked good by luck.
"""
import csv, datetime, itertools, json, math, os, statistics as st, sys, time, urllib.request, urllib.parse

HERE = os.path.dirname(os.path.abspath(__file__)); DATA = HERE + "/data"; os.makedirs(DATA, exist_ok=True)
UA = "Mozilla/5.0 (compatible; trading-lab/1.0)"
INDEX = {"SENSEX": "^BSESN", "NIFTY": "^NSEI"}
COST = 0.05          # % round-trip cost assumed per trade (index-like instrument)
HOLDS = (3, 5, 10)
WARM = 260


def load(sym, refresh=False):
    f = "%s/%s.json" % (DATA, sym.strip("^"))
    if os.path.exists(f) and not refresh and time.time() - os.path.getmtime(f) < 12 * 3600:
        return json.load(open(f))
    url = "https://query2.finance.yahoo.com/v8/finance/chart/%s?range=15y&interval=1d" % urllib.parse.quote(sym)
    r = json.load(urllib.request.urlopen(urllib.request.Request(url, headers={"User-Agent": UA}), timeout=30))["chart"]["result"][0]
    q = r["indicators"]["quote"][0]; ist = datetime.timezone(datetime.timedelta(hours=5.5))
    rows = [(str(datetime.datetime.fromtimestamp(t, ist).date()), o, h, l, c)
            for t, o, h, l, c in zip(r["timestamp"], q["open"], q["high"], q["low"], q["close"]) if None not in (o, h, l, c)]
    json.dump(rows, open(f, "w")); return rows


def ema(v, n):
    k = 2 / (n + 1); o = [v[0]]
    for x in v[1:]: o.append(o[-1] + k * (x - o[-1]))
    return o


class X: pass


def indicators(rows):
    x = X(); x.d = [r[0] for r in rows]; x.O = [r[1] for r in rows]; x.H = [r[2] for r in rows]
    x.L = [r[3] for r in rows]; x.C = [r[4] for r in rows]; n = len(x.C); C = x.C
    x.n = n; x.e20, x.e50, x.e200 = ema(C, 20), ema(C, 50), ema(C, 200)
    x.rsi2 = [50.0] * n; g = l = 0.0
    for i in range(1, n):
        d = C[i] - C[i - 1]; u, dn = max(d, 0), max(-d, 0)
        if i <= 2: g += u / 2; l += dn / 2
        else: g = (g + u) / 2; l = (l + dn) / 2
        if i >= 2: x.rsi2[i] = 100 if l == 0 else 100 - 100 / (1 + g / l)
    lr = [0] + [math.log(C[i] / C[i - 1]) for i in range(1, n)]
    x.hv = [0.0] * n; x.bbl = [0.0] * n; x.hh = [0.0] * n; x.ibs = [0.5] * n; x.ret5 = [0.0] * n
    for i in range(21, n):
        x.hv[i] = math.sqrt(sum(v * v for v in lr[i - 19:i + 1]) / 20 * 252)
        m = sum(C[i - 19:i + 1]) / 20; sd = (sum((v - m) ** 2 for v in C[i - 19:i + 1]) / 20) ** .5
        x.bbl[i] = m - 2 * sd; x.hh[i] = max(x.H[i - 20:i])
        x.ibs[i] = (C[i] - x.L[i]) / (x.H[i] - x.L[i]) if x.H[i] > x.L[i] else .5
        if i >= 5: x.ret5[i] = (C[i] / C[i - 5] - 1) * 100
    x.hvmed = [0.0] * n
    for i in range(260, n): x.hvmed[i] = st.median(x.hv[i - 250:i])
    return x


BLOCKS = {   # every block uses only information known at the close of day i
    "uptrend": lambda x, i: x.C[i] > x.e200[i] and x.e20[i] > x.e50[i],
    "above200": lambda x, i: x.C[i] > x.e200[i],
    "rsi2<5": lambda x, i: x.rsi2[i] < 5, "rsi2<10": lambda x, i: x.rsi2[i] < 10, "rsi2<20": lambda x, i: x.rsi2[i] < 20,
    "3down": lambda x, i: x.C[i] < x.C[i - 1] < x.C[i - 2] < x.C[i - 3],
    "5d<-2%": lambda x, i: x.ret5[i] < -2, "5d<-3.5%": lambda x, i: x.ret5[i] < -3.5,
    "gapdown>0.5%": lambda x, i: x.O[i] < x.C[i - 1] * 0.995,
    "below_BB": lambda x, i: x.C[i] < x.bbl[i], "weak_close": lambda x, i: x.ibs[i] < 0.25,
    "breakout20": lambda x, i: x.C[i] > x.hh[i], "vol_high": lambda x, i: x.hv[i] > x.hvmed[i],
    "vol_low": lambda x, i: x.hv[i] < x.hvmed[i],
}


def sigs(x): return {b: [i >= WARM and f(x, i) for i in range(x.n)] for b, f in BLOCKS.items()}
def rets(x, h): return [(x.C[i + h] / x.O[i + 1] - 1) * 100 - COST if i + h < x.n and i + 1 < x.n else None for i in range(x.n)]


def stats(v):
    if len(v) < 2: return dict(n=len(v), mean=0.0, t=0.0, win=0.0)
    m = sum(v) / len(v); sd = st.pstdev(v) or 1e-9
    return dict(n=len(v), mean=m, t=m / (sd / math.sqrt(len(v))), win=100 * sum(1 for a in v if a > 0) / len(v))


def pick(sg, rt, combo, lo, hi, d, dlo, dhi, h):
    """Trade returns for a rule, ONE position at a time (a new signal is ignored while a trade is open)."""
    out, free = [], 0
    for i in range(lo, hi):
        if i >= free and rt[i] is not None and dlo <= d[i] < dhi and all(sg[b][i] for b in combo):
            out.append(rt[i]); free = i + h
    return out


def learn():
    data = {k: indicators(load(v)) for k, v in INDEX.items()}
    S = {k: sigs(x) for k, x in data.items()}; R = {k: {h: rets(x, h) for h in HOLDS} for k, x in data.items()}
    sx = data["SENSEX"]; cut = WARM + int(0.6 * (sx.n - WARM - 11)); cutd = sx.d[cut]
    print("LEARN: choose rules on SENSEX data before %s; test ONCE on SENSEX and NIFTY data after it.\n" % cutd)
    names = list(BLOCKS); cands = []
    for k in (1, 2, 3):
        for combo in itertools.combinations(names, k):
            for h in HOLDS:
                v = pick(S["SENSEX"], R["SENSEX"][h], combo, WARM, sx.n, sx.d, "0000", cutd, h)
                s = stats(v)
                if s["n"] >= 40 and s["mean"] > 0: cands.append((s["t"], combo, h, s))
    print("rules tried:", sum(1 for _ in itertools.chain(*[itertools.combinations(names, k) for k in (1, 2, 3)])) * len(HOLDS),
          "| with 40+ training trades and positive average:", len(cands))
    cands.sort(key=lambda c: -c[0]); top = cands[:20]
    out, promoted = [], []
    print("\n%-44s %4s | TRAIN n/win/avg/t        | HOLDOUT Sensex n/win/avg/t | Nifty n/win/avg/t | beats hold? | verdict" % ("rule", "hold"))
    for t, combo, h, s in top:
        row = dict(blocks=list(combo), h=h, train=s)
        for k in INDEX:
            x = data[k]; v = pick(S[k], R[k][h], combo, WARM, x.n, x.d, cutd, "9999", h)
            base = pick(S[k], R[k][h], ("above200",), WARM, x.n, x.d, cutd, "9999", h)
            row[k] = stats(v); row[k]["base"] = stats(base)["mean"]
        a, b = row["SENSEX"], row["NIFTY"]
        pooled_t = (a["mean"] * a["n"] + b["mean"] * b["n"]) / max(a["n"] + b["n"], 1) / (
            max(st.pstdev([0.0, 1.0]), 1e-9)) if False else None
        ok = (a["n"] >= 20 and b["n"] >= 20 and a["mean"] > 0 and b["mean"] > 0 and a["t"] >= 2.8 and b["t"] >= 2.0
              and a["mean"] > a["base"] and b["mean"] > b["base"])
        beats = a["mean"] > a["base"] and b["mean"] > b["base"]
        row["promoted"] = ok; out.append(row)
        if ok: promoted.append(dict(blocks=list(combo), h=h, holdout=dict(SENSEX=a, NIFTY=b), learned=str(datetime.date.today())))
        print("%-44s %4d | %3d %4.0f%% %+5.2f%% %4.1f | %3d %4.0f%% %+5.2f%% %5.1f | %3d %4.0f%% %+5.2f%% %5.1f | %-11s | %s" % (
            "+".join(combo), h, s["n"], s["win"], s["mean"], s["t"], a["n"], a["win"], a["mean"], a["t"], b["n"], b["win"], b["mean"], b["t"],
            "yes" if beats else "no", "PROMOTED" if ok else "rejected"))
    json.dump(promoted, open(HERE + "/promoted.json", "w"), indent=1); json.dump(out, open(HERE + "/last_learn.json", "w"), indent=1)
    print("\nPROMOTED rules: %d  (strict gate: positive and better than just holding on BOTH indexes, one position at a time, Sensex t>=2.8 (corrects for 20 tests), Nifty t>=2.0, 20+ trades each)" % len(promoted))
    if not promoted: print("Nothing survived the unseen-data test. The system will say NO TRADE. That is the honest result.")


def plan(refresh=True):
    prom = json.load(open(HERE + "/promoted.json")) if os.path.exists(HERE + "/promoted.json") else []
    data = {k: indicators(load(v, refresh)) for k, v in INDEX.items()}
    print("PLAN (paper only). Latest data:", ", ".join("%s %s" % (k, x.d[-1]) for k, x in data.items()))
    fired = []
    for p in prom:
        for k, x in data.items():
            i = x.n - 1
            if all(BLOCKS[b](x, i) for b in p["blocks"]): fired.append((k, p, x))
    if not fired:
        print("NO TRADE: no promoted rule fires today." if prom else "NO TRADE: no rule has passed the unseen-data test yet."); return
    jf = HERE + "/journal.csv"; new = not os.path.exists(jf); w = csv.writer(open(jf, "a", newline=""))
    if new: w.writerow(["signal_date", "index", "rule", "hold_days", "entry_open", "exit_close", "return_pct"])
    for k, p, x in fired:
        rule = "+".join(p["blocks"])
        print("PAPER TRADE: buy %s at the next open, sell at the close of day %d. Rule: %s. Cost of ~0.05%% assumed." % (k, p["h"], rule))
        w.writerow([x.d[-1], k, rule, p["h"], "", "", ""])


def update():
    jf = HERE + "/journal.csv"
    if not os.path.exists(jf): print("journal is empty"); return
    rows = list(csv.reader(open(jf))); hdr, body = rows[0], rows[1:]
    data = {k: indicators(load(v, True)) for k, v in INDEX.items()}
    for r in body:
        if r[6]: continue
        x = data[r[1]]; h = int(r[3])
        if r[0] not in x.d: continue
        i = x.d.index(r[0])
        if i + h < x.n:
            r[4] = x.O[i + 1]; r[5] = x.C[i + h]; r[6] = round((x.C[i + h] / x.O[i + 1] - 1) * 100 - COST, 3)
    csv.writer(open(jf, "w", newline="")).writerows([hdr] + body); print("journal updated")


def review():
    jf = HERE + "/journal.csv"
    if not os.path.exists(jf): print("No paper trades yet."); return
    body = [r for r in list(csv.reader(open(jf)))[1:] if r[6]]; by = {}
    for r in body: by.setdefault(r[2] + " h%s" % r[3], []).append(float(r[6]))
    prom = json.load(open(HERE + "/promoted.json")) if os.path.exists(HERE + "/promoted.json") else []
    for k, v in by.items():
        s = stats(v); flag = ""
        if s["n"] >= 10 and s["mean"] < 0:
            flag = " -> DEMOTED (average below zero after 10+ paper trades)"
            prom = [p for p in prom if "+".join(p["blocks"]) + " h%d" % p["h"] != k]
        print("%-50s trades %3d  win %4.0f%%  avg %+5.2f%%%s" % (k, s["n"], s["win"], s["mean"], flag))
    json.dump(prom, open(HERE + "/promoted.json", "w"), indent=1)


if __name__ == "__main__":
    {"learn": learn, "plan": plan, "update": update, "review": review}.get(sys.argv[1] if len(sys.argv) > 1 else "", lambda: print(__doc__))()
