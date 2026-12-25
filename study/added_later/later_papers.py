"""later_papers.py [FOLDER with elements.whl]: do LATER papers confirm the reports that the model supports? Looked at after both openings, no test of the plan.
Definitions fixed on 25 December 2026, 20:49 UTC (written down), before any count:
  A  Test 3 unchanged (reports that two collections recorded alike, judged by independent papers in Liu or Chizhevskiy, gap inside a class, same intervals),
     but a judged report is compared only with papers of a later calendar year than its own
  B  as A, only the judged reports of the first year in which the alloy has one
  C  as A, but the source is the vote of the 25 nearest alloys (settings of the study), taken only from papers up to the year of the judged report;
     the alloy, its near twins and all papers on the alloys of its group are hidden as before
  D  the vote from all papers, on the reports of A
  E  as C, on the same reports, but the source is the model, fitted again for each year on the papers up to that year (added_later/forest_by_year.py)
  G  E minus C, the influence of each alloy subtracted before the variance is taken
  A' as A, with the forests of all papers fitted on this machine (another version of the library than in the study)
E, G and A' were defined at 21:14 UTC, before the first fit. Papers without a year are left out. Everything is printed.
Uses the programs of the study (this folder) as they are. gap() is agree.confirmed with one named class for every report instead of every alloy, because the vote of C depends on
the year; it is compared with agree.confirmed wherever both can be used. Also counted: the reports and alloys behind the main numbers, and the reports divided among classes.
Writes results/later/later.csv, forest_minus_vote.csv, behind_the_gap.csv and vote_by_year.csv."""
import csv, json, os, sys
H = os.path.dirname(os.path.abspath(__file__)); G = os.path.join(H, ".."); OUT = os.path.abspath(os.path.join(H, "..", "results", "later")); DATA = os.path.abspath(sys.argv[1]) if len(sys.argv) > 1 else "data"
sys.path[:0] = [os.path.join(G, "run"), G]; os.chdir(G)
import numpy as np
import common
from second_paper import agree, choose, predictors, sources
winner = json.load(open("predictions/chosen.json"))["winner"]; best = {(f, str(b)): s for f, b, n, v, s in json.load(open("predictions/chosen.json"))["best"]}
stored, part = {}, {}
for kind, name, alloy, p, *v in list(csv.reader(open("predictions/predictions.csv", newline="")))[1:]:
    if kind == "four": stored.setdefault(name, {})[alloy] = np.array([float(x or 0) for x in v]); part[alloy] = p
block = {a: str(int(p.split()[1]) % 5) for a, p in part.items()}
MODEL = {a: int(stored[winner[block[a]]][a].argmax()) for a in part}; NEAR = {a: int(stored["nearest alloys"][a].argmax()) for a in part}
def fitted(name): return {(x["alloy"], int(x["year"])): int(np.argmax([float(x[f"p{k}"]) for k in (1, 2, 3, 4)])) for x in csv.DictReader(open(os.path.join(OUT, name), newline=""))}
FIRST = not all(os.path.exists(os.path.join(OUT, f)) for f in ("forest_by_year.csv", "forest_all_papers.csv"))
FOREST, HERE = ({}, {}) if FIRST else (fitted("forest_by_year.csv"), {a: c for (a, y), c in fitted("forest_all_papers.csv").items()})

# ---- the vote of the nearest alloys, from papers up to a year
full = common.load("compiled", (1, 2), "SEAL.txt", "reports"); S = choose.Study(full, sources.element_tables(DATA)); rep = S.repeated(); yr = full.year[full.p]
D = S.distances("descriptors"); VOTE, worst = {}, 0.0
for g in range(choose.GROUPS):
    new = np.array([x for x in rep if S.group(x) == g]); mask = S.visible(new); s = best["nearest alloys", str(g % choose.BLOCKS)]
    p = S.foretell("nearest alloys", s, mask, new)
    worst = max(worst, max(np.abs(v - stored["nearest alloys"][full.alloys[x]]).max() for x, v in zip(new, p)))
    for y in sorted({int(v) for v in yr[np.isin(full.a, new)] if v}):
        m = mask & (yr > 0) & (yr <= y)
        t = S.weights(m, s["tables"], s["weight"]); old = np.nonzero(t.sum(1) > 0)[0]
        if len(old) < s["k"]: continue
        for x, v in zip(new, predictors.neighbours(D[np.ix_(new, old)], t[old], s)): VOTE[full.alloys[x], y] = v
print("vote from all papers against the stored one, largest difference of a share:", worst); assert worst < 6e-6
with open(os.path.join(OUT, "vote_by_year.csv"), "w", newline="") as f:
    w = csv.writer(f); w.writerow(["alloy", "year", "p1", "p2", "p3", "p4"]); w.writerows([a, y, *(repr(round(float(u), 9)) for u in v)] for (a, y), v in sorted(VOTE.items()))
if FIRST: raise SystemExit("vote_by_year.csv is written. Now start forest_by_year.py, then this program again.")


def gap(r, q, pairs, reading, named, well, minus=None):
    """agree.confirmed with a class named for every report (-1: none); minus: a second source on the same reports, whose gap is subtracted"""
    i, j = pairs; m = named[j] >= 0; i, j = i[m], j[m]; info = {}
    def f(h):
        z = agree.repaired(q, h, "AB", reading.base); m = ~np.isnan(z[i, 0]) & ~np.isnan(well[j, 0]); i2, j2 = i[m], j[m]
        n = np.bincount(j2, minlength=len(z)); t = np.nonzero(n)[0]
        mz = np.stack([np.bincount(j2, z[i2, c], len(z)) for c in range(4)], 1)[t] / n[t][:, None]
        a, inv = np.unique(r.a[t], return_inverse=True); w = 1 / np.bincount(inv)[inv]; size, hits = np.zeros((4, 2, len(a))), np.zeros((4, 2, len(a)))
        for c in range(4):
            v = w * well[t, c]
            for side in (0, 1):
                k = (named[t] == c) == bool(side); size[c, side] = np.bincount(inv, v * k, len(a)); hits[c, side] = np.bincount(inv, v * k * mz[:, c], len(a))
        s, b = size.sum(2), hits.sum(2)
        with np.errstate(divide="ignore", invalid="ignore"): rate = b / s
        both = np.minimum(s[:, 0], s[:, 1]); ok = both > 0; value = float((both[ok] * (rate[ok, 1] - rate[ok, 0])).sum() / both[ok].sum()); e = np.zeros(len(a))
        for c in np.nonzero(ok)[0]: e += both[c] / both[ok].sum() * ((hits[c, 1] - rate[c, 1] * size[c, 1]) / s[c, 1] - (hits[c, 0] - rate[c, 0] * size[c, 0]) / s[c, 0])
        used = np.unique(np.concatenate([i2, j2])); near = agree.neighbours_by_paper(r.a[used], r.p[used], a); s2, b2 = s.sum(0), b.sum(0)
        whole = well[t].max(1) > 1 - 1e-9; right = well[t].argmax(1) == named[t]
        info.setdefault("n", dict(alloys=len(a), reports=len(t), contradicted=int((whole & ~right).sum()), contradicted_alloys=len(np.unique(r.a[t][whole & ~right])), supported=int((whole & right).sum()), supported_alloys=len(np.unique(r.a[t][whole & right])),
                                  divided=int((~whole).sum()), other_reports=len(np.unique(i2)), rate_contradicted=100 * float(b2[0] / s2[0]), rate_supported=100 * float(b2[1] / s2[1]), share_contradicted=100 * float(s2[0] / s2.sum())))
        keep.update(e=e, near=near, a=a)
        return value, agree.standard_error(e, near), {}
    keep = {}
    if minus is not None:
        assert ((minus[j] >= 0) == (named[j] >= 0)).all(); one, two = named, minus; own = []
        for h in [reading.shares()] + list(reading.moves):
            named = one; x = f(h)[0]; kx = dict(keep); named = two; z = f(h)[0]; assert (kx["a"] == keep["a"]).all() and (kx["near"] == keep["near"]).all(); own.append((x - z, kx["e"] - keep["e"], keep["near"]))
        v = own[0][0]; half = 2 * float(np.hypot(agree.standard_error(own[0][1], own[0][2]), np.sqrt(sum((o[0] - v) ** 2 for o in own[1:])))); return dict(alloys=info["n"]["alloys"], reports=info["n"]["reports"], difference=100 * v, low=100 * (v - half), high=100 * (v + half))
    e = agree.with_reading(f, reading); return dict(info["n"], gap=100 * e["value"], low=100 * e["low"], high=100 * e["high"])


COLS = ["alloys", "reports", "contradicted", "contradicted_alloys", "supported", "supported_alloys", "divided", "other_reports", "rate_contradicted", "rate_supported", "share_contradicted", "gap", "low", "high"]
later, base, minus, seen = [], [], [], 0
for where, halves, stem in (("test half, raw answers", (2,), "reports"), ("test half, published table", (2,), "table"), ("all alloys, raw answers", (1, 2), "reports"), ("all alloys, published table", (1, 2), "table")):
    r = common.load("compiled", halves, "SEAL.txt", stem); q = r.share("four"); free = r.pairs(); has = np.array([a in part for a in r.alloys]); m = has[r.a[free[1]]]; free = tuple(x[m] for x in free)
    read = agree.Reading(q, r.p); well = agree.alike(q); y = r.year[r.p]
    of = lambda d: np.array([d.get(r.alloys[a], -1) for a in r.a])
    model, near = of(MODEL), of(NEAR); vote = np.array([int(VOTE[r.alloys[a], int(k)].argmax()) if (r.alloys[a], int(k)) in VOTE else -1 for a, k in zip(r.a, y)])
    guess = np.eye(4)[[MODEL.get(a, 0) for a in r.alloys]]
    early = np.array([-1 if v < 0 else FOREST.get((r.alloys[a], int(k)), -9) for a, k, v in zip(r.a, y, vote)]); here = of(HERE)
    def check(e, pairs):
        global seen
        x = agree.confirmed(r, q, pairs, read, guess, "AB", well); assert abs(e["gap"] - 100 * x["value"]) < 1e-9 and abs(e["low"] - 100 * x["low"]) < 1e-9 and abs(e["rate_contradicted"] - 100 * x["rate_if_contradicted"]) < 1e-9 and e["reports"] == x["reports"]; seen += 1
    e = gap(r, q, free, read, model, well); check(e, free); base.append([where, "the model"] + [e[c] for c in COLS]); base.append([where, "nearest alloys"] + [gap(r, q, free, read, near, well)[c] for c in COLS])
    i, j = free; k = (y[j] > 0) & (y[i] > y[j]); A = (i[k], j[k])
    ok = ~np.isnan(agree.repaired(q, agree.NO_REPAIR, "AB")[A[0], 0]) & ~np.isnan(well[A[1], 0]); first = np.full(len(r.alloys), 9999); np.minimum.at(first, r.a[A[1][ok]], y[A[1][ok]])
    k = y[A[1]] == first[r.a[A[1]]]; Bp = (A[0][k], A[1][k])
    for line, pairs, named in (("A later papers, the model", A, model), ("B first report, the model", Bp, model), ("C later papers, vote up to the year", A, vote), ("D later papers, vote from all papers", A, near), ("E later papers, the model up to the year", A, early), ("A' later papers, the model fitted here", A, np.where(here >= 0, here, model))):
        judged = np.unique(pairs[1][ok if pairs is A else slice(None)]); judged = judged[~np.isnan(well[judged, 0])]; assert (named[judged] > -9).all(), "a report without a fit"
        named = np.where(named == -9, -1, named); e = gap(r, q, pairs, read, named, well)
        if line[:2] in ("A ", "B "): check(e, pairs)
        later.append([where, line] + [e[c] for c in COLS]); print(where, "|", line, "|", *(f"{c}={e[c]:.1f}" if isinstance(e[c], float) else f"{c}={e[c]}" for c in COLS), flush=True)
    g = gap(r, q, tuple(x[(early[A[1]] >= 0)] for x in A), read, early, well, minus=vote); minus.append([where, *g.values()]); print(where, "| G E minus C |", *(f"{c}={x:.1f}" if isinstance(x, float) else f"{c}={x}" for c, x in g.items()), flush=True)
    machine = agree.repaired(q, agree.NO_REPAIR, "AB"); u = np.unique(free[1][~np.isnan(machine[free[0], 0]) & ~np.isnan(machine[free[1], 0])]); d = machine[u].max(1) < 1 - 1e-9
    base.append([where, "all reports on alloys with independent papers", len(np.unique(r.a[u])), len(u), "", "", "", "", int(d.sum()), "", "", "", "", "", "", ""])
for n, rows in (("later", later), ("behind_the_gap", base)):
    with open(os.path.join(OUT, n + ".csv"), "w", newline="") as f: w = csv.writer(f); w.writerow(["where", "line"] + COLS); w.writerows([[repr(round(x, 9)) if isinstance(x, float) else x for x in row] for row in rows])
with open(os.path.join(OUT, "forest_minus_vote.csv"), "w", newline="") as f: w = csv.writer(f); w.writerow(["where", "alloys", "reports", "difference", "low", "high"]); w.writerows([[repr(round(x, 9)) if isinstance(x, float) else x for x in row] for row in minus])
for b in base: print(*b[:2], *(f"{c}={x:.1f}" if isinstance(x, float) else f"{c}={x}" for c, x in zip(COLS, b[2:])))
print(seen, "gaps agree with agree.confirmed"); assert seen == 12
