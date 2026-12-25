"""Rows for a second count, one line for each ALLOY and test (hide_names.py puts running numbers in the place of the compositions before anything goes out).
Uses the programs of the study as they are (second_paper/, run/common.py). For each of the three evaluations (second half, first half, all alloys):
  sides     test, alloy, reports, agreement with another paper, mean repaired class shares of the foretold reports (four numbers), each at the measured shares of right readings and with the two
            measured rates moved by one standard error (three columns each); a predictor is right in the sum of its class over these shares
  judged    alloy, class, weight of the well-read reports that name this class, confirmations by other papers (three columns)
  state     alloy, agreement of two papers in the same state of processing and in another state (three columns)
  bonds     pairs of alloys that depend on each other because at least one paper reports both, for each test
  named     alloys with independent papers: alloy, half, group, the class that every predictor names, class shares of the model
Usage: make_rows.py PACKAGE_OF_THE_STUDY OUT_FOLDER"""
import csv, json, os, sys
P, OUT = os.path.abspath(sys.argv[1]), os.path.abspath(sys.argv[2]); sys.path[:0] = [P + "/run", P]; os.chdir(P)
import numpy as np
import common
from second_paper import agree, alloys, phases, predictors
winner = json.load(open("predictions/chosen.json"))["winner"]; SIDES, JUDGED, STATE, BONDS, NAMED = [], [], [], [], []; WAYS = {"any": "AB", "well read": "AC", "read by people": "CM"}
f9 = lambda x: repr(round(float(x), 9))      # noqa: E731


def readings(rd): return [rd.shares(), *rd.moves] if rd.moves else [rd.shares()] * 3


for run, halves in (("second", (2,)), ("first", (1,)), ("all", (1, 2))):
    r = common.load("compiled", halves, "SEAL.txt", "reports"); place = {k: n for n, k in enumerate(r.alloys)}; shares, part = {}, {}
    for kind, name, alloy, p, *v in list(csv.reader(open("predictions/predictions.csv", newline="")))[1:]:
        if alloy in place: shares.setdefault((kind, name), np.full((len(r.alloys), 4), np.nan))[place[alloy]] = [float(x or 0) for x in v]; part[place[alloy]] = p
    for kind in ("four", "cast"):
        s = np.full((len(r.alloys), 4), np.nan)
        for x, p in part.items():
            n = winner[str(int(p.split()[1]) % 5)]; s[x] = shares[kind, n][x]
        shares[kind, "the model"] = s
    q = r.share("four"); read = agree.Reading(q, r.p); q["S"] = agree.alike(q); free = r.pairs(); keep = lambda pr, k: tuple(x[~np.isnan(shares[k, "the model"][r.a[pr[1]], 0])] for x in pr)      # noqa: E731, B023
    free, cast = keep(free, "four"), keep(free, "cast"); qc = r.share("four", "cast")

    def sides(test, q, pairs, rd, second, target="AB"):
        i, j = pairs; cols = []
        for h in readings(rd):
            z2, z1 = agree.repaired(q, h, second, rd.base), agree.repaired(q, h, target, rd.base); t, ok, i2, j2 = agree.per_target(i, j, z2, z1); a, l = agree.over_alloys(r.a[t], ok)
            cols.append((l, np.stack([agree.over_alloys(r.a[t], z1[t, c])[1] for c in range(4)], 1)))
        used = np.unique(np.concatenate([i2, j2])); near = agree.neighbours_by_paper(r.a[used], r.p[used], a); n = np.bincount(r.a[t], minlength=len(r.alloys))
        for x, u in enumerate(a): SIDES.append([run, test, r.alloys[u], int(n[u]), *(f9(c[0][x]) for c in cols), *(f9(c[1][x, k]) for c in cols for k in range(4))])
        bond(test, a, near)

    def bond(test, a, near):
        for x, y in zip(*np.nonzero(np.triu(near, 1))): BONDS.append([run, test, r.alloys[a[x]], r.alloys[a[y]]])
    for w, s in WAYS.items(): sides("H1 " + w, q, free, read, s)
    sides("H1 any, A without error", q, free, agree.Reading(q, r.p, tilt=0), "AB"); sides("H1 any, B without error", q, free, agree.Reading(q, r.p, tilt=1), "AB"); sides("H2", qc, cast, read, "AB")
    # the third test: only reports that two collections took down alike are judged
    well, (i, j) = q["S"], free; cols = []
    for h in readings(read):
        z = agree.repaired(q, h, "AB", read.base); m = ~np.isnan(z[i, 0]) & ~np.isnan(well[j, 0]); i2, j2 = i[m], j[m]; n = np.bincount(j2, minlength=len(z)); t = np.nonzero(n)[0]
        mean_z = np.stack([np.bincount(j2, z[i2, c], len(z)) for c in range(4)], 1)[t] / n[t][:, None]; a, inv = np.unique(r.a[t], return_inverse=True); w = 1 / np.bincount(inv)[inv]
        cols.append([(np.bincount(inv, w * well[t, c], len(a)), np.bincount(inv, w * well[t, c] * mean_z[:, c], len(a))) for c in range(4)])
    for x, u in enumerate(a):
        for c in range(4):
            if cols[0][c][0][x] > 0: JUDGED.append([run, r.alloys[u], phases.FOUR[c], f9(cols[0][c][0][x]), *(f9(k[c][1][x]) for k in cols)])
    used = np.unique(np.concatenate([i2, j2])); bond("H3", a, agree.neighbours_by_paper(r.a[used], r.p[used], a)); print(run, "H3: alloys", len(a), "reports", len(t))
    # the fourth test
    L4 = []
    for s in ("cast", "heat", "powder"): qs = r.share("four", s); ok = ~np.isnan(qs["A"][:, 0]) | ~np.isnan(qs["B"][:, 0]); L4 += [(r.a[u], r.p[u], s, {c: qs[c][u] for c in "ABCM"}) for u in np.nonzero(ok)[0]]
    okp = r.known & ~r.review; both = lambda x, y: okp[x] and okp[y] and (min(x, y), max(x, y)) not in r.common      # noqa: E731, B023
    got = []
    for h in readings(read):
        class Fixed:
            base, moves = read.base, []
            def shares(self, h=h): return h
        got.append(agree.same_state(L4, both, Fixed()))
    e = got[0]["per_alloy"]; a = e["alloy"]
    for x, u in enumerate(a): STATE.append([run, r.alloys[u], *(f9(g["per_alloy"][k][x]) for g in got for k in ("same", "other"))])
    keepnear = {}
    real = agree.neighbours_by_paper
    def spy(alloy, paper, al): keepnear["n"] = real(alloy, paper, al); return keepnear["n"]
    agree.neighbours_by_paper = spy; agree.same_state(L4, both, read); agree.neighbours_by_paper = real; bond("H4", a, keepnear["n"])
    if run == "all":
        order = ["the model", *predictors.FAMILIES, "refitted rule", *predictors.RULES]; order = [n for n in order if ("four", n) in shares]; per = {s[2] for s in SIDES} | {x[1] for x in JUDGED}
        for u in sorted(u for u in part if r.alloys[u] in per):      # only alloys with independent papers: for an alloy with one paper this would be a verdict on this paper
            NAMED.append([r.alloys[u], 1 if alloys.first_half(r.keys[u]) else 2, part[u].split()[1], *(phases.FOUR[int(shares["four", n][u].argmax())] for n in order), phases.FOUR[int(shares["cast", "the model"][u].argmax())] if not np.isnan(shares["cast", "the model"][u, 0]) else "", *(f"{v:.5f}" for v in shares["four", "the model"][u])])
        heads = ["alloy", "half", "group", *order, "the model, told that the alloy is cast", *("share " + c for c in phases.FOUR)]


def put(name, head, rows):
    with open(f"{OUT}/{name}.csv", "w", newline="") as f: w = csv.writer(f, lineterminator="\n"); w.writerow(head); w.writerows(rows)
    print(name, len(rows), os.path.getsize(f"{OUT}/{name}.csv"))


os.makedirs(OUT, exist_ok=True); m = ("", ", first rate moved", ", second rate moved")
put("sides", ["run", "test", "alloy", "reports", *("another paper" + x for x in m), *(c + x for x in m for c in phases.FOUR)], SIDES); put("judged", ["run", "alloy", "class", "weight", *("confirmed" + x for x in m)], JUDGED)
put("state", ["run", "alloy", *(k + x for x in m for k in ("same state", "other state"))], STATE); put("bonds", ["run", "test", "alloy", "other alloy"], BONDS); put("named", heads, NAMED)
