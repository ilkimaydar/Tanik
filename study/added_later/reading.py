"""Analysis F of plans/PLAN_SOURCES_AND_CHECKS.md: the raw answers of collection B, its published table and Borg (read by people) on the same paper and alloy.
The readers are those of the study (new/package/second_paper), unchanged. DATA_FOLDER holds B.csv, B_table.csv and M.csv as second_paper/sources.py fetches them; OUT_FOLDER must exist.
Usage, inside study/: python3 -I -B added_later/reading.py . DATA_FOLDER OUT_FOLDER"""
import csv, hashlib, os, sys
sys.path.insert(0, sys.argv[1])
import numpy as np
from second_paper import alloys, reports, sources
D, OUT = sys.argv[2], sys.argv[3]
WANT = {"B": "ecdd92734f0ca3f5dee23723ec906cc15e8b87a0e765c0eb45d73dfd60878cbb", "B_table": "f310b439aebe7d801a23bda7231d89dd84d98630f06cea8cb60a1bca91bf0a22", "M": "c5504d93fd324d1be26cf814d0694ee9ee95578d68a0b38aba6813b939fa2c5d"}
for k, v in WANT.items():
    assert hashlib.sha256(open(os.path.join(D, k + ".csv"), "rb").read()).hexdigest() == v, k
count, count_t, reading = {}, {}, {}
raw = reports.clean(sources.read_b(os.path.join(D, "B.csv"), reading), count)
people = reports.clean(sources.READERS["M"](os.path.join(D, "M.csv")), count)
table = reports.clean(sources.read_b_table(os.path.join(D, "B_table.csv")), count_t)
used = dict(B=count["B", "used"], M=count["M", "used"], table=count_t["B", "used"])
assert used == dict(B=10120, M=1402, table=10353), used                     # as in compiled/result.json of the study
print("lines used, equal to the study's compiled/result.json:", used)
def units(entries):
    r = reports.Reports(reports.table(entries)); q = r.share("four")[entries[0]["reader"]]
    return {(r.alloys[a], r.papers[p]): q[u] for u, (a, p) in enumerate(zip(r.a, r.p))}
U = {"raw": units(raw), "table": units(table), "people": units(people)}
half = {}
for k in {e["alloy"] for e in raw + table + people}:
    half[alloys.name(k)] = 1 if alloys.first_half(k) else 2
rng = np.random.default_rng(20270101)
same = lambda x, y: float(np.abs(x - y).max() < 1e-9)
def beyond(X, Y):
    b = 0.25; both = ((X - b) * (Y - b)).sum(1); size = (((X - b) ** 2).sum(1) + ((Y - b) ** 2).sum(1)) / 2
    return both.mean() / size.mean()
def boot(papers, *cols, n=5000):
    """95 percent interval of the means of the columns, papers drawn with replacement"""
    names, inv = np.unique(papers, return_inverse=True); size = np.bincount(inv); sums = np.stack([np.bincount(inv, c) for c in cols])
    got = np.empty((n, len(cols)))
    for i in range(n):
        m = np.bincount(rng.integers(0, len(names), len(names)), minlength=len(names)); got[i] = sums @ m / (size @ m)
    return np.percentile(got, [2.5, 97.5], 0)
rows = []
for where, keep in (("all alloys", lambda a: True), ("test half", lambda a: half[a] == 2)):
    three = sorted(k for k in U["raw"] if k in U["table"] and k in U["people"] and keep(k[0]))
    x = np.array([same(U["raw"][k], U["people"][k]) for k in three]); y = np.array([same(U["table"][k], U["people"][k]) for k in three])
    p = np.array([k[1] for k in three])
    lo, hi = boot(p, x, y, x - y)
    for n, (name, v) in enumerate((("raw answers with people", x.mean()), ("published table with people", y.mean()), ("raw minus table, against people", (x - y).mean()))):
        rows.append([where, name, len(three), len({k[0] for k in three}), len(set(p)), repr(round(100 * float(v), 9)), repr(round(100 * float(lo[n]), 9)), repr(round(100 * float(hi[n]), 9))])
    for name, a_, b_ in (("beyond chance: raw answers with people", "raw", "people"), ("beyond chance: published table with people", "table", "people")):
        rows.append([where, name, len(three), len({k[0] for k in three}), len(set(p)), repr(round(100 * float(beyond(np.stack([U[a_][k] for k in three]), np.stack([U[b_][k] for k in three]))), 9)), "", ""])
    two = sorted(k for k in U["raw"] if k in U["table"] and keep(k[0]))
    z = np.array([same(U["raw"][k], U["table"][k]) for k in two]); p2 = np.array([k[1] for k in two]); lo, hi = boot(p2, z)
    rows.append([where, "raw answers with published table", len(two), len({k[0] for k in two}), len(set(p2)), repr(round(100 * float(z.mean()), 9)), repr(round(100 * float(lo[0]), 9)), repr(round(100 * float(hi[0]), 9))])
    for name, k1, k2 in (("only the raw answers hold", "raw", "table"), ("only the published table holds", "table", "raw")):
        only = [k for k in U[k1] if k not in U[k2] and keep(k[0])]
        rows.append([where, name, len(only), len({k[0] for k in only}), len({k[1] for k in only}), repr(round(100 * len(only) / len([k for k in U[k1] if keep(k[0])]), 9)), "", ""])
with open(os.path.join(OUT, "reading_forms.csv"), "w", newline="") as f:
    w = csv.writer(f); w.writerow(["where", "compared", "reports", "alloys", "papers", "percent", "low", "high"]); w.writerows(rows)
for r in rows: print(r)
