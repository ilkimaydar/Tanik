#!/usr/bin/env python3
"""Step 3. Predictions of all predictors for alloys that they have not seen: the repeated alloys in 20 groups, all others in ten folds.

out/predictions.csv   kind (four, cast, lattice), predictor, alloy, class shares
out/chosen.json       settings, inner scores, the family that wins the inner validation of each block"""
import argparse
import csv
import json
import multiprocessing as mp
import os
import sys
import time

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np

import common
from second_paper import alloys, choose, predictors, sources

a = argparse.ArgumentParser()
a.add_argument("folder")
a.add_argument("scores", nargs="+")
a.add_argument("--processes", type=int, default=os.cpu_count())
a.add_argument("--kinds", default="four,cast,lattice")
a = a.parse_args()
os.makedirs("out", exist_ok=True)
t0 = time.time()
r = common.load(a.folder)
tables = sources.element_tables()
S = {"four": choose.Study(r, tables, "four"), "lattice": choose.Study(r, tables, "lattice")}
S["cast"] = S["four"]
rep = S["four"].repeated()
total = {}
for path in a.scores:
    for f, n, b, v, c in json.load(open(path))["scores"]:
        x = total.setdefault((f, n, b), [0.0, 0])
        x[0] += v
        x[1] += c
best, winner = choose.choose({k: v[0] / max(v[1], 1) for k, v in total.items()})
families = [f for f in predictors.FAMILIES if any((f, b) in best for b in range(choose.BLOCKS))]
json.dump(dict(best=[[f, b, n, round(v, 6), predictors.draw(f, n, choose.SEED)] for (f, b), (n, v) in sorted(best.items(), key=str)], winner={str(b): f for b, f in winner.items()}), open("out/chosen.json", "w"), indent=0)
print("winner of the inner validation:", winner, f"[{time.time() - t0:.0f} s]", flush=True)
for k in ("exchanged", "euclid", "mover", "descriptors"):
    for s in S.values():
        s.distances(k)
S["lattice"].dist = S["four"].dist

others = np.setdiff1d(np.arange(len(r.alloys)), rep)
parts = [("group", g, np.array([x for x in rep if S["four"].group(x) == g])) for g in range(choose.GROUPS)] + [("fold", g, np.array([x for x in others if alloys.lot(r.keys[x], "single", 10) == g])) for g in range(10)]
parts = [p for p in parts if len(p[2])]


def work(task):
    kind, n, name = task
    what, g, new = parts[n]
    s, block = S[kind], g % choose.BLOCKS
    mask = s.visible(new)
    if name in predictors.FAMILIES:
        if (name, block) not in best:
            return task, None
        setting = predictors.draw(name, best[name, block][0], choose.SEED)
        p = s.foretell_in_state(name, setting, mask, new) if kind == "cast" else s.foretell(name, setting, mask, new)
    elif name == "refitted rule":
        t = s.weights(mask, "AB", "alloy")
        old = np.nonzero(t.sum(1) > 0)[0]
        p = np.eye(s.k)[predictors.refitted_rule(s.raw[old], t[old], s.raw[new])[0]]
    elif name == "commonest class":
        t = s.weights(mask, "AB", "report").sum(0)
        p = np.repeat(np.eye(s.k)[[t.argmax()]], len(new), 0)
    else:
        g4 = predictors.rule(name, s.raw[new])
        p = np.eye(s.k)[g4]
    return task, p


tasks = []
for kind in a.kinds.split(","):
    names = list(families) + (["commonest class", "refitted rule"] + list(predictors.RULES) if kind == "four" else ["electrons alone"] if kind == "lattice" else [])
    tasks += [(kind, n, name) for n in range(len(parts)) if kind != "cast" or parts[n][0] == "group" for name in names]
order = {t: i for i, t in enumerate(tasks)}
out = {}
with mp.get_context("fork").Pool(a.processes) as pool:
    for i, (task, p) in enumerate(pool.imap_unordered(work, tasks)):
        out[task] = p
        if (i + 1) % 60 == 0:
            print(f"{i + 1} of {len(tasks)} fits [{time.time() - t0:.0f} s]", flush=True)
with open("out/predictions.csv", "w", newline="") as f:
    w = csv.writer(f)
    w.writerow(["kind", "predictor", "alloy", "part", "p1", "p2", "p3", "p4"])
    for task in tasks:
        kind, n, name = task
        if out[task] is None:
            continue
        for x, v in zip(parts[n][2], out[task]):
            w.writerow([kind, name, r.alloys[x], f"{parts[n][0]} {parts[n][1]}"] + [f"{u:.5f}".rstrip("0").rstrip(".") for u in v])
json.dump(dict(fits=len(tasks), seconds=time.time() - t0, repeated=len(rep), winner={str(b): f for b, f in winner.items()}), open("out/result.json", "w"))
print("done", len(tasks), "fits", f"[{time.time() - t0:.0f} s]", flush=True)
