"""Rows behind yes_or_no.csv and another_paper.csv, one line for each ALLOY; with a KEY, running numbers stand in the place of the compositions (without them a row would tell which report the model contradicts).
Runs last_counts.py as it is, with a few lines more that keep the sums for each alloy; the four tables that it writes must be the stored ones.
  parts         for each alloy and each kind of second paper: does the second paper agree on whether there is a further phase, in three columns (at the measured shares of right readings, and with each of the two measured rates moved by one standard error);
                does it agree on the lattice, and is the model right on the lattice, for three ways to take out misreadings (h of its own; h of the main line; the same, and a chance reading that follows the four classes)
  third_judged  alloy, class, weight of the judged reports of this class; how much of it a third paper confirms, how much a second paper supports, how much both do (three columns each); the last four columns hold the second paper as it was recorded
  third_bonds   pairs of alloys that depend on each other because at least one paper reports both
Usage: make_last_rows.py last_counts.py STUDY_FOLDER FOLDER_WITH_THE_STORED_TABLES OUT_FOLDER [KEY.csv]"""
import csv, os, re, sys
PROGRAM, G, STORED, OUT = (os.path.abspath(x) for x in sys.argv[1:5]); KEY = {r["alloy"]: int(r["number"]) for r in csv.DictReader(open(sys.argv[5], newline=""))} if len(sys.argv) > 5 else None
os.makedirs(OUT + "/tables", exist_ok=True); s = open(PROGRAM, encoding="utf-8").read(); PARTS, THIRD, BONDS, KEEP = {}, [], [], {"f": [], "l": []}; RUN = {"test half, raw answers": "second", "all alloys, raw answers": "all"}; TEST = {"another paper": "H1 any", "a reliably read paper": "H1 well read", "a paper read by people": "H1 read by people"}; f8 = lambda x: repr(round(float(x), 8) + 0.0)      # noqa: E731
name = lambda a: KEY[a] if KEY else a      # noqa: E731


def sub(old, new):
    global s
    assert s.count(old) == 1, (s.count(old), old); s = s.replace(old, new)


def further(where, who, way):
    if who == "the model":
        r, a, _ = KEEP["f"][0]; assert len(KEEP["f"]) == 3
        for x, u in enumerate(a): PARTS[RUN[where], TEST[way], r.alloys[u]] = [[f8(k[2][x]) for k in KEEP["f"]], [], []]


def lattice(where, how, way):
    r, a, other, right = KEEP["l"]; assert len(a) == sum(k[:2] == (RUN[where], TEST[way]) for k in PARTS)
    for x, u in enumerate(a): p = PARTS[RUN[where], TEST[way], r.alloys[u]]; p[1].append(f8(other[x])); p[2].append(f8(right[x]))


def third(where, r, base, moved):
    import numpy as np
    P, Q = ([k[n][3] for k in (base, *moved)] for n in ("another paper", "another paper as recorded")); a = P[0]["a"]; near = base["another paper"][2]; assert len(P) == 3 and all((k["a"] == a).all() for k in P + Q)
    for who, (_, _, n, _) in base.items(): assert (n == near).all(), who
    W, T = (sum(P[0][k][:, side] for side in (0, 1)) for k in ("size", "hits")); T = [k["hits"].sum(1) for k in P]
    for k in P + Q: assert np.allclose(k["size"].sum(1), W, atol=1e-12)
    for k, m in zip(Q, T): assert np.allclose(k["hits"].sum(1), m, atol=1e-12) and np.allclose(k["size"], Q[0]["size"], atol=1e-12)
    for x, u in enumerate(a):
        for c in range(4):
            if W[c, x] > 0: THIRD.append([where, name(r.alloys[u]), "FBDO"[c], f8(W[c, x]), *(f8(m[c, x]) for m in T), *(f8(k["size"][c, 1, x]) for k in P), *(f8(k["hits"][c, 1, x]) for k in P), f8(Q[0]["size"][c, 1, x]), *(f8(k["hits"][c, 1, x]) for k in Q)])
    for x, y in zip(*np.nonzero(np.triu(near, 1))): BONDS.append([where, *(sorted if KEY else list)((name(r.alloys[a[x]]), name(r.alloys[a[y]])))])


m = re.search(r"(?m)^H = os\.path\.dirname\(.*$", s); s = s[:m.start()] + f"G, OUT = {G!r}, {OUT + '/tables'!r}" + s[m.end():]
sub("a, l = agree.over_alloys(r.a[t], same); ", "a, l = agree.over_alloys(r.a[t], same); KEEP['f'].append((r, a, l)); ")
sub("e = answers(r, q, free, read, yes, g, second); ", "KEEP['f'].clear(); e = answers(r, q, free, read, yes, g, second); further(where, who, way); ")
sub("\n    return 100 * float(agree.over_alloys(r.a[t], same)", "\n    KEEP['l'] = (r, *agree.over_alloys(r.a[t], same), agree.over_alloys(r.a[t], right)[1])\n    return 100 * float(agree.over_alloys(r.a[t], same)")
sub("o, right, n = lattice(r, free, h, base, second); ", "o, right, n = lattice(r, free, h, base, second); keep_lattice(where, how, way); ")
sub("return value, e, near, dict(alloys=len(a), ", "return value, e, near, dict(a=a, size=size, hits=hits, alloys=len(a), ")
sub("base, moved = sources(read.shares()), [sources(h) for h in read.moves]\n", "base, moved = sources(read.shares()), [sources(h) for h in read.moves]\n    keep_third(where, r, base, moved)\n")
exec(compile(s, "last_counts.py", "exec"), {"__name__": "__main__", "__file__": PROGRAM, "KEEP": KEEP, "further": further, "keep_lattice": lattice, "keep_third": third})
for n in ("yes_or_no", "both_forms", "another_paper", "alloy_kinds"):
    new, old = (list(csv.reader(open(f"{d}/{n}.csv", newline=""))) for d in (OUT + "/tables", STORED)); assert len(new) == len(old), n
    for a, b in zip(new, old): assert len(a) == len(b) and all(x == y or abs(float(x) - float(y)) < 1e-7 for x, y in zip(a, b)), (n, a, b)
    print(n, "equals the stored table,", len(new) - 1, "rows,", sum(a != b for a, b in zip(new, old)), "of them with another last digit")
three = lambda x: [x, x + ", first rate moved", x + ", second rate moved"]      # noqa: E731
WAYS = ("h of its own", "h of the main line", "h of the main line, chance reading of the four classes")
for n, head, rows in (("parts", ["run", "test", "alloy", *three("further phase, second paper agrees"), *("lattice, second paper agrees, " + w for w in WAYS), *("lattice, the model is right, " + w for w in WAYS)], [[a, b, name(c), *(y for x in v for y in x)] for (a, b, c), v in PARTS.items()]),
                      ("third_judged", ["where", "alloy", "class", "weight", *three("third confirms"), *three("second supports"), *three("both"), "second as recorded supports", *three("both, second as recorded")], THIRD), ("third_bonds", ["where", "alloy", "other alloy"], BONDS)):
    at = head.index("alloy"); order = {k: x for x, k in enumerate(dict.fromkeys(tuple(r[:at]) for r in rows))}
    if KEY: rows.sort(key=lambda r: (order[tuple(r[:at])], r[at], r[at + 1] if n == "third_bonds" else "FBDO".find(r[at + 1]) if n == "third_judged" else 0))
    with open(f"{OUT}/{n}.csv", "w", newline="") as f: w = csv.writer(f, lineterminator="\n"); w.writerow(head); w.writerows(rows)
    print(n, len(rows), "rows,", os.path.getsize(f"{OUT}/{n}.csv"), "bytes")
