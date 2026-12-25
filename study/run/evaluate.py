#!/usr/bin/env python3
"""Step 4. The four tests and the descriptive results, from the table of reports and the stored predictions.

usage: evaluate.py COMPILED PREDICTIONS CHOSEN OUT [--halves 1 | 1,2]"""
import argparse
import csv
import json
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np

import common
from second_paper import agree, alloys, phases, predictors

a = argparse.ArgumentParser()
a.add_argument("compiled")
a.add_argument("predictions")
a.add_argument("chosen")
a.add_argument("out")
a.add_argument("--halves", default="1,2")
a.add_argument("--seal", default="SEAL.txt")
a.add_argument("--draws", type=int, default=500)
a.add_argument("--stem", default="reports", help="'table' reads collection B from its table instead of its raw answers")
a = a.parse_args()
os.makedirs(a.out, exist_ok=True)
r = common.load(a.compiled, tuple(int(h) for h in a.halves.split(",")), a.seal, a.stem)
place = {k: n for n, k in enumerate(r.alloys)}
winner = json.load(open(a.chosen))["winner"]
N, T = {}, {}                                                                                 # single numbers and tables


def keep(key, e, where=""):
    """Stores an estimate in percent or points."""
    if isinstance(e, dict):
        N[key] = {k: round(100 * float(e[k]), 2) for k in ("value", "half", "low", "high", "sampling", "reading") if k in e}
        N[key].update({k: (int(e[k]) if k in ("alloys", "reports", "pairs", "papers") else round(100 * float(e[k]), 2)) for k in ("alloys", "reports", "pairs", "papers", "another_paper", "another_paper_half", "right", "right_half", "rate_if_confirmed", "rate_if_contradicted", "share_contradicted", "same", "other", "share") if k in e})
    else:
        N[key] = e if isinstance(e, (str, int, list, dict)) else round(float(e), 4)
    return e


def table(name, head, rows):
    with open(os.path.join(a.out, name + ".csv"), "w", newline="") as f:
        w = csv.writer(f)
        w.writerow(head)
        w.writerows(rows)


# --- predictions: rows of class shares; the model of a block is the family that won its inner validation
shares, part = {}, {}
with open(a.predictions, newline="") as f:
    for kind, name, alloy, p, *v in list(csv.reader(f))[1:]:
        if alloy in place:
            shares.setdefault((kind, name), np.full((len(r.alloys), 4), np.nan))[place[alloy]] = [float(x or 0) for x in v]
            part[place[alloy]] = p
for kind in ("four", "cast", "lattice"):
    s = np.full((len(r.alloys), 4), np.nan)
    for x, p in part.items():
        name = winner[str(int(p.split()[1]) % 5)]
        if (kind, name) in shares:
            s[x] = shares[kind, name][x]
    shares[kind, "the model"] = s
def named(kind, name):
    s = shares[kind, name]
    g = np.full(s.shape, np.nan)
    ok = ~np.isnan(s[:, 0])
    g[ok] = np.eye(s.shape[1])[s[ok].argmax(1)]
    return g
ORDER = ["the model"] + list(predictors.FAMILIES) + ["refitted rule"] + list(predictors.RULES) + ["commonest class"]
ORDER = [n for n in ORDER if ("four", n) in shares]
RULE = "Omega and size"

q = r.share("four")
free, related = r.pairs(), r.pairs(independent=False)
def foretold(pairs, kind):
    """Pairs of reports on alloys that have a prediction; all of them, except where the table of collection B brings alloys that its raw answers do not have."""
    m = ~np.isnan(shares[kind, "the model"][r.a[pairs[1]], 0])
    return tuple(x[m] for x in pairs)
q0 = r.share("further")
used = (~np.isnan(q0["A"][:, 0]) | ~np.isnan(q0["B"][:, 0]))[free[1]]
N["pairs without a prediction"] = int((used & np.isnan(shares["four", "the model"][r.a[free[1]], 0])).sum())
free, related = foretold(free, "four"), foretold(related, "four")
free_cast = foretold(free, "cast")
read = agree.Reading(q, r.p)
ends = {"A without error": agree.Reading(q, r.p, tilt=0), "B without error": agree.Reading(q, r.p, tilt=1)}      # all differences between A and B put on one of them
q["S"] = agree.alike(q)
h = read.shares()
model = named("four", "the model")
has = {c: ~np.isnan(q[c][:, 0]) for c in "ABCM"}
machine, people = has["A"] | has["B"], has["C"] | has["M"]
N["readers"] = {k: (None if v is None else [round(100 * v[0], 1), round(200 * v[1], 1), v[2]]) for k, v in read.rates.items()}
N["share of right readings"] = {"A": round(100 * float(read.a), 1), "B": round(100 * float(read.b), 1), "people": round(100 * float(read.people), 1)}
N["table"] = dict(lines=len(r.lines), units=len(r.a), alloys=len(r.alloys), papers=len(r.papers), units_A=int(has["A"].sum()), units_B=int(has["B"].sum()), units_C=int(has["C"].sum()), units_M=int(has["M"].sum()), reviews=int(r.review.sum()), pairs_with_common_author=len(r.common))

# --- H1: composition alone, any other paper; two stricter ways
WAYS = {"any": "AB", "well read": "AC", "read by people": "CM"}
H1 = {w: keep(f"H1 {w}", agree.lead(r, q, free, read, model, second=s)) for w, s in WAYS.items()}
one = H1["any"]
keep("another paper, four classes", dict(value=one["another_paper"], half=one["another_paper_half"], low=one["another_paper"] - one["another_paper_half"], high=one["another_paper"] + one["another_paper_half"], alloys=one["alloys"]))
N["H1 drawn papers"] = [round(100 * x, 2) for x in agree.draw_papers(r, q, free, read, model, draws=a.draws)]
first = agree.verdict(H1["any"]["low"], H1["any"]["high"], -.05)
E1 = {w: keep(f"H1 any, {w}", agree.lead(r, q, free, x, model)) for w, x in ends.items()}
sides = {w: e["value"] > -.05 for w, e in list(H1.items()) + list(E1.items())}
N["H1 outcome"] = first if first == "open" or all(v == (first == "held") for v in sides.values()) else "open"
N["H1 before the stricter ways"] = first
rows = []
for n in ORDER:
    e = keep(f"lead {n}", agree.lead(r, q, free, read, named("four", n)))
    rows.append([n, *(round(100 * e[k], 1) for k in ("right", "right_half", "value", "half", "low", "high")), e["alloys"]])
low_class, rates = agree.best_single_class(r, q, free, h)
rows.append(["always " + phases.FOUR[low_class], round(100 * rates[low_class], 1), "", round(100 * (rates[low_class] - one["another_paper"]), 1), "", "", "", one["alloys"]])
rows.append(["another paper", round(100 * one["another_paper"], 1), round(100 * one["another_paper_half"], 1), 0, "", "", "", one["alloys"]])
N["lower mark"] = [phases.FOUR[low_class], round(100 * rates[low_class], 1)]
N["highest possible rate"] = round(100 * agree.highest_rate(one["another_paper"], 4), 1)
table("predictors", ["predictor", "right", "half width", "minus another paper", "half width", "low", "high", "alloys"], rows)

# --- H2: both papers report the cast alloy
qc, mc = r.share("four", "cast"), named("cast", "the model")
H2 = keep("H2", agree.lead(r, qc, free_cast, read, mc))
N["H2 outcome"] = "held" if H2["high"] < 0 else "refuted" if H2["low"] > -.05 else "open"
N["H2 drawn papers"] = [round(100 * x, 2) for x in agree.draw_papers(r, qc, free_cast, read, mc, draws=a.draws)]
keep("H2 model without the state", agree.lead(r, qc, free_cast, read, model))
rows = [[n, *(round(100 * e[k], 1) for k in ("right", "value", "half", "low", "high")), e["alloys"]] for n in ["the model"] + list(predictors.FAMILIES) if ("cast", n) in shares for e in [agree.lead(r, qc, free_cast, read, named("cast", n))]]
rows += [[RULE, *(round(100 * e[k], 1) for k in ("right", "value", "half", "low", "high")), e["alloys"]] for e in [agree.lead(r, qc, free_cast, read, named("four", RULE))]]
table("predictors_cast", ["predictor", "right", "minus another paper", "half width", "low", "high", "alloys"], rows)

# --- H3: which report should be repeated
well = q["S"]                                                                                 # a misread report is contradicted by everybody, so only reports that two collections name alike are judged
by_people = np.where(has["C"][:, None], q["C"], q["M"])
wider = np.where(people[:, None], by_people, np.where(has["A"][:, None] & has["B"][:, None], q["S"], np.nan))
H3 = keep("H3", agree.confirmed(r, q, free, read, model, "AB", well))
N["H3 outcome"] = agree.verdict(H3["low"], H3["high"], 0, .10)
keep("H3 all classes together", agree.confirmed(r, q, free, read, model, "AB", well, within=False))
keep("H3 reports that people read, or two readers alike", agree.confirmed(r, q, free, read, model, "AB", wider))
rows = []
for n in ORDER[:-1]:
    try:
        e, f = (agree.confirmed(r, q, free, read, named("four", n), "AB", well, within=w) for w in (True, False))
        rows.append([n, *(round(100 * x, 1) for x in (e["value"], e["half"], f["value"], f["half"], f["rate_if_confirmed"], f["rate_if_contradicted"], f["share_contradicted"])), e["alloys"], e["reports"]])
    except (ZeroDivisionError, FloatingPointError, ValueError):
        pass
table("reports_to_repeat", ["predictor", "difference inside a class", "half width", "difference", "half width", "confirmed if the predictor confirms", "confirmed if it contradicts", "contradicted reports", "alloys", "reports"], rows)
keep("H3 any report", agree.confirmed(r, q, free, read, model, "AB", np.where(machine[:, None], agree.repaired(q, agree.NO_REPAIR, "AB"), np.nan)))

# the order in which reports should be repeated: smallest share that the model gives to the class of the report first
z = agree.repaired(q, h, "AB")
i, j = free
m = ~np.isnan(z[i, 0])
n = np.bincount(j[m], minlength=len(z))
others = np.stack([np.bincount(j[m], z[i[m], c], len(z)) for c in range(4)], 1) / np.maximum(n, 1)[:, None]      # what the other papers say about the alloy of each report
others[n == 0] = np.nan
t = np.nonzero((n > 0) & ~np.isnan(well[:, 0]))[0]
yes, w = (well[t] * others[t]).sum(1), 1 / np.bincount(r.a[t])[r.a[t]]
rows = []
for name in ["the model", "nearest alloys", "forest", "logistic regression"]:
    if ("four", name) not in shares:
        continue
    score = (well[t] * shares["four", name][r.a[t]]).sum(1)
    order = np.argsort(score, kind="stable")
    x, y = np.cumsum(w[order]) / w.sum(), np.cumsum((w * (1 - yes))[order]) / (w * (1 - yes)).sum()
    for g in np.linspace(.05, 1, 20):
        rows.append([name, round(g, 2), round(float(np.interp(g, x, y)), 4)])
    N[f"unconfirmed reports among the fifth with the smallest share, {name}"] = round(100 * float(np.interp(.2, x, y)), 1)
    if name == "the model":
        lo = np.interp(np.linspace(0, 1, 6), x, np.arange(len(x)))
        cut = np.searchsorted(x, np.linspace(0, 1, 6)[1:-1])
        T["fifths"] = [[k + 1, round(float(np.average(yes[o], weights=w[o])), 4), len(o), round(float(np.average(score[o], weights=w[o])), 4)] for k, o in enumerate(np.split(order, cut)) if len(o)]
table("fig6_order", ["predictor", "share of the reports repeated", "share of the unconfirmed reports found"], rows)
table("fig6_fifths", ["fifth", "confirmed by another paper", "reports", "mean share of the model"], T.get("fifths", []))

# --- H4: price of the state of processing
STATES = ("cast", "heat", "powder")
def lines(scheme):
    out = []
    for s in STATES:
        qs = r.share(scheme, s)
        ok = ~np.isnan(qs["A"][:, 0]) | ~np.isnan(qs["B"][:, 0])
        out += [(r.a[u], r.p[u], s, {c: qs[c][u] for c in "ABCM"}) for u in np.nonzero(ok)[0]]
    return out
okp = r.known & ~r.review
both_free = lambda x, y: okp[x] and okp[y] and (min(x, y), max(x, y)) not in r.common
L4 = lines("four")
H4 = keep("H4", agree.same_state(L4, both_free, read))
N["H4 outcome"] = agree.verdict(H4["low"], H4["high"], 0)

# --- Holm's correction for the three secondary tests
def two_sided(e, limit=0.0):
    return math.erfc(abs(e["value"] - limit) / max(e["half"] / 2, 1e-12) / 2 ** .5)
p = {"H2": two_sided(H2), "H3": two_sided(H3), "H4": two_sided(H4)}
held, still = {}, True
for n, name in enumerate(sorted(p, key=p.get)):
    still &= p[name] < .05 / (3 - n)
    held[name] = still
N["Holm"] = {k: dict(p=float(f"{p[k]:.3g}"), stands=bool(held[k])) for k in p}
for k in p:
    if N[f"{k} outcome"] == "held" and not held[k]:
        N[f"{k} outcome"] = "open"

# --- how often two papers disagree, and what repeats
rows = []
def disagree(name, scheme, second="AB", target="AB", state=None, use=None, pairs=None):
    qs = r.share(scheme, state)
    rd = agree.Reading(r.share(scheme), r.p)
    zero = np.zeros((len(r.alloys), qs["A"].shape[1]))
    try:
        e, raw = (agree.lead(r, qs, pairs or free, rd, zero, second, target, repair=x, keep=use) for x in (True, False))
    except (ValueError, IndexError, ZeroDivisionError):
        return
    if not e["alloys"]:
        return
    rows.append([name, scheme, round(100 * (1 - raw["another_paper"]), 1), round(100 * raw["another_paper_half"], 1), round(100 * (1 - e["another_paper"]), 1), round(100 * float(np.hypot(e["another_paper_half"], e["reading"])), 1), e["alloys"], e["reports"], e["pairs"]])
    N[f"disagree, {name}, {scheme}"] = dict(seen=rows[-1][2], seen_half=rows[-1][3], repaired=rows[-1][4], repaired_half=rows[-1][5], alloys=rows[-1][6])
per = np.bincount(r.a[np.unique(free[1][machine[free[1]] & machine[free[0]]])], minlength=len(r.alloys))
if True:
    for scheme in ("four", "lattice", "further"):
        disagree("all repeated alloys", scheme)
        for c in "AB":
            disagree(f"both read by {c}", scheme, c, c)
        disagree("one read by A, one by B", scheme, "A", "B")
        disagree("both read by people", scheme, "CM", "CM")
        disagree("both cast", scheme, state="cast")
        disagree("both annealed or worked", scheme, state="heat")
        disagree("both powder routes", scheme, state="powder")
        for lab, lo, hi in (("two papers", 2, 2), ("three to five papers", 3, 5), ("six to twenty papers", 6, 20), ("more than twenty papers", 21, 10 ** 9)):
            disagree(lab, scheme, use=((per >= lo) & (per <= hi))[r.a])
        same = np.array([len({v for _, v in k}) == 1 for k in r.keys])
        disagree("equal parts", scheme, use=same[r.a])
        disagree("other parts", scheme, use=~same[r.a])
        disagree("papers with an author in common", scheme, pairs=related)
        disagree("reports after 2019", scheme, use=(r.year > 2019)[r.p])
        disagree("reports up to 2019", scheme, use=((r.year > 0) & (r.year <= 2019))[r.p])
table("disagreement", ["pairs", "classes", "seen", "half width", "repaired", "half width", "alloys", "reports", "pairs of papers"], rows)

rows = []
for scheme, names in (("four", phases.FOUR), ("lattice", phases.LATTICE), ("further", phases.FURTHER)):
    qs = r.share(scheme)
    rd = agree.Reading(qs, r.p)
    J, J0 = agree.joint(r, qs, free, rd.shares()), agree.joint(r, qs, free, agree.NO_REPAIR)
    rows += [[scheme, "another paper", names[x], names[y], round(float(J[x, y]), 5), round(float(J0[x, y]), 5)] for x in range(len(names)) for y in range(len(names))]
    if scheme == "lattice":
        apart = [(x, y) for x in range(4) for y in range(4) if not set(names[x].replace("none", "")) & set(names[y].replace("none", "")) and not (names[x] == names[y] == "none")]
        N["no lattice family in common"] = dict(seen=round(100 * float(sum(J0[c] for c in apart)), 1), repaired=round(100 * float(sum(J[c] for c in apart)), 1))
    if scheme != "further":
        g = model if scheme == "four" else named("lattice", "the model")
        z1 = agree.repaired(qs, rd.shares(), "AB")
        t = np.unique(free[1][machine[free[1]] & machine[free[0]]])
        w = 1 / np.bincount(r.a[t])[r.a[t]] / len(set(r.a[t]))
        P = np.einsum("uc,ud,u->cd", z1[t], g[r.a[t]], w)
        rows += [[scheme, "the model", names[x], names[y], round(float(P[x, y]), 5), ""] for x in range(4) for y in range(4)]
        if scheme == "lattice":
            keep("lead lattice", agree.lead(r, qs, free, rd, g))
            keep("lead lattice, electrons alone", agree.lead(r, qs, free, rd, named("lattice", "electrons alone")))
    else:
        s = shares["four", "the model"]
        g = np.where(np.isnan(s[:, :1]), np.nan, np.eye(2)[(s.argmax(1) == 3).astype(int)])
        keep("lead further phase yes or no", agree.lead(r, qs, free, rd, g))
table("fig4_tables", ["classes", "against", "class of the report", "named", "share", "share as read"], rows)
rows = []
for who, g in (("another paper", None), ("the model", model), (RULE, named("four", RULE)), ("nearest alloys", named("four", "nearest alloys")) if ("four", "nearest alloys") in shares else ("", None)):
    for c, e in zip(phases.FOUR, agree.by_class(r, q, free, read, g) if who else []):
        rows.append([who, c, round(100 * e["value"], 1), round(100 * e["half"], 1), round(100 * e["share"], 1)])
        N[f"class {c}, {who}"] = [rows[-1][2], rows[-1][3]]
table("by_class", ["named by", "class of the report", "named alike", "half width", "share of the reports"], rows)
rows = []
for s in STATES:
    qs = r.share("four", s)
    for c, e in zip(phases.FOUR, agree.by_class(r, qs, free, read)):
        rows.append([s, c, round(100 * e["value"], 1), round(100 * e["half"], 1), round(100 * e["share"], 1)])
table("by_class_and_state", ["state of both", "class of the report", "named alike", "half width", "share of the reports"], rows)

# --- all other papers together, several papers
o = agree.others_together(r, q, free, h, model)
for k, v in (("all others minus one other", o["all_others"] - o["one_other"]), ("the model minus all others", o["prediction"] - o["all_others"]), ("the model minus one other, same alloys", o["prediction"] - o["one_repaired"])):
    x, se = agree.mean_with_error(v, o["near"])
    keep(k, dict(value=x, half=2 * se, low=x - 2 * se, high=x + 2 * se, alloys=len(v)))
N["three or more papers"] = {k: round(100 * float(o[k].mean()), 1) for k in ("all_others", "one_other", "one_repaired", "prediction")} | {"alloys": len(o["alloy"])}
rows = [[e["papers"], e["alloys"], round(100 * e["commonest"], 1), round(100 * e["one"], 1)] for e in agree.several_papers(r, q, free, h)]
table("several_papers", ["other papers", "alloys", "commonest class of them right", "one of them right"], rows)

# --- famous and rare alloys
num = np.bincount(r.a[machine & ~r.review[r.p]], minlength=len(r.alloys))
rows = []
for lab, lo, hi in (("one", 1, 1), ("two", 2, 2), ("three to five", 3, 5), ("six or more", 6, 10 ** 9)):
    who = np.nonzero((num >= lo) & (num <= hi))[0]
    for name in ("the model", "nearest alloys", "refitted rule", RULE):
        if ("four", name) in shares and len(who):
            e = agree.share_right(r, q, read, named("four", name), who)
            rows.append([lab, name, round(100 * e["value"], 1), round(100 * e["half"], 1), e["alloys"]])
            N[f"right on alloys with {lab} papers, {name}"] = [rows[-1][2], rows[-1][3], rows[-1][4]]
table("famous_and_rare", ["papers on the alloy", "predictor", "right", "half width", "alloys"], rows)

# --- what moves the lead of H1
rows = []
def line(label, *x, rd=read, g=model, **k):
    try:
        e = agree.lead(r, *x, rd, g, **k)
    except (ValueError, IndexError, ZeroDivisionError):
        return
    rows.append([label, *(round(100 * e[c], 1) for c in ("value", "half", "low", "high", "another_paper", "right")), e["alloys"]])
line("main result", q, free)
line("second report well read (A or people)", q, free, second="AC")
line("second report read by people", q, free, second="CM")
line("both reports read by A", q, free, second="A", target="A")
line("both reports read by B", q, free, second="B", target="B")
line("second report read by A, foretold report read by B", q, free, second="A", target="B")
line("second report read by B, foretold report read by A", q, free, second="B", target="A")
line("second report read alike by two collections, as read", q, free, second="S")
line("no repair of misreadings", q, free, repair=False)
for w, x in ends.items():
    line(f"{w}, all differences put on the other", q, free, rd=x)
for x in (.93, .97, 1.0):
    line(f"people set to right in {100 * x:.0f} of 100", q, free, rd=agree.Reading(q, r.p, people=x))
line("misreadings follow the table of A against B", q, free, rd=agree.Pattern(q))
usual = np.nanmean(agree.repaired(q, agree.NO_REPAIR, "AB"), 0)
line("misreadings fall on the usual classes", q, free, rd=agree.Reading(q, r.p, base=usual / usual.sum()))
if a.halves == "1,2":
    half = np.array([alloys.first_half(k) for k in r.keys])
    line("first half of the alloys", q, free, keep=half[r.a])
    line("second half of the alloys", q, free, keep=~half[r.a])
old = np.zeros(len(r.papers), bool)
old[np.unique(r.p[has["M"]])] = True
line("without papers of the development table", q, free, keep=~old[r.p])
size = np.bincount(r.p, minlength=len(r.papers))
line("without papers that report more than 20 alloys", q, free, keep=(size <= 20)[r.p])
line("only papers after 2019", q, free, keep=(r.year > 2019)[r.p])
line("only papers up to 2019", q, free, keep=((r.year > 0) & (r.year <= 2019))[r.p])
allp = tuple(np.concatenate([x, y]) for x, y in zip(free, related))
line("papers with an author in common count as well", q, allp)
line("equal parts", q, free, keep=same[r.a])
line("other parts", q, free, keep=~same[r.a])
line("rule on Omega and size, reports younger than the rule", q, free, g=named("four", RULE), keep=(r.year > 2012)[r.p])
line("rule on Omega and size, all reports", q, free, g=named("four", RULE))
if ("four", "nearest alloys") in shares:
    line("nearest alloys", q, free, g=named("four", "nearest alloys"))
table("what_moves_the_lead", ["variant", "lead", "half width", "low", "high", "another paper", "the predictor", "alloys"], rows)

# --- whom do the model and the other papers on the alloy believe where two readers of the same report differ?
rows = []
for x, y in (("A", "people"), ("B", "A"), ("B", "people")):
    qx, qy = q[x], (by_people if y == "people" else q[y])
    m = ~np.isnan(qx[:, 0]) & ~np.isnan(qy[:, 0]) & (np.nan_to_num(qx).max(1) == 1) & (np.nan_to_num(qy).max(1) == 1)
    d = m & (np.nan_to_num(qx).argmax(1) != np.nan_to_num(qy).argmax(1)) & ~np.isnan(model[r.a, 0])
    if d.any():
        o = d & ~np.isnan(others[:, 0])
        side = lambda v, w, g: round(100 * float((v[w] * g).sum(1).mean()), 1) if w.any() else ""
        rows.append([f"{x} and {y}", int(m.sum()), int(d.sum()), side(qx, d, model[r.a[d]]), side(qy, d, model[r.a[d]]), int(o.sum()), side(qx, o, others[o]), side(qy, o, others[o])])
table("readers_differ", ["readers of the same report", "read twice, one class each", "read differently", "model sides with the first", "model sides with the second", "of them with other papers", "another paper sides with the first", "another paper sides with the second"], rows)

# --- what the usual cleaning deletes: alloys whose reports carry more than one class
z0 = agree.repaired(q, agree.NO_REPAIR, "AB")
u = np.nonzero(machine & ~r.review[r.p])[0]
top = np.zeros((len(r.alloys), 4))
np.add.at(top, r.a[u], (z0[u] > 1e-9).astype(float))
several, conflict = np.bincount(r.a[u], minlength=len(r.alloys)) >= 2, (top > 0).sum(1) > 1
N["alloys with several papers"] = int(several.sum())
N["of them with more than one class"] = int((several & conflict).sum())
N["reports on alloys with more than one class"] = int(np.isin(r.a[u], np.nonzero(several & conflict)[0]).sum())
N["reports in all"] = len(u)

# --- the alloy of a drawing
eq = alloys.name(alloys.key(alloys.read_formula("AlCoCrFeNi")))
if eq in place:
    x = place[eq]
    table("fig1_reports", ["year", "reader", "state", "phases", "paper"], sorted([[int(r.year[r.papers.index(l[1])]), l[2], l[3], l[4], l[1]] for l in r.lines if l[0] == eq], key=str))
    N["model on AlCoCrFeNi"] = [round(float(v), 3) for v in shares["four", "the model"][x]]
table("per_alloy_H1", ["alloy", "another paper", "the model", "reports", "class named"], [[r.alloys[x], round(float(l), 4), round(float(v), 4), int(per[x]), phases.FOUR[int(np.nan_to_num(model[x]).argmax())]] for x, l, v in zip(one["per_alloy"]["alloy"], one["per_alloy"]["another"], one["per_alloy"]["right"])])
N["winner of the inner validation"] = winner
json.dump(N, open(os.path.join(a.out, "numbers.json"), "w"), indent=1, ensure_ascii=False)
for k in ("H1 any", "H1 well read", "H1 read by people", "H1 outcome", "H2", "H2 outcome", "H3", "H3 outcome", "H4", "H4 outcome", "Holm", "share of right readings"):
    print(k, N[k])
