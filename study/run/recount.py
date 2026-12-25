#!/usr/bin/env python3
"""A second program for the main numbers, written from the definitions alone: plain loops and dictionaries, no line of the package, no numerical library.

usage: recount.py COMPILED PREDICTIONS CHOSEN NUMBERS [LINES ...]     LINES: the opened tables of reports (default COMPILED/reports_1.csv COMPILED/reports_2.csv)"""
import collections
import csv
import itertools
import json
import math
import sys

folder, predictions, chosen, numbers = sys.argv[1:5]
files = sys.argv[5:] or [folder + "/reports_1.csv", folder + "/reports_2.csv"]
lines = [tuple(x) for f in files for x in list(csv.reader(open(f, encoding="utf-8", newline="")))[1:]]
info = {x[0]: x[1:] for x in list(csv.reader(open(folder + "/papers.csv", newline="")))[1:]}
related = {frozenset(x) for x in list(csv.reader(open(folder + "/common.csv", newline="")))[1:]}
NAME = "FBDO"


def cls(letters):
    return 3 if "x" in letters else 2 if len(letters) == 2 else 0 if letters == "f" else 1


def shares(lines, state=None):
    """(alloy, paper) -> reader -> shares of the four classes, from the different (state, class) lines"""
    seen = collections.defaultdict(set)
    for alloy, paper, reader, st, letters in lines:
        if state is None or st == state:
            seen[(alloy, paper), reader].add((st, cls(letters)))
    out = collections.defaultdict(dict)
    for (unit, reader), s in seen.items():
        v = [0.0] * 4
        for _, c in s:
            v[c] += 1 / len(s)
        out[unit][reader] = v
    return out


def h_of(units, x, ys):
    """agreement of two readings of the same report beyond chance, over its largest value"""
    num = den = 0.0
    for r in units.values():
        for y in [y for y in ys if y in r][:1]:
            if x in r:
                num += sum((a - .25) * (b - .25) for a, b in zip(r[x], r[y]))
                den += (sum((a - .25) ** 2 for a in r[x]) + sum((b - .25) ** 2 for b in r[y])) / 2
    return num / den


def fixed(r, readers, h):
    """mean of the repaired readings"""
    got = [[.25 + (a - .25) / h[c] for a in r[c]] for c in readers if c in r]
    return [sum(v) / len(got) for v in zip(*got)] if got else None


def usable(p):
    return info[p][1] == "0" and info[p][2] == "1"


def grouped(units, readers2, readers1, h):
    """alloy -> [(paper, repaired as the other paper or None, repaired as the report to be foretold or None)]"""
    out = collections.defaultdict(list)
    for (alloy, paper), r in units.items():
        if usable(paper):
            a, b = fixed(r, readers2, h), fixed(r, readers1, h)
            if a or b:
                out[alloy].append((paper, a, b))
    return out


def two_errors(values, papers_of):
    """two standard errors of a mean over alloys; alloys that share a paper depend on each other"""
    m = sum(values.values()) / len(values)
    e = {a: v - m for a, v in values.items()}
    where = collections.defaultdict(set)
    for a in values:
        for p in papers_of[a]:
            where[p].add(a)
    pairs = {(a, b) for s in where.values() for a in s for b in s}
    return m, 2 * math.sqrt(max(sum(e[a] * e[b] for a, b in pairs), sum(x * x for x in e.values()))) / len(values)


def lead(units, guess, h, readers2="AB", readers1="AB"):
    L, P, used = {}, {}, {}
    for alloy, reports in grouped(units, readers2, readers1, h).items():
        l, p, papers = [], [], set()
        for q1, _, z1 in reports:
            if not z1:
                continue
            agree = [sum(a * b for a, b in zip(z1, z2)) for q2, z2, _ in reports if z2 and q2 != q1 and frozenset((q1, q2)) not in related]
            if agree:
                l.append(sum(agree) / len(agree))
                p.append(z1[guess[alloy]])
                papers |= {q1} | {q2 for q2, z2, _ in reports if z2 and q2 != q1 and frozenset((q1, q2)) not in related}
        if l:
            L[alloy], P[alloy], used[alloy] = sum(l) / len(l), sum(p) / len(p), papers
    d, half = two_errors({a: P[a] - L[a] for a in L}, used)
    return dict(alloys=len(L), another=sum(L.values()) / len(L), right=sum(P.values()) / len(P), lead=d, half=half)


# the model: the family that won the inner validation of the block of an alloy
winner, best = json.load(open(chosen))["winner"], {"four": {}, "cast": {}}
for kind, name, alloy, part, *p in list(csv.reader(open(predictions, newline="")))[1:]:
    if kind in best and name == winner[str(int(part.split()[1]) % 5)]:
        p = [float(x or 0) for x in p]
        best[kind][alloy] = p.index(max(p))

four = shares(lines)
hA = hB = math.sqrt(min(h_of(four, "B", "A"), 1))                                               # both readers taken as equally good
hP = min(h_of(four, "A", "CM") / hA, 1)
h = dict(A=hA, B=hB, C=hP, M=hP)
R = {"share of right readings A": 100 * hA, "share of right readings B": 100 * hB, "share of right readings people": 100 * hP}
for way, s in (("any", "AB"), ("well read", "AC"), ("read by people", "CM")):
    R[f"H1 {way}"] = lead(four, best["four"], h, s)
R["H2"] = lead(shares(lines, "cast"), best["cast"], h)
raw = lead(four, best["four"], dict.fromkeys("ABCM", 1.0))
R["disagree as read"], R["disagree repaired"] = 100 * (1 - raw["another"]), 100 * (1 - R["H1 any"]["another"])

# H3: reports that two collections name alike (C and M count as one) against the reports of A and B
size, hit = [[0.0, 0.0] for _ in range(4)], [[0.0, 0.0] for _ in range(4)]
of_alloy = collections.defaultdict(dict)
for (alloy, paper), r in four.items():
    if usable(paper):
        of_alloy[alloy][paper] = r
for alloy, reports in of_alloy.items():
    machine, rows = {p: z for p, z in ((p, fixed(r, "AB", h)) for p, r in reports.items()) if z}, []
    for p, r in reports.items():
        three = [r.get("A"), r.get("B"), r.get("C", r.get("M"))]
        sure = next((x for x, y in itertools.combinations(three, 2) if x and y and max(abs(a - b) for a, b in zip(x, y)) < 1e-9), None)
        other = [z for p2, z in machine.items() if p2 != p and frozenset((p, p2)) not in related]
        if sure and other:
            rows.append((sure, [sum(v) / len(other) for v in zip(*other)]))
    for sure, other in rows:
        for c in range(4):
            side = int(best["four"][alloy] == c)
            size[c][side] += sure[c] / len(rows)
            hit[c][side] += sure[c] * other[c] / len(rows)
w = [min(s) for s in size]
R["H3"] = sum(w[c] * (hit[c][1] / size[c][1] - hit[c][0] / size[c][0]) for c in range(4) if w[c] > 0) / sum(w)

# H4: agreement of lines in the same state against lines in another state
by = collections.defaultdict(list)
for state in ("cast", "heat", "powder"):
    for (alloy, paper), r in shares(lines, state).items():
        z = fixed(r, "AB", h)
        if z and usable(paper):
            by[alloy].append((paper, state, z))
diff, used = {}, {}
for alloy, v in by.items():
    same, other, papers = [], [], {True: set(), False: set()}
    for n, (p, s, z) in enumerate(v):
        for p2, s2, z2 in v[n + 1:]:
            if p != p2 and frozenset((p, p2)) not in related:
                (same if s == s2 else other).append(sum(a * b for a, b in zip(z, z2)))
                papers[s == s2] |= {p, p2}
    if same and other:
        diff[alloy], used[alloy] = sum(same) / len(same) - sum(other) / len(other), papers[True] | papers[False]
R["H4"] = dict(zip(("lead", "half"), two_errors(diff, used)), alloys=len(diff))

N, worst = json.load(open(numbers)), 0.0
def compare(name, mine, theirs):
    global worst
    worst = max(worst, abs(mine - theirs))
    print(f"{name:42s} {mine:8.2f} {theirs:8.2f} {'PASS' if abs(mine - theirs) < .05 else 'FAIL'}")
print(f"{'':42s} {'recount':>8s} {'package':>8s}")
compare("share of right readings, A (one digit)", round(R["share of right readings A"], 1), N["share of right readings"]["A"])
compare("share of right readings, B (one digit)", round(R["share of right readings B"], 1), N["share of right readings"]["B"])
compare("share of right readings, people (one digit)", round(R["share of right readings people"], 1), N["share of right readings"]["people"])
for k in ("H1 any", "H1 well read", "H1 read by people", "H2"):
    compare(k + ", lead", 100 * R[k]["lead"], N[k]["value"])
    compare(k + ", two standard errors of sampling", 100 * R[k]["half"], N[k]["sampling"])
    compare(k + ", another paper", 100 * R[k]["another"], N[k]["another_paper"])
    compare(k + ", alloys", R[k]["alloys"], N[k]["alloys"])
compare("H3", 100 * R["H3"], N["H3"]["value"])
compare("H4", 100 * R["H4"]["lead"], N["H4"]["value"])
compare("H4, two standard errors of sampling", 100 * R["H4"]["half"], N["H4"]["sampling"])
d = N["disagree, all repeated alloys, four"]
compare("disagreement as read (one digit)", round(R["disagree as read"], 1), d["seen"])
compare("disagreement repaired (one digit)", round(R["disagree repaired"], 1), d["repaired"])
print("largest difference", round(worst, 4))
