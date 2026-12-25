#!/usr/bin/env python3
"""For a drawing: what the papers name for the most reported alloys, as read, and what the model names. A description, no test.

usage: famous.py COMPILED PREDICTIONS CHOSEN OUT [NUMBER]"""
import csv
import json
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np

import common
from second_paper import agree, phases

compiled, predictions, chosen, out = sys.argv[1:5]
number = int(sys.argv[5]) if len(sys.argv) > 5 else 12
r = common.load(compiled, (1, 2))
winner, named = json.load(open(chosen))["winner"], {}
with open(predictions, newline="") as f:
    for kind, name, alloy, part, *p in list(csv.reader(f))[1:]:
        if kind == "four" and name == winner[str(int(part.split()[1]) % 5)]:
            named[alloy] = [float(x or 0) for x in p]
q = agree.repaired(r.share("four"), agree.NO_REPAIR, "AB")
use = ~np.isnan(q[:, 0]) & ~r.review[r.p]
papers = np.bincount(r.a[use], minlength=len(r.alloys))
with open(os.path.join(out, "fig1_alloys.csv"), "w", newline="") as f:
    w = csv.writer(f)
    w.writerow(["alloy", "papers"] + [f"share of papers, {c}" for c in phases.FOUR] + ["the model names", "share of the model"])
    for a in np.argsort(-papers, kind="stable")[:number]:
        s = q[use & (r.a == a)].mean(0)
        p = named.get(r.alloys[a], [np.nan] * 4)
        w.writerow([r.alloys[a], int(papers[a]), *(round(float(x), 4) for x in s), phases.FOUR[int(np.argmax(p))], round(float(np.max(p)), 3)])
