#!/usr/bin/env python3
"""The five published rules (each followed by the electron count) and the electron count alone on the table of Borg and others, which served to try the method; counted afterwards
(1 January 2027), to see which rule is right most often there. Units: one alloy in one paper (units.py); rules as sealed (second_paper/predictors.py); every alloy the same weight. No fit.
MPEA.csv is the file M of second_paper/sources.py; WHEEL is the wheel of matminer 0.10.1 named there, from which the tables of the elements are taken.
Usage, inside study/: python3 -B added_later/borg/rules_on_borg.py MPEA.csv WHEEL OUT.csv"""
import csv, os, sys, tempfile, zipfile
H = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [H, os.path.join(H, "..", "..")]
TABLES = tempfile.TemporaryDirectory(); os.environ["CP2_TABLES"] = TABLES.name
with zipfile.ZipFile(sys.argv[2]) as z:
    for n in ("MiracleRadius.table", "MeltingT.table", "Electronegativity.table", "Column.table", "MendeleevNumber.table", "MiedemaLiquidDeltaHf.tsv"):
        where = "matminer/utils/data_files/" + ("" if n.endswith(".tsv") else "magpie_elementdata/")
        with open(os.path.join(TABLES.name, n), "wb") as f:
            f.write(z.read(where + n))
import numpy as np
import alloys as A, units
from second_paper import predictors as P

U = units.mpea_units(sys.argv[1]); keys = sorted({u["k"] for u in U["U"]}); a, Q = U["a"], U["Q"]; w = 1.0 / np.bincount(a)[a]
sym = list(P.SYMBOLS); col = lambda v: {s: float(v[A.Z[s]]) for s in sym if s in A.Z and np.isfinite(v[A.Z[s]])}
table = {"radius": col(A.R_), "melting": col(A.TM), "electronegativity": col(A.CHI), "column": col(A.COL),
         "pairs": {(x, y): float(A.H[A.Z[x], A.Z[y]]) for x in sym for y in sym if x in A.Z and y in A.Z and np.isfinite(A.H[A.Z[x], A.Z[y]])}}
d = P.descriptors(P.amounts(keys), table)
rows = [[n, "%.4f" % (100 * np.average(Q[np.arange(len(a)), P.rule(n, d)[a]], weights=w)), len(keys), len(a)] for n in P.RULES]
with open(sys.argv[3], "w", newline="") as f:
    csv.writer(f).writerows([["rule", "percent_right", "alloys", "reports"]] + rows)
for r in rows: print(r)
