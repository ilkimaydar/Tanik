"""A second count of the point values of the gaps added on 1 January 2027, written apart from recount_from_alloys.py and rows_analyses.py: plain Python on rows/judged.csv and rows/named.csv.
Intervals are not counted again. It writes second_count.csv into RESULTS_FOLDER.
Usage, inside study/: python3 -I -B added_later/second_count.py . results/sources_and_checks"""
import csv, os, sys
S, OUT = sys.argv[1], sys.argv[2]
table = lambda p: list(csv.reader(open(p, encoding="utf-8")))
J = table(os.path.join(S, "results/rows/judged.csv"))[1:]
N = table(os.path.join(S, "results/rows/named.csv")); head = N[0]; named = {r[0]: dict(zip(head, r)) for r in N[1:]}
RUN = {"test half": "second", "all alloys": "all"}


def gap(rows, says):
    cell = {}
    for run, alloy, cls, weight, first, *rest in rows:
        k = (cls, says(alloy, cls)); w, h = cell.get(k, (0.0, 0.0)); cell[k] = (w + float(weight), h + float(first))
    top = bottom = 0.0
    for c in "FBDO":
        if (c, True) in cell and (c, False) in cell:
            (w1, h1), (w0, h0) = cell[c, True], cell[c, False]; m = min(w1, w0); top += m * (h1 / w1 - h0 / w0); bottom += m
    return 100 * top / bottom


results, fails = [], 0
def check(what, mine, stored):
    global fails
    ok = abs(mine - float(stored)) < 1e-5; fails += not ok; results.append((what, mine, float(stored), "PASS" if ok else "FAIL"))


read = lambda n: list(csv.DictReader(open(os.path.join(OUT, n + ".csv"), encoding="utf-8")))
rows = {w: [r for r in J if r[0] == run] for w, run in RUN.items()}
model = lambda a, c: named[a]["the model"] == c
for r in read("gap_by_source"):
    use = [x for x in rows[r["where"]] if named[x[1]][r["source"]] != ""]
    check(f"source, {r['where']}, {r['source']}", gap(use, lambda a, c, s=r["source"]: named[a][s] == c), r["gap"])
for r in read("classes_gap"):
    if r["variant"].startswith("without ") and r["variant"][-1] in "FBDO" and len(r["variant"]) == 9:
        check(f"{r['where']}, {r['variant']}", gap([x for x in rows[r["where"]] if x[2] != r["variant"][-1]], model), r["gap"])
for r in read("class_intervals"):
    check(f"{r['where']}, class {r['class']}", gap([x for x in rows[r["where"]] if x[2] == r["class"]], model), r["gap"])
for r in read("threshold"):
    says = model if r["rule"] == "not the largest share" else (lambda a, c, t=float(r["rule"].split()[-1]): float(named[a]["share " + c]) >= t)
    check(f"{r['where']}, {r['rule']}", gap(rows[r["where"]], says), r["gap"])
with open(os.path.join(OUT, "second_count.csv"), "w", newline="", encoding="utf-8") as f:
    w = csv.writer(f); w.writerow(["what", "second", "stored", "verdict"]); w.writerows(results)
print(f"{len(results) - fails} of {len(results)} PASS")
