#!/usr/bin/env python3
"""Step 4c. Looked at after both halves of the alloys were opened. Descriptions, no test, and none of them was fixed beforehand.

lattice_and_further.csv   the lead for the lattice alone and for "a further phase, yes or no", in the three ways and at both ends of the readers
further_phase_by.csv      who tells best whether a paper reports a further phase: the model, neighbours, the published rule, always "no"
what_moves_H3.csv         reports to repeat: does the difference stay when readers, papers and alloys are chosen otherwise?
to_repeat.csv             the list for the laboratory: alloys that only one paper reports, ordered by the share that the model gives to the reported class
after.json                all numbers, and the question that comes before the furnace: is the report doubtful, or only its reading?

usage: after.py COMPILED PREDICTIONS CHOSEN OUT"""
import csv
import json
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np

import common
from second_paper import agree, alloys, phases

compiled, predictions, chosen, out = sys.argv[1:5]
winner, N = json.load(open(chosen))["winner"], {}
stored = list(csv.reader(open(predictions, newline="")))[1:]


def shares_of_the_model(r, kind, other=None):
    """Class shares of the family that won the inner validation of each block, or of another predictor."""
    place, s = {k: n for n, k in enumerate(r.alloys)}, np.full((len(r.alloys), 4), np.nan)
    for k, name, alloy, block, *v in stored:
        if k == kind and alloy in place and name == (other or winner[str(int(block.split()[1]) % 5)]):
            s[place[alloy]] = [float(x or 0) for x in v]
    return s


def named(s):
    g = np.full(s.shape, np.nan)
    ok = ~np.isnan(s[:, 0])
    g[ok] = np.eye(s.shape[1])[s[ok].argmax(1)]
    return g


def table(name, head, rows):
    with open(os.path.join(out, name + ".csv"), "w", newline="") as f:
        csv.writer(f).writerows([head] + rows)


percent = lambda e: {k: (int(v) if k in ("alloys", "reports", "pairs", "papers") else round(100 * float(v), 2)) for k, v in e.items() if np.isscalar(v)}
one = lambda *v: [round(100 * float(x), 1) for x in v]
ways, moves = [], []
for halves, where in (((2,), "second half"), ((1, 2), "all alloys")):
    r = common.load(compiled, halves)
    pairs, s = r.pairs(), shares_of_the_model(r, "four")
    model, cast = named(s), named(shares_of_the_model(r, "cast"))
    # --- the lattice alone, the further phase alone
    further = np.where(np.isnan(model[:, :1]), np.nan, np.eye(2)[(np.nan_to_num(model).argmax(1) == 3).astype(int)])
    for scheme, g in (("lattice", named(shares_of_the_model(r, "lattice"))), ("further", further)):
        q = r.share(scheme)
        for ends, tilt in (("equal readers", .5), ("A without error", 0), ("B without error", 1)):
            for way, second in (("any", "AB"), ("well read", "AC"), ("read by people", "CM")):
                e = agree.lead(r, q, pairs, agree.Reading(q, r.p, tilt=tilt), g, second)
                N[f"lead, {scheme}, {way}, {ends}, {where}"] = percent(e)
                ways.append([where, scheme, ends, way, *one(*(e[k] for k in ("value", "half", "low", "high", "another_paper", "right"))), e["alloys"]])
    # --- which report should be repeated: other readers, papers, alloys
    q = r.share("four")
    read, well = agree.Reading(q, r.p), agree.alike(q)
    def line(label, qs=q, w=well, rd=read, g=model, second="AB", **k):
        try:
            e = agree.confirmed(r, qs, pairs, rd, g, second, w, **k)
        except (ValueError, IndexError, ZeroDivisionError, FloatingPointError):
            return
        N[f"H3 variant, {label}, {where}"] = percent(e)
        moves.append([where, label, *one(*(e[k2] for k2 in ("value", "half", "low", "high", "rate_if_confirmed", "rate_if_contradicted"))), e["alloys"], e["reports"]])
    line("main result")
    line("confirmed by a well-read paper (A or people)", second="AC")
    line("confirmed by a paper read by people", second="CM")
    line("no repair of misreadings", repair=False)
    line("A without error", rd=agree.Reading(q, r.p, tilt=0))
    line("B without error", rd=agree.Reading(q, r.p, tilt=1))
    qc = r.share("four", "cast")
    line("both cast, model told the state", qs=qc, w=agree.alike(qc), g=cast)
    old = np.zeros(len(r.papers), bool)
    old[np.unique(r.p[~np.isnan(q["M"][:, 0])])] = True
    line("without papers of the development table", keep=~old[r.p])
    line("only papers after 2019", keep=(r.year > 2019)[r.p])
    machine = ~np.isnan(q["A"][:, 0]) | ~np.isnan(q["B"][:, 0])
    number = np.bincount(r.a[machine & ~r.review[r.p]], minlength=len(r.alloys))
    line("alloys with two to five papers", keep=((number >= 2) & (number <= 5))[r.a])
    line("alloys with six or more papers", keep=(number >= 6)[r.a])
    same = np.array([len({v for _, v in k}) == 1 for k in r.keys])
    line("equal parts", keep=same[r.a])
    line("other parts", keep=~same[r.a])
table("lattice_and_further", ["alloys", "question", "readers", "the other paper", "lead", "half width", "low", "high", "another paper", "the model", "number of alloys"], ways)
table("what_moves_H3", ["alloys", "variant", "difference inside a class", "half width", "low", "high", "confirmed if the model confirms", "confirmed if it contradicts", "number of alloys", "reports"], moves)

# --- all alloys: a further phase, yes or no
qf, rows = r.share("further"), []
on = agree.lead(r, q, pairs, read, model)["per_alloy"]["alloy"]
for name in ("the model", "nearest alloys", "Omega and size", "electrons alone", "always no"):
    g = np.tile([1., 0, 0, 0], (len(s), 1)) if name == "always no" else named(shares_of_the_model(r, "four", None if name == "the model" else name))
    yes = np.nan_to_num(g).argmax(1) == 3
    e = agree.lead(r, qf, pairs, agree.Reading(qf, r.p), np.eye(2)[yes.astype(int)])
    N[f"a further phase, yes or no: {name}"] = percent(e) | {"alloys for which it names one": int(yes[on].sum())}
    rows.append([name, *one(e["right"], e["right_half"], e["value"], e["low"], e["high"]), int(yes[on].sum()), e["alloys"]])
rows.append(["another paper", *one(e["another_paper"], e["another_paper_half"]), "", "", "", "", e["alloys"]])
table("further_phase_by", ["told by", "right", "half width", "minus another paper", "low", "high", "alloys for which it names a further phase", "number of alloys"], rows)

# --- all alloys: one paper only
z = agree.repaired(q, agree.NO_REPAIR, "AB")
u = np.nonzero(machine & ~r.review[r.p] & (number[r.a] == 1) & ~np.isnan(s[r.a, 0]) & (z.max(1) > .999))[0]
said, said_by_model = z[u].argmax(1), s[r.a[u]].argmax(1)
given = s[r.a[u], said]
rows = [[r.alloys[r.a[x]], phases.FOUR[c], round(float(g), 3), phases.FOUR[m], round(float(s[r.a[x], m]), 3), "".join(y for y in "AB" if not np.isnan(q[y][x, 0]))] for x, c, g, m in zip(u, said, given, said_by_model)]
table("to_repeat", ["alloy", "class reported by its only paper", "share that the model gives to it", "class that the model names", "its share", "read by"], sorted(rows, key=lambda x: (x[2], x[0])))
N["alloys with one paper and one class"] = len(u)
N["of them contradicted by the model"] = int((said != said_by_model).sum())
N["of them with a share below one tenth"] = int((given < .1).sum())
N["contradicted, class reported and class of the model"] = {f"{phases.FOUR[a]}, model {phases.FOUR[b]}": int(((said == a) & (said_by_model == b)).sum()) for a in range(4) for b in range(4) if a != b}

# --- all alloys: the report or its reading? reports that A and B both took down, one class each; every alloy the same weight
t = np.nonzero((np.nan_to_num(q["A"]).max(1) > .999) & (np.nan_to_num(q["B"]).max(1) > .999) & ~np.isnan(s[r.a, 0]) & ~r.review[r.p])[0]
a, b, m = q["A"][t].argmax(1), q["B"][t].argmax(1), s[r.a[t]].argmax(1)
w = 1 / np.bincount(r.a[t])[r.a[t]]
for x, y, lab, other in ((a, b, "A", "B"), (b, a, "B", "A")):
    for ok, word in ((x == m, "confirms"), (x != m, "contradicts")):
        N[f"reports of {lab} that the model {word}: {other} read another class"] = dict(percent=round(100 * float(np.average((x != y)[ok], weights=w[ok])), 1), reports=int(ok.sum()), alloys=len(set(r.a[t][ok])))
json.dump(N, open(os.path.join(out, "after.json"), "w"), indent=1, ensure_ascii=False)
