"""The four tests, all predictors, both stricter ways, the look in time and the last counts once more, from the stored rows: one line for each number, PASS or FAIL. Some seconds.
A row is an alloy, given by a running number (results/rows, written by added_later/make_rows.py and make_last_rows.py; the rows of the look in time are the sums inside added_later/later_papers.py). No composition and no paper stands there: with them a row would say which report a
model contradicts, and that is no evidence against a paper. `sides.csv` holds for each alloy how often another paper names the class of a report, and the mean class shares of
these reports after the repair of misreadings; a predictor is right in the share of the class that it names. `judged.csv` holds the reports that two collections took down alike, summed for each alloy and class.
`later_judged.csv` holds the same for the look in time. `bonds.csv` and `later_bonds.csv` list pairs of alloys that one paper reports together: their values are not independent, so the standard errors count them jointly.
`parts.csv` holds how often another paper agrees on whether there is a further phase, and on the lattice alone; `third_judged.csv` and `third_bonds.csv` the reports that a third paper can judge if a second one takes the place of the model.
Every value stands there three times: with the measured shares of right readings, and with the two rates behind them moved by one standard error. This program shares no code with second_paper/.
Usage: python recount_from_alloys.py [--quiet]"""
import collections
import csv
import json
import math
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
CLASSES = "FBDO"                                                             # only fcc, only bcc, both, a further phase


def rows(name):
    with open(os.path.join(HERE, "results", "rows", name + ".csv"), encoding="utf-8", newline="") as f:
        return list(csv.reader(f))[1:]


def mean(v):
    return sum(v) / len(v)


def load():
    bonds = collections.defaultdict(list)
    for run, test, a, b in rows("bonds"):
        bonds[run, test].append((a, b))
    with open(os.path.join(HERE, "results", "rows", "named.csv"), encoding="utf-8", newline="") as f:
        named = list(csv.DictReader(f))
    return bonds, named


def error(influence, bonds):
    """standard error of a sum of influences: {number of an alloy: influence}; alloys that share a paper add their product"""
    own = sum(v * v for v in influence.values())
    both = own + 2 * sum(influence[a] * influence[b] for a, b in bonds if a in influence and b in influence)
    return math.sqrt(max(own, both))


def estimate(three, sampling):
    """three values: as measured, and with each rate of the readers moved by one standard error. Two standard errors make the interval."""
    v = three[0]
    half = 2 * math.hypot(sampling, math.hypot(three[1] - v, three[2] - v))
    return {"value": 100 * v, "half": 100 * half, "low": 100 * (v - half), "high": 100 * (v + half)}


def leads(run, bonds, named):
    """right predictions minus agreement with another paper"""
    by, out = collections.defaultdict(list), {}
    for r, test, alloy, n, *v in rows("sides"):
        if r == run:
            by[test].append((alloy, int(n), [float(x) for x in v]))
    say = {r["alloy"]: r for r in named}

    def lead(test, who):
        g = {a: CLASSES.index(say[a][who]) for a, _, _ in by[test]}
        diff = [{a: v[3 + 4 * m + g[a]] - v[m] for a, _, v in by[test]} for m in range(3)]
        n, middle = len(diff[0]), [mean(d.values()) for d in diff]
        e = estimate(middle, error({k: (x - middle[0]) / n for k, x in diff[0].items()}, bonds[run, test]))
        e.update(alloys=n, reports=sum(x for _, x, _ in by[test]), another_paper=100 * mean([v[0] for _, _, v in by[test]]), right=100 * mean([v[3 + g[a]] for a, _, v in by[test]]))
        for key, x in (("another_paper_half", {a: v[0] for a, _, v in by[test]}), ("right_half", {a: v[3 + g[a]] for a, _, v in by[test]})):
            m = mean(x.values())
            e[key] = 200 * error({k: (y - m) / n for k, y in x.items()}, bonds[run, test])
        return e
    for test in by:
        out[test] = lead(test, "the model" if test != "H2" else "the model, told that the alloy is cast")
    out["H2 model without the state"] = lead("H2", "the model")
    for who in list(named[0])[3:]:
        if not who.startswith("share ") and "cast" not in who:
            out["lead " + who] = lead("H1 any", who)
    low = {c: mean([v[3 + k] for _, _, v in by["H1 any"]]) for k, c in enumerate(CLASSES)}
    best = max(low, key=low.get)
    out["lower mark"] = [best, 100 * low[best]]
    agreement = out["H1 any"]["another_paper"] / 100
    out["highest possible rate"] = 100 * (1 / 4 + math.sqrt(3 / 4 * max(agreement - 1 / 4, 0)))      # nearest neighbour bound of Cover and Hart, 1967
    return out


def gap(J, bonds, within=True):
    """are reports that a source contradicts confirmed less often than reports of the same class that it supports? J: (alloy, class, weight, confirmed three times, supported)"""
    def value(m):
        size, hits = collections.Counter(), collections.Counter()
        for _, c, w, h, yes in J:
            size[c, yes] += w
            hits[c, yes] += h[m]
        if not within:
            s, b = ({y: sum(t[c, y] for c in CLASSES) for y in (True, False)} for t in (size, hits))
            return b[True] / s[True] - b[False] / s[False], {(c, y): (1 / s[y], b[y] / s[y]) for c in CLASSES for y in (True, False)}
        both = {c: min(size[c, True], size[c, False]) for c in CLASSES}
        both = {c: x for c, x in both.items() if x > 0}
        rate = {(c, y): hits[c, y] / size[c, y] for c in both for y in (True, False)}
        return sum(x * (rate[c, True] - rate[c, False]) for c, x in both.items()) / sum(both.values()), {(c, y): (both[c] / sum(both.values()) / size[c, y], rate[c, y]) for c in both for y in (True, False)}
    three, parts = [value(m)[0] for m in range(3)], value(0)[1]
    influence = collections.defaultdict(float)
    for a, c, w, h, yes in J:
        influence[a] += 0.0
        if (c, yes) in parts:
            share, rate = parts[c, yes]
            influence[a] += (1 if yes else -1) * share * (h[0] - rate * w)
    e = estimate(three, error(influence, bonds))
    s = {y: sum(w for _, _, w, _, yes in J if yes == y) for y in (True, False)}
    b = {y: sum(h[0] for _, _, _, h, yes in J if yes == y) for y in (True, False)}
    e.update(alloys=len(influence), rate_if_confirmed=100 * b[True] / s[True], rate_if_contradicted=100 * b[False] / s[False], share_contradicted=100 * s[False] / (s[True] + s[False]))
    return e, three, influence


def confirmed(run, bonds, named, within=True):
    say = {r["alloy"]: r["the model"] for r in named}
    return gap([(a, c, float(w), [float(x) for x in h], say[a] == c) for r, a, c, w, *h in rows("judged") if r == run], bonds[run, "H3"], within)[0]


def later_rows():
    J, bonds = collections.defaultdict(list), collections.defaultdict(list)
    for where, line, a, c, side, w, *h in rows("later_judged"):
        J[where, line].append((a, c, float(w), [float(x) for x in h], side == "1"))
    for where, line, a, b in rows("later_bonds"):
        bonds[where, line].append((a, b))
    return J, bonds


def later():
    """the look in time: a report is judged by papers of later years alone, and the source has learned from the papers up to its year, or from all"""
    (J, bonds), out, kept = later_rows(), {}, {}
    for (where, line), v in J.items():
        e, three, influence = gap(v, bonds[where, line])
        kept[where, line] = three, influence
        out.update({f"later: {where}: {line}: {k}": x for k, x in (("gap", e["value"]), ("low", e["low"]), ("high", e["high"]), ("alloys", e["alloys"]), ("rate_contradicted", e["rate_if_contradicted"]), ("rate_supported", e["rate_if_confirmed"]), ("share_contradicted", e["share_contradicted"]))})
    for where in {w for w, _ in J}:                                          # the model minus the vote on the same reports
        (t1, i1), (t2, i2) = kept[where, "E later papers, the model up to the year"], kept[where, "C later papers, vote up to the year"]
        e = estimate([x - y for x, y in zip(t1, t2)], error({a: i1[a] - i2[a] for a in i1}, bonds[where, "E later papers, the model up to the year"]))
        out.update({f"later: {where}: model minus vote: {k}": e[k] for k in ("low", "high")} | {f"later: {where}: model minus vote: difference": e["value"]})
    return out


def both_forms():
    """the gap of the model on the alloys that both forms of collection B judge, and on the alloys that one form judges alone"""
    (J, bonds), out = later_rows(), {}
    for half in ("test half", "all alloys"):
        on = {form: {x[0] for x in J[f"{half}, {form}", "the model"]} for form in ("raw answers", "published table")}
        for form, other in (("raw answers", "published table"), ("published table", "raw answers")):
            for part, keep in (("all alloys of the form", on[form]), ("alloys judged in both forms", on[form] & on[other]), ("alloys judged in this form only", on[form] - on[other])):
                v = [x for x in J[f"{half}, {form}", "the model"] if x[0] in keep]
                yes, no = (sum(x[2] for x in v if x[4] == y) for y in (True, False))
                e = {"alloys": len(keep), "rate_supported": 100 * sum(x[3][0] for x in v if x[4]) / yes, "share_contradicted": 100 * no / (yes + no)}
                if no:                                                        # without a contradicted report there is no gap
                    g = gap(v, bonds[f"{half}, {form}", "the model"])[0]
                    e.update(gap=g["value"], low=g["low"], high=g["high"], rate_contradicted=g["rate_if_contradicted"])
                out.update({f"both forms: {half}, {form}: {part}: {k}": x for k, x in e.items()})
    return out


def parts_of_a_class(bonds, named):
    """is there a further phase, and which lattice: right answers of a source minus agreement with another paper. Misreadings are taken out with the four classes of the tests, a chance of one quarter each; then the first
    three are added up against the last one. For the lattice the means stand here for three ways to take misreadings out; the first treats fcc, bcc, both and neither as four classes of their own."""
    say, sides, by, out = {r["alloy"]: r for r in named}, {}, collections.defaultdict(list), {}
    for run, test, alloy, _, *v in rows("sides"):
        sides[run, test, alloy] = [float(x) for x in v[3:]]
    for run, test, alloy, *v in rows("parts"):
        by[run, test].append((alloy, [float(x) for x in v]))
    beside = {"H1 any": "another paper", "H1 well read": "a reliably read paper", "H1 read by people": "a paper read by people"}
    ways = ("1/4 each, h of its own", "1/4 each, h of the main line", "chance reading of the four classes, h of the main line")
    for (run, test), R in by.items():
        where = {"second": "test half, raw answers", "all": "all alloys, raw answers"}[run]
        for who, column in (("the model", "the model"), ("nearest alloys", "nearest alloys"), ("best published rule", "Omega and size"), ("always none", None)):
            right = []
            for m in range(3):
                z = {a: sides[run, test, a][4 * m:4 * m + 4] for a, _ in R}
                right.append({a: x[3] if column and say[a][column] == "O" else x[0] + x[1] + x[2] for a, x in z.items()})
            diff = [{a: right[m][a] - v[m] for a, v in R} for m in range(3)]
            middle = [mean(d.values()) for d in diff]
            e = estimate(middle, error({a: (x - middle[0]) / len(R) for a, x in diff[0].items()}, bonds[run, test]))
            e = {"alloys": len(R), "right": 100 * mean(right[0].values()), "other_paper": 100 * mean([v[0] for _, v in R]), "lead": e["value"], "low": e["low"], "high": e["high"]}
            out.update({f"further phase: {where}: {who}: {beside[test]}: {k}": x for k, x in e.items()})
        for k, way in enumerate(ways):
            other, model = 100 * mean([v[3 + k] for _, v in R]), 100 * mean([v[6 + k] for _, v in R])
            out.update({f"lattice: {where}: {way}: {beside[test]}: {q}": x for q, x in (("alloys", len(R)), ("right", model), ("other_paper", other), ("lead", model - other))})
    return out


def third_paper(named):
    """a second paper in the place of the model, a third one as the judge. A second paper supports a class with its share after the repair of misreadings and contradicts it with the rest; the model and the others name one class"""
    say, by, bonds, out = {r["alloy"]: r for r in named}, collections.defaultdict(list), collections.defaultdict(list), {}
    for where, a, c, *v in rows("third_judged"):
        by[where].append((a, c, [float(x) for x in v]))
    for where, a, b in rows("third_bonds"):
        bonds[where].append((a, b))

    def split(R, who, m):
        """alloy, class, then for both sides the weight and what a third paper confirms"""
        for a, c, v in R:
            w, third = v[0], v[1 + m]
            if who == "another paper":
                yes, both = v[4 + m], v[7 + m]
            elif who == "another paper as recorded":
                yes, both = v[10], v[11 + m]
            else:
                named_so = say[a][{"best published rule": "Omega and size"}.get(who, who)] == c
                yes, both = w * named_so, third * named_so
            yield a, c, {True: (yes, both), False: (w - yes, third - both)}

    for where, R in by.items():
        kept, alloys = {}, {a for a, _, _ in R}
        for who in ("another paper", "the model", "nearest alloys", "best published rule", "another paper as recorded"):
            three = []
            for m in range(3):
                S, H = collections.Counter(), collections.Counter()
                for _, c, x in split(R, who, m):
                    for side, (w, h) in x.items():
                        S[c, side] += w
                        H[c, side] += h
                least = {c: min(S[c, True], S[c, False]) for c in CLASSES}
                least = {c: x / sum(y for y in least.values() if y > 0) for c, x in least.items() if x > 0}
                rate = {(c, side): H[c, side] / S[c, side] for c in least for side in (True, False)}
                three.append(sum(x * (rate[c, True] - rate[c, False]) for c, x in least.items()))
                if m == 0:
                    influence = dict.fromkeys(alloys, 0.0)
                    for a, c, x in split(R, who, 0):
                        if c in least:
                            influence[a] += least[c] * sum((1 if side else -1) * (h - rate[c, side] * w) / S[c, side] for side, (w, h) in x.items())
                    total = {side: (sum(S[c, side] for c in CLASSES), sum(H[c, side] for c in CLASSES)) for side in (True, False)}
            e, kept[who] = estimate(three, error(influence, bonds[where])), (three, influence)
            e = {"alloys": len(alloys), "gap": e["value"], "low": e["low"], "high": e["high"], "rate_contradicted": 100 * total[False][1] / total[False][0], "rate_supported": 100 * total[True][1] / total[True][0], "share_contradicted": 100 * total[False][0] / (total[True][0] + total[False][0])}
            out.update({f"third paper: {where}: {who}: {k}": x for k, x in e.items()})
        for who in ("another paper", "another paper as recorded"):
            (t1, i1), (t2, i2) = kept["the model"], kept[who]
            e = estimate([x - y for x, y in zip(t1, t2)], error({a: i1[a] - i2[a] for a in alloys}, bonds[where]))
            out.update({f"third paper: {where}: the model minus {who}: {k}": x for k, x in (("alloys", len(alloys)), ("gap", e["value"]), ("low", e["low"]), ("high", e["high"]))})
    return out


def state(run, bonds):
    """agreement of two papers in the same state of processing minus agreement in another state"""
    R = [(a, [float(x) for x in v]) for r, a, *v in rows("state") if r == run]
    three = [mean([v[2 * m] - v[2 * m + 1] for _, v in R]) for m in range(3)]
    e = estimate(three, error({a: (v[0] - v[1] - three[0]) / len(R) for a, v in R}, bonds[run, "H4"]))
    e.update(alloys=len(R), same=100 * mean([v[0] for _, v in R]), other=100 * mean([v[1] for _, v in R]))
    return e


def outcomes(N):
    """the rules of the plan"""
    ways = [N[k]["value"] > -5 for k in ("H1 any", "H1 well read", "H1 read by people", "H1 any, A without error", "H1 any, B without error")]
    e = N["H1 any"]
    first = "held" if e["low"] > -5 else "refuted" if e["high"] < -5 else "open"
    out = {"H1 before the stricter ways": first, "H1 outcome": first if first == "open" or all(w == (first == "held") for w in ways) else "open"}
    out["H2 outcome"] = "held" if N["H2"]["high"] < 0 else "refuted" if N["H2"]["low"] > -5 else "open"
    out["H3 outcome"] = "held" if N["H3"]["low"] > 0 else "refuted" if N["H3"]["high"] < 10 else "open"
    out["H4 outcome"] = "held" if N["H4"]["low"] > 0 else "refuted" if N["H4"]["high"] < 0 else "open"
    p = {k: math.erfc(abs(N[k]["value"]) / (N[k]["half"] / 2) / math.sqrt(2)) for k in ("H2", "H3", "H4")}
    still = {}
    for n, k in enumerate(sorted(p, key=p.get)):                              # Holm's correction for the three tests beside the main one
        still[k] = p[k] < .05 / (3 - n) and all(still.values())
        if out[k + " outcome"] == "held" and not still[k]:
            out[k + " outcome"] = "open"
    out.update({f"{k} p": v for k, v in p.items()})
    return out


def count():
    bonds, named = load()
    got = {}
    for run in ("second", "first", "all"):
        N = leads(run, bonds, named)
        N["H3"], N["H3 all classes together"], N["H4"] = confirmed(run, bonds, named), confirmed(run, bonds, named, within=False), state(run, bonds)
        N.update(outcomes(N))
        for k, v in N.items():
            for q, x in v.items() if isinstance(v, dict) else [("", v)]:
                got[f"{run}: {k}{': ' + q if q else ''}"] = x
    got.update(later())
    got.update(both_forms())
    got.update(parts_of_a_class(bonds, named))
    got.update(third_paper(named))
    with open(os.path.join(HERE, "results", "rows", "judged.csv"), encoding="utf-8", newline="") as f:      # reports in the order of their share, by fifths
        share = {(r["alloy"], c): float(r["share " + c]) for r in named for c in CLASSES}
        J = sorted((share[r["alloy"], r["class"]], float(r["weight"]), float(r["confirmed"])) for r in csv.DictReader(f) if r["run"] == "all")
    whole, seen, fifth = sum(w for _, w, _ in J), 0.0, [[0.0, 0.0] for _ in range(5)]
    for _, w, h in J:                                                         # a group of equal reports can lie on both sides of a border: it is divided
        left = w
        while left > 1e-12:
            k = min(4, int(5 * seen / whole + 1e-9))
            part = min(left, (k + 1) * whole / 5 - seen) if k < 4 else left
            fifth[k][0], fifth[k][1], seen, left = fifth[k][0] + part, fifth[k][1] + h * part / w, seen + part, left - part
    got.update({f"all: fifth {k + 1} of the reports, confirmed": 100 * h / w for k, (w, h) in enumerate(fifth)})
    return got


def main():
    got, bad, quiet = count(), [], "--quiet" in sys.argv
    with open(os.path.join(HERE, "results", "numbers.json"), encoding="utf-8") as f:
        N = json.load(f)
    for x in N:
        a, b = got.get(x["key"]), x["value"]
        near = x.get("within", 0.0051)                                        # stored with two decimals
        good = a is not None and (a == b if isinstance(b, str) else a[0] == b[0] and abs(a[1] - b[1]) <= .051 if isinstance(b, list) else abs(a - b) <= near + 1e-9)
        if not good:
            bad.append(x["key"])
        if not quiet or not good:
            print("PASS" if good else "FAIL", x["key"], b if good else f"stored {b}, counted here {a}")
    print(f"{len(N) - len(bad)} of {len(N)} numbers agree" + (": FAIL " + "; ".join(bad[:6]) if bad else ""))
    return 1 if bad else 0


if __name__ == "__main__":
    sys.exit(main())
