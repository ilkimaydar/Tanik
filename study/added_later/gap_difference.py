"""gap_difference.py: is the gap of the model larger than the gap of a simpler source? Looked at afterwards, no test of the plan.
Uses the programs of the study (this folder) as they are; only the way the uncertainty is put together is new: both gaps judge the same reports, so their
influence values are subtracted alloy by alloy before the variance over pairs of alloys that share a paper is taken. Writes results/later/gap_difference.csv.
The single gaps are printed beside the stored ones as a check."""
import csv, json, os, sys
H = os.path.dirname(os.path.abspath(__file__)); G = os.path.join(H, ".."); OUT = os.path.abspath(os.path.join(H, "..", "results", "later", "gap_difference.csv"))
sys.path[:0] = [os.path.join(G, "run"), G]; os.chdir(G)
import numpy as np
import common
from second_paper import agree
winner = json.load(open("predictions/chosen.json"))["winner"]
P = next(os.path.join("predictions", f) for f in sorted(os.listdir("predictions")) if f.startswith("predictions") and f.endswith(".csv"))
RIVALS = {"nearest alloys": "nearest alloys", "best published rule": "Omega and size"}
real = agree.standard_error
rows = []
for where, halves, stem in (("test half, raw answers", (2,), "reports"), ("test half, published table", (2,), "table"), ("all alloys, raw answers", (1, 2), "reports"), ("all alloys, published table", (1, 2), "table")):
    r = common.load("compiled", halves, "SEAL.txt", stem); place = {k: n for n, k in enumerate(r.alloys)}
    shares, part = {}, {}
    for kind, name, alloy, p, *v in list(csv.reader(open(P, newline="")))[1:]:
        if kind == "four" and alloy in place:
            shares.setdefault(name, np.full((len(r.alloys), 4), np.nan))[place[alloy]] = [float(x or 0) for x in v]; part[place[alloy]] = p
    s = np.full((len(r.alloys), 4), np.nan)
    for x, p in part.items(): s[x] = shares[winner[str(int(p.split()[1]) % 5)]][x]
    shares["the model"] = s
    def named(n):
        g = np.full(shares[n].shape, np.nan); ok = ~np.isnan(shares[n][:, 0]); g[ok] = np.eye(4)[shares[n][ok].argmax(1)]; return g
    q = r.share("four"); free = r.pairs(); m = ~np.isnan(s[r.a[free[1]], 0]); free = tuple(x[m] for x in free)
    read = agree.Reading(q, r.p); q["S"] = agree.alike(q)
    def parts(n, h):
        """Value, influence of each alloy and the table of alloys that share a paper, for one source at one set of reading shares."""
        got = []
        agree.standard_error = lambda e, near: (got.append((np.array(e), near)), real(e, near))[1]
        keepf = agree.with_reading; agree.with_reading = lambda f, reading, repair=True: f(h)
        try: value, se, more = agree.confirmed(r, q, free, read, named(n), "AB", q["S"])
        finally: agree.with_reading = keepf; agree.standard_error = real
        return value, got[-1][0], got[-1][1], more
    base = {n: parts(n, read.shares()) for n in ("the model", *RIVALS.values())}
    moved = [{n: parts(n, h)[0] for n in base} for h in read.moves]
    for n in base:                                                                    # check: the same way of putting the uncertainty together gives the stored interval of each single source
        half = 2 * float(np.hypot(real(base[n][1], base[n][2]), np.sqrt(sum((x[n] - base[n][0]) ** 2 for x in moved)))); e = agree.confirmed(r, q, free, read, named(n), "AB", q["S"])
        assert abs(half - e["half"]) < 1e-12 and abs(base[n][0] - e["value"]) < 1e-12, (n, half, e["half"])
        checked = globals().get("checked", 0) + 1
    for label, n in RIVALS.items():
        a, b = base["the model"], base[n]
        assert (a[2] == b[2]).all() and a[3]["alloys"] == b[3]["alloys"]
        d = a[0] - b[0]; se = real(a[1] - b[1], a[2]); rd = float(np.sqrt(sum((x["the model"] - x[n] - d) ** 2 for x in moved)))
        half = 2 * float(np.hypot(se, rd))
        rows.append([where, label, a[3]["alloys"], a[3]["reports"]] + [repr(round(100 * x, 9)) for x in (a[0], b[0], d, d - half, d + half)])
        print(*rows[-1], flush=True)
with open(OUT, "w", newline="") as f:
    w = csv.writer(f); w.writerow(["where", "rival", "alloys", "reports", "gap of the model", "gap of the rival", "difference", "low", "high"]); w.writerows(rows)
print(checked, "single gaps with their intervals agree with the function of the study")
