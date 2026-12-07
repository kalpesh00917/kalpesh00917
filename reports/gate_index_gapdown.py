#!/usr/bin/env python3
"""Per-trade results (in R, after costs) for: uptrend + gap-down open > 0.5%, buy next open, stop 1.5 ATR, exit day 5.
Writes JSON files for /trader-improve gate.py.   Usage: gate_index_gapdown.py IDX_CACHE.json OUT_PREFIX COST_PCT"""
import json, sys

def ema(x, n):
    k = 2 / (n + 1); o = [x[0]]
    for v in x[1:]: o.append(o[-1] + k * (v - o[-1]))
    return o

rows = json.load(open(sys.argv[1])); pre = sys.argv[2]; cost = float(sys.argv[3]) / 100
d = [r[0] for r in rows]; O = [r[1] for r in rows]; H = [r[2] for r in rows]; L = [r[3] for r in rows]; C = [r[4] for r in rows]
n = len(C); e20, e50, e200 = ema(C, 20), ema(C, 50), ema(C, 200)
tr = [0] + [max(H[i] - L[i], abs(H[i] - C[i - 1]), abs(L[i] - C[i - 1])) for i in range(1, n)]
allt, nono, busy = [], [], -1
for i in range(260, n - 6):
    if not (C[i] > e200[i] and e20[i] > e50[i] and O[i] < C[i - 1] * 0.995): continue
    entry = O[i + 1]; atr = sum(tr[i - 13:i + 1]) / 14; stop = entry - 1.5 * atr; exit_ = None
    for h in range(1, 6):                       # day i+1 is the entry day; stop is checked first
        if L[i + h] <= stop: exit_ = stop; break
    if exit_ is None: exit_ = C[i + 5]
    r = (exit_ - entry - cost * entry) / (1.5 * atr)
    allt.append({"date": d[i], "r": round(r, 4)})
    if i + 1 > busy: nono.append({"date": d[i], "r": round(r, 4)}); busy = i + 5
json.dump(allt, open(pre + "_all.json", "w")); json.dump(nono, open(pre + "_nonoverlap.json", "w"))
print("%s: all signals %d, non-overlapping trades %d, cost %.2f%% per round trip" % (pre, len(allt), len(nono), cost * 100))
