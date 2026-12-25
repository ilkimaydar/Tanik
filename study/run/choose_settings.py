#!/usr/bin/env python3
"""Step 2. Tries the settings of every family of models inside the training papers (five blocks of alloys, five folds) and prints every finished part."""
import argparse
import collections
import json
import multiprocessing as mp
import os
import sys
import time

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import common
from second_paper import choose, predictors, sources

a = argparse.ArgumentParser()
a.add_argument("folder")
a.add_argument("--families", default=",".join(predictors.FAMILIES))
a.add_argument("--settings", type=int, default=40)
a.add_argument("--first", type=int, default=0)
a.add_argument("--blocks", default="0,1,2,3,4")
a.add_argument("--processes", type=int, default=os.cpu_count())
a.add_argument("--minutes", type=float, default=40)
a = a.parse_args()
os.makedirs("out", exist_ok=True)
t0 = time.time()
r = common.load(a.folder)
s = choose.Study(r, sources.element_tables())
rep = s.repeated()
print(f"{len(r.alloys)} alloys, {len(r.papers)} papers, {len(rep)} repeated alloys, {s.inputs['both'].shape[1]} inputs [{time.time() - t0:.0f} s]", flush=True)
families = [f.strip() for f in a.families.split(",")]
if "nearest alloys" in families:
    for k in ("exchanged", "euclid", "mover", "descriptors"):
        s.distances(k)
tasks = [(f, n, b, i) for f in families for b in map(int, a.blocks.split(",")) for i in range(choose.FOLDS) for n in range(a.first, a.first + a.settings)]
choose._start(s, rep)
total, seen, bad, spent = collections.defaultdict(lambda: [0.0, 0]), collections.Counter(), {}, collections.Counter()
done = lambda f, b: seen[f, b] == a.settings * choose.FOLDS
with mp.get_context("fork").Pool(a.processes, maxtasksperchild=None) as pool:
    for (f, n, b, i), v, c, why, cpu in pool.imap(choose.try_setting, tasks, chunksize=max(1, a.settings // 8)):
        total[f, n, b][0] += v
        total[f, n, b][1] += c
        seen[f, b] += 1
        spent[f, b] += cpu
        if why:
            bad[f"{f} {n} {b} {i}"] = why
        if done(f, b):
            part = {str(m): round(total[f, m, b][0] / max(total[f, m, b][1], 1), 6) for m in range(a.first, a.first + a.settings)}
            top = max(part, key=lambda m: (part[m], -int(m)))
            print("PART", json.dumps(dict(family=f, block=b, alloys=total[f, a.first, b][1], best=[int(top), part[top]], seconds_per_fit=round(spent[f, b] / seen[f, b], 2), scores=part)), f"[{time.time() - t0:.0f} s]", flush=True)
            json.dump(dict(scores=[[f2, n2, b2, v2[0], v2[1]] for (f2, n2, b2), v2 in sorted(total.items())], failed=bad, seconds=time.time() - t0), open("out/result.json", "w"))
        if time.time() - t0 > a.minutes * 60:
            print("TIME IS UP, the parts above stand", flush=True)
            pool.terminate()
            break
import resource
print(f"finished {sum(seen.values())} of {len(tasks)} fits, failed {len(bad)}, peak {(resource.getrusage(resource.RUSAGE_SELF).ru_maxrss + 0) / 2 ** 20:.1f} GB in the main process, {resource.getrusage(resource.RUSAGE_CHILDREN).ru_maxrss / 2 ** 20:.1f} GB in the largest worker [{time.time() - t0:.0f} s]", flush=True)
