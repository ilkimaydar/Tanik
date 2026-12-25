"""forest_by_year.py FOLDER_WITH_elements.whl: the model of the study, fitted again for each year on the papers up to that year.
Definition: written down on 25 December 2026, before the first fit (line E of the look in time). Family, settings, seed and hiding are those of the study (this folder, used as it is).
First the twenty groups are fitted with all papers and compared with the stored shares, because the library may be another one than in the study.
Writes results/later/forest_all_papers.csv and results/later/forest_by_year.csv (alloy, year, shares, visible alloys and reports). It can be started again: finished fits are kept."""
import csv, json, os, sys, time
H = os.path.dirname(os.path.abspath(__file__)); G = os.path.join(H, ".."); OUT = os.path.abspath(os.path.join(H, "..", "results", "later")); DATA = os.path.abspath(sys.argv[1])
sys.path[:0] = [os.path.join(G, "run"), G]; os.chdir(G)
import numpy as np, sklearn
import common
from second_paper import agree, choose, sources
C = json.load(open("predictions/chosen.json")); W, best = C["winner"], {(f, str(b)): s for f, b, n, v, s in C["best"]}
stored, part = {}, {}
for kind, name, alloy, p, *v in list(csv.reader(open("predictions/predictions.csv", newline="")))[1:]:
    if kind == "four": stored.setdefault(name, {})[alloy] = np.array([float(x or 0) for x in v]); part[alloy] = p
VOTE = {(a, int(y)) for a, y, *_ in list(csv.reader(open(os.path.join(OUT, "vote_by_year.csv"), newline="")))[1:]}
full = common.load("compiled", (1, 2), "SEAL.txt", "reports"); S = choose.Study(full, sources.element_tables(DATA)); rep = S.repeated(); yr = full.year[full.p]; group = {full.alloys[x]: S.group(x) for x in rep}

need = set()                                                                                   # (group, year) of the reports of line C, in both forms of collection B
for stem in ("reports", "table"):
    r = common.load("compiled", (1, 2), "SEAL.txt", stem); q = r.share("four"); m = agree.repaired(q, agree.NO_REPAIR, "AB"); w = agree.alike(q); y = r.year[r.p]; i, j = r.pairs()
    ok = (y[j] > 0) & (y[i] > y[j]) & ~np.isnan(m[i, 0]) & ~np.isnan(w[j, 0])
    need |= {(group[r.alloys[r.a[u]]], int(y[u])) for u in np.unique(j[ok]) if (r.alloys[r.a[u]], int(y[u])) in VOTE}
print("scikit-learn", sklearn.__version__, "|", len(need), "fits by year,", choose.GROUPS, "fits with all papers", flush=True)

def fit(g, year):
    new = np.array([x for x in rep if S.group(x) == g]); mask = S.visible(new); b = str(g % choose.BLOCKS); s = best[W[b], b]
    if year: mask = mask & (yr > 0) & (yr <= year)
    t = S.weights(mask, s["tables"], s["weight"]); seen = ~np.isnan(S.seen[s["tables"]][:, 0])
    return new, S.foretell(W[b], s, mask, new), int((t.sum(1) > 0).sum()), int((mask & seen).sum())

def run(path, tasks):
    done = {(int(x[0]), int(x[2])) for x in list(csv.reader(open(path, newline="")))[1:]} if os.path.exists(path) else set()
    with open(path, "a", newline="") as f:
        w = csv.writer(f)
        if not done: w.writerow(["group", "alloy", "year", "p1", "p2", "p3", "p4", "visible alloys", "visible reports"])
        for n, (g, y) in enumerate(tasks):
            if (g, y) in done: continue
            t0 = time.time(); new, p, na, nr = fit(g, y); w.writerows([[g, full.alloys[x], y, *(repr(round(float(u), 9)) for u in v), na, nr] for x, v in zip(new, p)]); f.flush(); os.fsync(f.fileno())
            if n % 10 == 0: print(f"{n + 1} of {len(tasks)}: group {g}, year {y or 'all'}, {na} alloys, {nr} reports, {time.time() - t0:.1f} s", flush=True)

allp = os.path.join(OUT, "forest_all_papers.csv"); run(allp, [(g, 0) for g in range(choose.GROUPS)])
d, other, n = [], [], 0
for g, a, y, *v in list(csv.reader(open(allp, newline="")))[1:]:
    v = np.array([float(x) for x in v[:4]]); s = stored[W[str(int(g) % choose.BLOCKS)]][a]; d.append(np.abs(v - s).max()); n += 1
    if v.argmax() != s.argmax(): other.append(a)
print(f"all papers, fitted here against stored: {n} alloys, largest difference of a share {max(d):.6f}, median {np.median(d):.6f}, {len(other)} alloys get another class", flush=True)
run(os.path.join(OUT, "forest_by_year.csv"), sorted(need, key=lambda x: (x[1], x[0])))
print("done", flush=True)
