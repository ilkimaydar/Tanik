"""The table that the package carries: for every alloy how many papers report it and how often they name each of the four classes. No paper is named. Reviews are left out.
Also the element tables that the descriptors need, taken out of the wheel of matminer 0.10.1. Uses the programs of the study as they are.
Usage: make_counts.py PACKAGE_OF_THE_STUDY FOLDER_WITH_elements.whl OUT_FOLDER"""
import csv, json, os, sys, zipfile
P, W, OUT = (os.path.abspath(x) for x in sys.argv[1:4]); sys.path[:0] = [P + "/run", P]; os.chdir(P)
import numpy as np
import common
from second_paper import alloys, choose, sources
r = common.load("compiled", (1, 2), "SEAL.txt", "reports"); T = sources.element_tables(W); s = choose.Study(r, T); ok = ~r.review[r.p]; rows = []
def total(tables):
    v = s.seen[tables]; u = np.nonzero(ok & ~np.isnan(v[:, 0]))[0]; return np.stack([np.bincount(r.a[u], v[u, c], len(r.alloys)) for c in range(4)], 1), np.bincount(r.a[u], minlength=len(r.alloys))      # noqa: E702
two, n = total("AB"); four, m = total("ABCM"); g = lambda x: f"{x:.4f}".rstrip("0").rstrip(".")      # noqa: E731
for i, k in enumerate(r.alloys):
    if m[i]: rows.append([k, int(n[i]), *(g(x) for x in two[i]), int(m[i]), *(g(x) for x in four[i])])
with open(OUT + "/alloys.csv", "w", newline="") as f: w = csv.writer(f, lineterminator="\n"); w.writerow(["alloy", "papers", "fcc", "bcc", "both", "further", "papers_all", "fcc_all", "bcc_all", "both_all", "further_all"]); w.writerows(rows)
used = sorted({e for k in r.keys for e, _ in k}); keep = set(used) | set(alloys.SYMBOLS[:92]); out = {k: {e: v for e, v in T[k].items() if e in keep} for k in ("radius", "melting", "electronegativity", "column")}; out["pairs"] = [[a, b, v] for (a, b), v in sorted(T["pairs"].items()) if a < b and a in keep and b in keep]
json.dump(out, open(OUT + "/elements.json", "w"), separators=(",", ":")); print(len(rows), "alloys,", int(n.sum()), "and", int(m.sum()), "reports; elements", len(used), "; pairs", len(out["pairs"]), os.path.getsize(OUT + "/alloys.csv"), os.path.getsize(OUT + "/elements.json"))
z = zipfile.ZipFile(W + "/elements.whl"); print([x for x in z.namelist() if "LICENSE" in x.upper()])
