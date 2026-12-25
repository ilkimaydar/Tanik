#!/usr/bin/env python3
"""Step 4b. What a third paper says, and why the three ways of the main comparison differ. Descriptions, no test: this program was written after the first half
of the alloys was opened and before the second.

usage: third.py COMPILED PREDICTIONS CHOSEN OUT [--halves 1 | 2 | 1,2]"""
import argparse
import csv
import json
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np

import common
from second_paper import agree, third

a = argparse.ArgumentParser()
for x in ("compiled", "predictions", "chosen", "out"):
    a.add_argument(x)
a.add_argument("--halves", default="1,2")
a.add_argument("--seal", default="SEAL.txt")
a = a.parse_args()
os.makedirs(a.out, exist_ok=True)
r = common.load(a.compiled, tuple(int(h) for h in a.halves.split(",")), a.seal)
place, winner, N = {k: n for n, k in enumerate(r.alloys)}, json.load(open(a.chosen))["winner"], {}


def classes(kind, name):
    """Rows of zeros and a one: the class that a predictor names; `the model` is the family that won the inner validation of the block."""
    s = np.full((len(r.alloys), 4), np.nan)
    with open(a.predictions, newline="") as f:
        for k, n, alloy, block, *v in list(csv.reader(f))[1:]:
            if k == kind and alloy in place and n == (winner[str(int(block.split()[1]) % 5)] if name == "the model" else name):
                s[place[alloy]] = np.eye(4)[int(np.argmax([float(x or 0) for x in v]))]
    return s


def percent(e):
    return {k: (round(100 * float(v), 2) if k not in ("alloys", "reports", "pairs", "papers") else int(v)) for k, v in e.items() if np.isscalar(v)}


def table(name, head, rows):
    with open(os.path.join(a.out, name + ".csv"), "w", newline="") as f:
        csv.writer(f).writerows([head] + rows)


q, pairs = r.share("four"), r.pairs()
q["S"] = agree.alike(q)
model, cast = classes("four", "the model"), classes("cast", "the model")
read = agree.Reading(q, r.p)

# --- which of two readers of the same report do the other papers on the alloy confirm?
rows = []
for x, y in (("A", "B"), ("A", "P")):
    for by, lab in (("AB", "any"), ("A", "A"), ("B", "B"), ("CM", "people")):
        try:
            e = third.judged(r, q, pairs, x, y, by)
        except (ValueError, IndexError, ZeroDivisionError):
            continue
        names = {"A": "A", "B": "B", "P": "people"}
        N[f"right readings, {names[y]} over {names[x]}, other papers read by {lab}"] = {k: round(float(v), 3) for k, v in e.items() if k in ("value", "low", "high", "first", "second", "alloys", "reports")}
        rows.append([names[x], names[y], lab, *(round(100 * float(e[k]), 1) for k in ("first", "second")), *(round(float(e[k]), 2) for k in ("value", "low", "high")), e["alloys"], e["reports"]])
table("judged_readers", ["first reader", "second reader", "other papers read by", "beyond chance with the first", "beyond chance with the second", "ratio second over first", "low", "high", "alloys", "reports"], rows)
ratio = third.judged(r, q, pairs, "A", "B", "AB")["value"]
told, tilt = third.weighed(q, r.p, ratio)
N["readers weighed by other papers"] = dict(ratio=round(ratio, 3), tilt=round(tilt, 3), A=round(100 * told.a, 1), B=round(100 * told.b, 1), people=round(100 * told.people, 1))
ends = {"A without error": agree.Reading(q, r.p, tilt=0), "B without error": agree.Reading(q, r.p, tilt=1), "readers weighed by other papers": told}

# --- one paper, the model and a third paper
rows = []
def believe(label, qs, rd, g, second="AB", **k):
    e = third.sides(r, qs, pairs, rd, g, second, **k)
    N.update({f"third paper, {label}: {w}": percent(v) for w, v in e.items()})
    one = e["the same class"]
    rows.append([label, *(round(100 * float(v[x]), 1) for v in e.values() for x in ("value", "half")), one["alloys"], one["reports"]])
believe("any paper", q, read, model)
believe("well-read paper", q, read, model, "AC")
believe("paper read by people", q, read, model, "CM")
believe("both cast, model told the state", r.share("four", "cast"), read, cast)
for w, x in ends.items():
    believe(f"any paper, {w}", q, x, model)
believe("any paper, as read", q, read, model, repair=False)
for n in ("nearest alloys", "refitted rule", "Omega and size"):
    believe(f"any paper, {n} in place of the model", q, read, classes("four", n))
table("whom_to_believe", ["the one paper", "the same class", "half width", "same: third paper confirms it", "half width", "different: third sides with the paper", "half width", "different: third sides with the model", "half width", "different: paper minus model", "half width", "alloys", "reports"], rows)

# --- the three ways on the same alloys
rows = []
def line(label, e):
    N[f"lead, {label}"] = percent(e)
    rows.append([label, *(round(100 * float(e[k]), 1) for k in ("value", "half", "low", "high", "another_paper", "right")), e["alloys"]])
    return e
for w, s in (("any", "AB"), ("well read", "AC"), ("read by people", "CM")):
    e = line(w, agree.lead(r, q, pairs, read, model, s))
    if s != "AB":
        on = np.zeros(len(r.alloys), bool)
        on[e["per_alloy"]["alloy"]] = True
        line(f"any, on the alloys of '{w}'", agree.lead(r, q, pairs, read, model, keep=on[r.a]))
    line(f"{w}, readers weighed by other papers", agree.lead(r, q, pairs, told, model, s))
table("same_alloys", ["the other paper", "lead", "half width", "low", "high", "another paper", "the model", "alloys"], rows)

# --- agreement of two papers by the states of their samples
rows = []
for x, y in (("cast", "cast"), ("heat", "heat"), ("powder", "powder"), ("cast", "heat"), ("cast", "powder"), ("heat", "powder")):
    qx, qy = r.share("four", x), r.share("four", y)
    def f(h):
        zx, zy = agree.repaired(qx, h, "AB"), agree.repaired(qy, h, "AB")
        t, v, i, j = agree.per_target(*pairs, zx, zy)
        alloy, rate = agree.over_alloys(r.a[t], v)
        used = np.unique(np.concatenate([i, j]))
        return *agree.mean_with_error(rate, agree.neighbours_by_paper(r.a[used], r.p[used], alloy)), dict(alloys=len(alloy), reports=len(t))
    e, raw = agree.with_reading(f, read), agree.with_reading(f, read, repair=False)
    N[f"two papers agree, {x} and {y}"] = percent(e) | {"seen": round(100 * raw["value"], 2)}
    rows.append([x, y, *(round(100 * v, 1) for v in (1 - raw["value"], raw["half"], 1 - e["value"], e["half"])), e["alloys"], e["reports"]])
table("pairs_of_states", ["state in one paper", "state in the other", "disagree as read", "half width", "disagree repaired", "half width", "alloys", "reports"], rows)
json.dump(N, open(os.path.join(a.out, "third.json"), "w"), indent=1, ensure_ascii=False)
