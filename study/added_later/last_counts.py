"""last_counts.py: the last counts. No test of the plan; the definitions were written down before the first count (plans/README.md).

yes_or_no      is there a further phase, and which lattice: the rule of the four tests (four classes, chance 1/4 each, h of the main line) in place of a rule of its own
both_forms     the gap of the model on the alloys that the raw answers and the published table of the Chizhevskiy collection both judge, and on the alloys of one form only
another_paper  the gap of a second paper, judged by a third one, and the gap of the model on the same reports and the same third papers
alloys         what the alloys of the table consist of: several papers, one paper with one class, and the rest

Uses the programs of the study (this folder) as they are. Writes results/later/{yes_or_no,both_forms,another_paper,alloy_kinds}.csv. Usage: python3 -B added_later/last_counts.py"""
import csv, json, os, sys
H = os.path.dirname(os.path.abspath(__file__)); G = os.path.join(H, ".."); OUT = os.path.abspath(os.path.join(H, "..", "results", "later"))
sys.path[:0] = [os.path.join(G, "run"), G]; os.chdir(G)
import numpy as np
import common
from second_paper import agree
WIN = json.load(open("predictions/chosen.json"))["winner"]; NAMED = {"the model": {}, "nearest alloys": {}, "best published rule": {}, "lattice": {}}
for kind, name, alloy, p, *v in list(csv.reader(open("predictions/predictions.csv", newline="")))[1:]:
    c = int(np.argmax([float(x or 0) for x in v]))
    if kind == "four" and name == WIN[str(int(p.split()[1]) % 5)]: NAMED["the model"][alloy] = c
    if kind == "lattice" and name == WIN[str(int(p.split()[1]) % 5)]: NAMED["lattice"][alloy] = c
    if kind == "four" and name in ("nearest alloys", "Omega and size"): NAMED["nearest alloys" if name[0] == "n" else "best published rule"][alloy] = c
FORMS = [("test half, raw answers", (2,), "reports"), ("test half, published table", (2,), "table"), ("all alloys, raw answers", (1, 2), "reports"), ("all alloys, published table", (1, 2), "table")]


def write(name, head, rows):
    with open(os.path.join(OUT, name + ".csv"), "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f); w.writerow(head); w.writerows([[repr(round(x, 9)) if isinstance(x, float) else x for x in r] for r in rows])
    for r in rows: print(name, "|", *(f"{x:.2f}" if isinstance(x, float) else x for x in r), flush=True)


def load(halves, stem):
    r = common.load("compiled", halves, "SEAL.txt", stem); q = r.share("four"); free = r.pairs()
    ok = np.array([a in NAMED["the model"] for a in r.alloys])[r.a[free[1]]]; free = tuple(x[ok] for x in free)
    return r, q, free, agree.Reading(q, r.p), agree.alike(q)


def classes(r, who, k=4): return np.eye(k)[[NAMED[who].get(a, 0) for a in r.alloys]]


# ---- 1. a further phase, yes or no, and the lattice, by the rule of the four tests
def answers(r, q, free, read, merge, guess, second, state=None):
    """agree.lead with answers that are sums of the four classes: merge (4 x answers); guess: one row of answers for every alloy"""
    i, j = free
    def f(h):
        z2, z1 = agree.repaired(q, h, second) @ merge, agree.repaired(q, h, "AB") @ merge
        t, same, i2, j2 = agree.per_target(i, j, z2, z1); right = (z1[t] * guess[r.a[t]]).sum(1)
        a, l = agree.over_alloys(r.a[t], same); _, p = agree.over_alloys(r.a[t], right)
        used = np.unique(np.concatenate([i2, j2])); near = agree.neighbours_by_paper(r.a[used], r.p[used], a)
        value, se = agree.mean_with_error(p - l, near); return value, se, dict(alloys=len(a), other=float(l.mean()), right=float(p.mean()))
    return agree.with_reading(f, read)


def lattice(r, free, h, base, second):
    """the same for the lattice, whose answers are not sums of the four classes: its own vectors, but h of the main line and any chance reading"""
    q, (i, j) = r.share("lattice"), free; fix = lambda readers: agree.repaired(q, h, readers, base); z2, z1 = fix(second), fix("AB"); guess = classes(r, "lattice")
    t, same, *_ = agree.per_target(i, j, z2, z1); right = (z1[t] * guess[r.a[t]]).sum(1)
    return 100 * float(agree.over_alloys(r.a[t], same)[1].mean()), 100 * float(agree.over_alloys(r.a[t], right)[1].mean()), len(np.unique(r.a[t]))


WAYS = (("another paper", "AB"), ("a reliably read paper", "AC"), ("a paper read by people", "CM")); rows = []
for where, halves, stem in (FORMS[0], FORMS[2]):
    r, q, free, read, well = load(halves, stem); yes = np.array([[1., 0], [1, 0], [1, 0], [0, 1]])
    for who in ("the model", "nearest alloys", "best published rule", "always none"):
        g = np.tile([1., 0], (len(r.alloys), 1)) if who == "always none" else classes(r, who) @ yes
        for way, second in WAYS:
            e = answers(r, q, free, read, yes, g, second); rows.append([where, "further phase", who, way, e["alloys"], *(100 * e[k] for k in ("right", "other", "value", "low", "high"))])
    four = answers(r, q, free, read, np.eye(4), classes(r, "the model"), "AB"); e = agree.lead(r, q, free, read, classes(r, "the model")); assert abs(four["value"] - e["value"]) < 1e-12 and abs(four["low"] - e["low"]) < 1e-12
    x = r.share("lattice"); m = agree.repaired(x, agree.NO_REPAIR, "AB"); t = np.unique(free[1]); w = 1 / np.bincount(r.a[t])[r.a[t]]; far = agree.repaired(q, agree.NO_REPAIR, "AB")[t, 3]; ok = ~np.isnan(far)
    among = (m[t][ok] * (w * far)[ok, None]).sum(0); among = among / among.sum(); follow = np.array([.25, .25, .25, 0]) + among / 4            # lattices of the reports with a further phase
    for how, base, h in (("1/4 each, h of its own", None, agree.Reading(x, r.p).shares()), ("1/4 each, h of the main line", None, read.shares()), ("chance reading of the four classes, h of the main line", follow, read.shares())):
        for way, second in WAYS:
            o, right, n = lattice(r, free, h, base, second); rows.append([where, "lattice, " + how, "the model", way, n, right, o, right - o, "", ""])
write("yes_or_no", ["where", "question", "source", "beside", "alloys", "right", "other_paper", "lead", "low", "high"], rows)


# ---- 2. the gap on alloys that both forms of the Chizhevskiy collection judge
def judged(r, q, free, well):
    """units that the gap test judges"""
    z = agree.repaired(q, agree.NO_REPAIR, "AB"); i, j = free; return np.unique(j[~np.isnan(z[i, 0]) & ~np.isnan(well[j, 0])])


rows = []
for a, b in ((0, 1), (2, 3)):
    have = [load(*FORMS[x][1:]) for x in (a, b)]; units = [judged(r, q, free, well) for r, q, free, read, well in have]; on = [{r.alloys[x] for x in r.a[u]} for (r, *_), u in zip(have, units)]
    name = lambda r, u: {(r.alloys[r.a[x]], r.papers[r.p[x]]): x for x in u}; same = [name(have[k][0], units[k]) for k in (0, 1)]; shared = set(same[0]) & set(same[1])
    print(FORMS[a][0].split(",")[0], "| judged reports in both forms", len(shared), "of", len(same[0]), "and", len(same[1]), "| with the same classes", sum(bool((np.abs(have[0][4][same[0][k]] - have[1][4][same[1][k]]) < 1e-9).all()) for k in shared))
    for (r, q, free, read, well), u, form in zip(have, units, (FORMS[a][0], FORMS[b][0])):
        for part, keep in (("all alloys of the form", on[0] | on[1]), ("alloys judged in both forms", on[0] & on[1]), ("alloys judged in this form only", on[0] ^ on[1])):
            k = np.array([x in keep for x in r.alloys])[r.a]; t = u[k[u]]; guess = classes(r, "the model"); right = well[t].argmax(1) == guess[r.a[t]].argmax(1); whole = well[t].max(1) > 1 - 1e-9
            try: e = agree.confirmed(r, q, free, read, guess, "AB", well, keep=k); assert e["reports"] == len(t); got = [100 * e[x] for x in ("value", "low", "high", "rate_if_contradicted", "rate_if_confirmed", "share_contradicted")]
            except (ValueError, ZeroDivisionError, FloatingPointError): got = [""] * 6
            rows.append([form, part, len(set(r.a[t])), len(t), int((whole & ~right).sum()), len(set(r.a[t][whole & ~right])), int((whole & right).sum()), len(set(r.a[t][whole & right])), int((~whole).sum()), *got])
write("both_forms", ["where", "part", "alloys", "reports", "contradicted", "contradicted_alloys", "supported", "supported_alloys", "divided", "gap", "low", "high", "rate_contradicted", "rate_supported", "share_contradicted"], rows)


# ---- 3. a second paper as the source, a third one as the judge
def triples(r, q, free, well, h, corrected=True, second="AB"):
    """for every judged report with a second and a third paper: (units, for each class: share of second papers that support it, the same with a third paper that confirms, a third paper confirms)"""
    z, y = agree.repaired(q, h, "AB"), agree.repaired(q, h if corrected else agree.NO_REPAIR, second); i, j = free; ok = ~np.isnan(z[i, 0]) & ~np.isnan(well[j, 0]); i, j = i[ok], j[ok]
    seen = r.known[r.p] & ~r.review[r.p]; out, order = [], np.argsort(j, kind="stable"); i, j = i[order], j[order]; start = np.searchsorted(j, np.unique(j)); used = set()
    kin = {}
    for x, v in r.common: kin.setdefault(x, set()).add(v); kin.setdefault(v, set()).add(x)
    for lo, hi in zip(start, np.append(start[1:], len(j))):
        o = i[lo:hi]; assert seen[o].all(); place = {p: n for n, p in enumerate(r.p[o])}; free2 = np.ones((len(o), len(o))); np.fill_diagonal(free2, 0)
        for p, n in place.items():
            for v in kin.get(p, ()):
                if v in place: free2[n, place[v]] = 0
        free2[np.isnan(y[o, 0])] = 0                                                                       # rows: second papers, columns: third papers
        n = free2.sum(1); s = n > 0
        if not s.any(): continue
        third = free2[s] @ z[o] / n[s][:, None]; sup = y[o][s]; out.append((j[lo], sup.mean(0), (sup * third).mean(0), third.mean(0))); used.update(o[s]); used.update(o[(free2[s] > 0).any(0)])
    return np.array([x[0] for x in out]), *(np.array([x[k] for x in out]) for k in (1, 2, 3)), np.array(sorted(used))


def gap(r, well, t, sup, both, third, used):
    """the gap of the third test from shares of support; alloys weigh one, their judged reports alike"""
    a, inv = np.unique(r.a[t], return_inverse=True); w = 1 / np.bincount(inv)[inv]; size, hits = np.zeros((4, 2, len(a))), np.zeros((4, 2, len(a)))
    for c in range(4):
        v = w * well[t, c]
        for side, s, b in ((1, sup[:, c], both[:, c]), (0, 1 - sup[:, c], third[:, c] - both[:, c])): size[c, side] = np.bincount(inv, v * s, len(a)); hits[c, side] = np.bincount(inv, v * b, len(a))
    s, b = size.sum(2), hits.sum(2); least = s.min(1); ok = least > 0; rate = np.divide(b, s, out=np.zeros_like(b), where=s > 0); share = np.where(ok, least, 0) / least[ok].sum()
    value = float((share * (rate[:, 1] - rate[:, 0])).sum()); e = sum(share[c] * ((hits[c, 1] - rate[c, 1] * size[c, 1]) / s[c, 1] - (hits[c, 0] - rate[c, 0] * size[c, 0]) / s[c, 0]) for c in np.nonzero(ok)[0])
    u = np.unique(np.concatenate([used, t])); near = agree.neighbours_by_paper(r.a[u], r.p[u], a)
    return value, e, near, dict(alloys=len(a), reports=len(t), supported=100 * float(b[:, 1].sum() / s[:, 1].sum()), contradicted=100 * float(b[:, 0].sum() / s[:, 0].sum()), share=100 * float(s[:, 0].sum() / s.sum()))


rows = []
for where, halves, stem in FORMS:
    r, q, free, read, well = load(halves, stem); g = classes(r, "the model"); near_ = classes(r, "nearest alloys"); rule = classes(r, "best published rule")
    def sources(h):
        t, sup, both, third, used = triples(r, q, free, well, h); out = {"another paper": gap(r, well, t, sup, both, third, used)}
        for name, x in (("the model", g), ("nearest alloys", near_), ("best published rule", rule)): v = x[r.a[t]]; out[name] = gap(r, well, t, v, v * third, third, used)
        t2, sup2, both2, third2, used2 = triples(r, q, free, well, h, corrected=False); assert (t2 == t).all(); out["another paper as recorded"] = gap(r, well, t2, sup2, both2, third2, used2); return out
    base, moved = sources(read.shares()), [sources(h) for h in read.moves]
    for name, (v, e, near, info) in base.items():
        half = 2 * float(np.hypot(agree.standard_error(e, near), np.sqrt(sum((m[name][0] - v) ** 2 for m in moved)))); right = g[r.a[np.unique(triples(r, q, free, well, read.shares())[0])]]
        rows.append([where, name, info["alloys"], info["reports"], 100 * v, 100 * (v - half), 100 * (v + half), info["contradicted"], info["supported"], info["share"]])
    for name in ("another paper", "another paper as recorded"):
        d = base["the model"][0] - base[name][0]; near = base[name][2] | base["the model"][2]; se = agree.standard_error(base["the model"][1] - base[name][1], near); half = 2 * float(np.hypot(se, np.sqrt(sum((m["the model"][0] - m[name][0] - d) ** 2 for m in moved))))
        rows.append([where, "the model minus " + name, base[name][3]["alloys"], base[name][3]["reports"], 100 * d, 100 * (d - half), 100 * (d + half), "", "", ""])
write("another_paper", ["where", "source", "alloys", "reports", "gap", "low", "high", "rate_contradicted", "rate_supported", "share_contradicted"], rows)


# ---- 4. what the alloys of the table consist of
r = common.load("compiled", (1, 2), "SEAL.txt", "reports"); q = r.share("four"); z = agree.repaired(q, agree.NO_REPAIR, "AB"); m = ~np.isnan(z[:, 0]); fine = m & ~r.review[r.p]; n = np.bincount(r.a[fine], minlength=len(r.alloys)); any_ = np.bincount(r.a[m], minlength=len(r.alloys))
one = np.nonzero(fine & (n[r.a] == 1))[0]; single = z[one].max(1) > .999
write("alloy_kinds", ["kind", "alloys"], [["all alloys", len(r.alloys)], ["with several papers of Liu or Chizhevskiy that are no reviews", int((n >= 2).sum())], ["with one such paper that names one class", int(single.sum())], ["with one such paper whose samples have different classes", int((~single).sum())],
      ["in reviews of Liu or Chizhevskiy only", int(((n == 0) & (any_ > 0)).sum())], ["in Machaka or Borg only", int((any_ == 0).sum())]])
