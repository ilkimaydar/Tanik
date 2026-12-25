"""Puts running numbers in the place of the compositions, in an order drawn anew at every run and written down nowhere that goes out: with the composition a row would tell which report the model contradicts.
Usage: hide_names.py IN_FOLDER OUT_FOLDER KEY_FILE      (KEY_FILE stays here)"""
import csv, os, random, sys
A, B, KEY = sys.argv[1:4]; os.makedirs(B, exist_ok=True); T = {f: list(csv.reader(open(f"{A}/{f}", newline=""))) for f in sorted(os.listdir(A)) if f.endswith(".csv") and f != "package_shares.csv"}
at = {f: [i for i, h in enumerate(t[0]) if h in ("alloy", "other alloy")] for f, t in T.items()}; names = sorted({r[i] for f, t in T.items() for r in t[1:] for i in at[f]}); random.SystemRandom().shuffle(names); number = {a: n for n, a in enumerate(names, 1)}
for f, t in T.items():
    rows = [[number[v] if i in at[f] else v for i, v in enumerate(r)] for r in t[1:]]; first = min(at[f])
    if len(at[f]) == 2: rows = [r[:first] + sorted(r[first:first + 2]) + r[first + 2:] for r in rows]
    rows.sort(key=lambda r: [x if isinstance(x, int) else 0 for x in r]); order = {}
    rows.sort(key=lambda r: [order.setdefault((i, r[i]), len(order)) for i in range(first)])
    with open(f"{B}/{f}", "w", newline="") as g: w = csv.writer(g, lineterminator="\n"); w.writerow(t[0]); w.writerows(rows)
with open(KEY, "w", newline="") as g: w = csv.writer(g); w.writerow(["number", "alloy"]); w.writerows([[n, a] for a, n in number.items()])
print(len(names), "alloys,", len(T), "tables")
