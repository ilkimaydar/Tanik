"""Addendum to analysis B of plans/PLAN_SOURCES_AND_CHECKS.md: the gap and its interval within each class.
Usage, inside study/: python3 -B added_later/class_intervals.py . OUT_FOLDER (a folder that exists)"""
import csv, os, sys
sys.path.insert(0, sys.argv[1]); import recount_from_alloys as R
bonds, named = R.load(); SAY = {r["alloy"]: r for r in named}
with open(os.path.join(sys.argv[2], "class_intervals.csv"), "w", newline="") as f:
    w = csv.writer(f); w.writerow(["where", "class", "alloys", "gap", "low", "high"])
    for run, where in (("second", "test half"), ("all", "all alloys")):
        J = [(a, c, float(wt), [float(x) for x in h]) for r, a, c, wt, *h in R.rows("judged") if r == run]
        for c in R.CLASSES:
            e = R.gap([(a, k, wt, h, SAY[a]["the model"] == k) for a, k, wt, h in J if k == c], bonds[run, "H3"], True)[0]
            w.writerow([where, c, e["alloys"], repr(round(float(e["value"]), 9)), repr(round(float(e["low"]), 9)), repr(round(float(e["high"]), 9))])
