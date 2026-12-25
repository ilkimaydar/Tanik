"""Estimators against plain loops on small random cases, and on made-up collections with a known answer."""
import itertools
import os
import sys

import numpy as np

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
from second_paper import agree, made_up, reports

LETTERS = ["f", "b", "bf", "x"]                                                              # classes F, B, D, O


def collection(seed, n_alloys=40, n_papers=50, h=(0.93, 0.85, 0.97), famous=3, twice=0.35, common=0.04, truth_seed=None):
    """A made-up table of reports as lines, read by A, B, C and M with known shares of right readings."""
    r = np.random.default_rng(seed + 10 ** 6)
    names, a, p = made_up.pattern(seed if truth_seed is None else truth_seed, n_alloys, n_papers, famous)
    shares, y = made_up.truth((seed if truth_seed is None else truth_seed) + 1, a, p)
    first = r.random(p.max() + 1)
    by = {"A": first[p] < .45, "B": first[p] >= .45, "C": np.zeros(len(a), bool), "M": np.zeros(len(a), bool)}
    again = r.random(len(a)) < twice
    by["B"] |= by["A"] & again & (r.random(len(a)) < .5)
    people = by["A"] & (r.random(len(a)) < twice)
    half = r.random(len(a)) < .5
    by["C"], by["M"] = people & half, people & ~half
    lines = []
    for rd, share in zip("ABCM", (h[0], h[1], h[2], h[2])):
        got = made_up.misread(r, y, share)
        lines += [(names[a[u]], f"p{p[u]:04d}", rd, "cast" if (a[u] * 7 + p[u]) % 3 else "heat", LETTERS[got[u]]) for u in np.nonzero(by[rd])[0]]
    papers = sorted({x[1] for x in lines})
    pairs = [(papers[i], papers[j]) for i, j in itertools.combinations(range(len(papers)), 2) if r.random() < common]
    facts = {q: (2000 + int(r.integers(0, 25)), bool(r.random() < .05), bool(r.random() < .97)) for q in papers}
    return lines, facts, pairs, names, a, p, shares, y


def slow_pairs(R):
    out = set()
    for u, v in itertools.permutations(range(len(R.a)), 2):
        if R.a[u] == R.a[v] and all(R.known[R.p[w]] and not R.review[R.p[w]] for w in (u, v)) and (min(R.p[u], R.p[v]), max(R.p[u], R.p[v])) not in R.common:
            out.add((u, v))
    return out


def slow_z(q, h, readers, u):
    v = [(q[r][u] - 1 / q[r].shape[1]) / h[r] for r in readers if not np.isnan(q[r][u][0])]
    return sum(v) / len(v) if v else None


def slow_lead(R, q, h, guess, second, target):
    P, K, res = slow_pairs(R), guess.shape[1], {}
    for a in range(len(R.alloys)):
        l, g = [], []
        for j in np.nonzero(R.a == a)[0]:
            zj = slow_z(q, h, target, j)
            other = [slow_z(q, h, second, i) for i in range(len(R.a)) if (i, j) in P]
            other = [z for z in other if z is not None]
            if zj is None or not other:
                continue
            l.append(1 / K + np.mean([sum(z[c] * zj[c] for c in range(K)) for z in other]))
            g.append(1 / K + sum(zj[c] * guess[a, c] for c in range(K)))
        if l:
            res[a] = (np.mean(l), np.mean(g))
    return res


def test_against_loops():
    for seed in range(4):
        lines, facts, pairs, *_ = collection(seed, 25, 30)
        R = reports.Reports(lines, facts, pairs)
        q, ij = R.share("four"), R.pairs()
        assert set(zip(*map(list, ij))) == slow_pairs(R)
        h = {"A": .9, "B": .8, "C": .97, "M": .97}
        rng = np.random.default_rng(seed)
        guess = np.eye(4)[rng.integers(0, 4, len(R.alloys))]
        read = agree.Reading(q, R.p)
        read.a, read.b, read.people, read.moves = .9, .8, .97, []
        for second, target in (("AB", "AB"), ("AC", "AB"), ("CM", "AB")):
            slow = slow_lead(R, q, h, guess, second, target)
            fast = agree.lead(R, q, ij, read, guess, second, target)
            assert len(slow) == fast["alloys"]
            pa = fast["per_alloy"]
            assert np.allclose([slow[a][0] for a in pa["alloy"]], pa["another"]) and np.allclose([slow[a][1] for a in pa["alloy"]], pa["right"])
            d = np.array([slow[a][1] - slow[a][0] for a in pa["alloy"]])
            used = {u for i, j in slow_pairs(R) for u in (i, j) if slow_z(q, h, second, i) is not None and slow_z(q, h, target, j) is not None}
            papers = {a: {R.p[u] for u in used if R.a[u] == a} for a in pa["alloy"]}
            e, v = d - d.mean(), 0.0
            for x, a in enumerate(pa["alloy"]):
                for y, b in enumerate(pa["alloy"]):
                    v += e[x] * e[y] * bool(papers[a] & papers[b])
            assert abs(fast["value"] - d.mean()) < 1e-12 and abs(fast["sampling"] - 2 * np.sqrt(max(v, (e ** 2).sum())) / len(d)) < 1e-9
        # table of report against report, and all other papers together
        J, P = agree.joint(R, q, ij, h), slow_pairs(R)
        slow, ref = slow_lead(R, q, h, guess, "AB", "AB"), np.zeros((4, 4))
        assert abs(np.trace(J) - np.mean([v[0] for v in slow.values()])) < 1e-12 and abs(J.sum() - 1) < 1e-12
        o = agree.others_together(R, q, ij, h, guess)
        for x, a in enumerate(o["alloy"]):
            va, vo, vr = [], [], []
            for j in np.nonzero(R.a == a)[0]:
                zj = slow_z(q, h, "AB", j)
                near = [i for i in range(len(R.a)) if (i, j) in P and slow_z(q, h, "AB", i) is not None]
                if zj is None or len(near) < 2:
                    continue
                read_, fixed = ([slow_z(q, w, "AB", i) for i in near] for w in (agree.NO_REPAIR, h))
                s = sum(read_)
                top = [c for c in range(4) if s[c] >= max(s) - 1e-9]
                va.append(.25 + np.mean([zj[c] for c in top]))
                vo.append(.25 + np.mean([v @ zj for v in read_]))
                vr.append(.25 + np.mean([v @ zj for v in fixed]))
            assert abs(np.mean(va) - o["all_others"][x]) < 1e-9 and abs(np.mean(vo) - o["one_other"][x]) < 1e-9 and abs(np.mean(vr) - o["one_repaired"][x]) < 1e-9


def test_confirmed_against_loops():
    for seed in range(3):
        lines, facts, pairs, *_ = collection(seed + 50, 30, 40)
        R = reports.Reports(lines, facts, pairs)
        q, ij, P = R.share("four"), R.pairs(), None
        P = slow_pairs(R)
        read = agree.Reading(q, R.p)
        read.a, read.b, read.people, read.moves = .9, .8, .97, []
        h = read.shares()
        well = np.where(np.isnan(q["C"]), q["M"], q["C"])
        guess = np.eye(4)[np.random.default_rng(seed).integers(0, 4, len(R.alloys))]
        size, hit = np.zeros((4, 2)), np.zeros((4, 2))
        for a in range(len(R.alloys)):
            T = []
            for j in np.nonzero(R.a == a)[0]:
                z = [slow_z(q, h, "AB", i) for i in range(len(R.a)) if (i, j) in P]
                z = [v for v in z if v is not None]
                if z and not np.isnan(well[j, 0]):
                    T.append((j, .25 + sum(z) / len(z)))
            for j, m in T:
                for c in range(4):
                    side = int(guess[a].argmax() == c)
                    size[c, side] += well[j, c] / len(T)
                    hit[c, side] += well[j, c] * m[c] / len(T)
        ok = size.min(1) > 0
        want = (size.min(1)[ok] * (hit[ok, 1] / size[ok, 1] - hit[ok, 0] / size[ok, 0])).sum() / size.min(1)[ok].sum()
        got = agree.confirmed(R, q, ij, read, guess, "AB", well)
        assert abs(got["value"] - want) < 1e-9
        assert abs(got["rate_if_confirmed"] - hit[:, 1].sum() / size[:, 1].sum()) < 1e-9


def lines_by_state(R, q_of):
    out = []
    for state in ("cast", "heat"):
        q = q_of(state)
        for u in range(len(R.a)):
            if any(not np.isnan(q[r][u, 0]) for r in "AB"):
                out.append((R.a[u], R.p[u], state, {r: q[r][u] for r in "ABCM"}))
    return out


def allowed(R):
    ok = R.known & ~R.review
    return lambda x, y: ok[x] and ok[y] and (min(x, y), max(x, y)) not in R.common


def test_same_state_against_loops():
    lines, facts, pairs, *_ = collection(77, 30, 40)
    R = reports.Reports(lines, facts, pairs)
    L = lines_by_state(R, lambda s: R.share("four", s))
    read = agree.Reading(R.share("four"), R.p)
    read.a, read.b, read.people, read.moves = .9, .8, .97, []
    h, free, S, O = read.shares(), allowed(R), {}, {}
    for x, y in itertools.permutations(L, 2):
        if x[0] == y[0] and x[1] != y[1] and free(x[1], y[1]):
            zx, zy = (slow_z({r: v[None] for r, v in w[3].items()}, h, "AB", 0) for w in (x, y))
            (S if x[2] == y[2] else O).setdefault(x[0], []).append(.25 + zx @ zy)
    both = sorted(set(S) & set(O))
    want = np.mean([np.mean(S[a]) - np.mean(O[a]) for a in both])
    got = agree.same_state(L, free, read)
    assert got["alloys"] == len(both) and abs(got["value"] - want) < 1e-9


def readings(runs, first, h, pattern=None):
    """Many readings of made-up collections with true shares h: (table, pairs, shares as read, guess of a predictor, shares without misreading)."""
    for seed in range(runs):
        lines, facts, pairs, names, a, p, shares, y = collection(first + seed, 500, 600, h=h, famous=8, twice=0.7)
        r = np.random.default_rng(seed)
        t = {(names[i], f"p{x:04d}"): c for i, x, c in zip(a, p, y)}
        if pattern is not None:                                                               # A and B read by the same table of misreadings
            rows = pattern.cumsum(1)
            lines = [(al, pa, rd, st, LETTERS[int((rows[t[al, pa]] < r.random()).sum())]) if rd in "AB" else (al, pa, rd, st, l) for al, pa, rd, st, l in lines]
        facts = {k: (v[0], False, True) for k, v in facts.items()}
        R = reports.Reports(lines, facts, pairs)
        q = R.share("four")
        place = {n: i for i, n in enumerate(names)}
        best = shares[[place[n] for n in R.alloys]].argmax(1)
        guess = np.eye(4)[np.where(r.random(len(best)) < .85, best, r.integers(0, 4, len(best)))]
        exact = np.stack([np.eye(4)[t[R.alloys[R.a[u]], R.papers[R.p[u]]]] for u in range(len(R.a))])
        yield R, R.pairs(), q, guess, exact


def truth_of(R, ij, q, guess, exact):
    qt = {rd: np.where(np.isnan(q["A"][:, :1]) & np.isnan(q["B"][:, :1]), np.nan, exact) for rd in "ABCM"}
    return agree.lead(R, qt, ij, agree.Reading(q, R.p), guess, repair=False)["value"]


def test_known_answer(runs=60):
    """Repair and intervals on 60 readings of made-up collections whose lead without misreading is known; A and B equally good."""
    val, half, raw, true, h, half2 = [], [], [], [], [], []
    for R, ij, q, guess, exact in readings(runs, 1000, (.91, .91, .84)):
        read = agree.Reading(q, R.p)
        e = agree.lead(R, q, ij, read, guess)
        true.append(truth_of(R, ij, q, guess, exact)), val.append(e["value"]), half.append(e["half"]), h.append((read.a, read.b, read.people))
        raw.append(agree.lead(R, q, ij, read, guess, repair=False)["value"])
    val, true, half, raw, h = map(np.array, (val, true, half, raw, h))
    pop, h = true.mean(), h.mean(0)                                                           # lead of this kind of collection
    assert np.abs(h - [.91, .91, .84]).max() < .012, h
    assert abs((val - true).mean()) < .01 and (raw - true).mean() > .02, ((val - true).mean(), (raw - true).mean())
    cover = (np.abs(val - pop) <= half).mean()
    assert .88 <= cover <= 1.0, cover
    print(f"  true lead {100 * pop:.1f} points, repaired {100 * val.mean():.1f}, without repair {100 * raw.mean():.1f}; half width {100 * half.mean():.1f}; the interval holds the truth in {100 * cover:.0f} of 100")


def test_unequal_readers(runs=40):
    """If one of the two machine readers is better, the truth lies between the two ends; with people of a known quality it is hit."""
    true, ends, known = [], [], []
    for R, ij, q, guess, exact in readings(runs, 3000, (.95, .82, .97)):
        true.append(truth_of(R, ij, q, guess, exact))
        ends.append([agree.lead(R, q, ij, agree.Reading(q, R.p, tilt=t), guess)["value"] for t in (0, .5, 1)])
        known.append(agree.lead(R, q, ij, agree.Reading(q, R.p, people=.97), guess)["value"])
    true, known, ends = np.mean(true), np.mean(known), np.mean(ends, 0)
    assert ends[0] < true < ends[2] and abs(known - true) < .012, (true, known, ends)
    print(f"  true lead {100 * true:.1f}; all differences put on B {100 * ends[0]:.1f}, half and half {100 * ends[1]:.1f}, all on A {100 * ends[2]:.1f}; quality of the people known {100 * known:.1f}")


def test_pattern_of_misreadings(runs=40):
    """Further phases overlooked by both readers in a quarter of the cases: the repair with the observed table is right."""
    table = np.array([[.97, .01, .01, .01], [.01, .97, .01, .01], [.03, .03, .93, .01], [.10, .10, .05, .75]])
    true, plain, matrix, raw, channel = [], [], [], [], []
    for R, ij, q, guess, exact in readings(runs, 4000, (1, 1, 1), table):
        true.append(truth_of(R, ij, q, guess, exact)), plain.append(agree.lead(R, q, ij, agree.Reading(q, R.p), guess)["value"])
        p = agree.Pattern(q)
        channel.append(p.channel), matrix.append(agree.lead(R, q, ij, p, guess)["value"]), raw.append(agree.lead(R, q, ij, p, guess, repair=False)["value"])
    true, plain, matrix, raw = (100 * np.mean(x) for x in (true, plain, matrix, raw))
    assert np.allclose(np.mean(channel, 0).sum(1), 1) and abs(matrix - true) < 1.5 and abs(plain - true) < 2 and raw - true > 2, (true, plain, matrix, raw, np.mean(channel, 0).round(2))
    print(f"  true lead {true:.1f}; repair with one share {plain:.1f}, with the observed table {matrix:.1f}, without repair {raw:.1f}")


def test_alike():
    lines, facts, pairs, *_ = collection(5, 40, 50, twice=.8)
    R = reports.Reports(lines, facts, pairs)
    q = R.share("four")
    got = agree.alike(q)
    for u in range(len(R.a)):
        v = {r: tuple(q[r][u]) for r in "ABCM" if not np.isnan(q[r][u, 0])}
        people = v.get("C", v.get("M"))
        same = [x for x, y in ((v.get("A"), v.get("B")), (v.get("A"), people), (v.get("B"), people)) if x is not None and x == y]
        assert (tuple(got[u]) == same[0]) if same else np.isnan(got[u, 0])


def test_known_answer_of_the_other_two(runs=60):
    """Reports to be repeated, and price of the state: the state is without influence here, so its price is zero."""
    diff, half, true, price, wide, sure = [], [], [], [], [], []
    for R, ij, q, guess, exact in readings(runs, 5000, (.91, .91, .84)):
        read, well, people = agree.Reading(q, R.p), agree.alike(q), np.where(np.isnan(q["C"]), q["M"], q["C"])
        e = agree.confirmed(R, q, ij, read, guess, "AB", well)
        qt = {rd: np.where(np.isnan(q["A"][:, :1]) & np.isnan(q["B"][:, :1]), np.nan, exact) for rd in "ABCM"}
        true.append(agree.confirmed(R, qt, ij, read, guess, "AB", np.where(np.isnan(well), np.nan, exact), repair=False)["value"])
        diff.append(e["value"]), half.append(e["half"]), sure.append(agree.confirmed(R, q, ij, read, guess, "AB", np.where(np.isnan(people), well, people))["value"])
        g = agree.same_state(lines_by_state(R, lambda s: R.share("four", s)), allowed(R), read)
        price.append(g["value"]), wide.append(g["half"])
    diff, half, true, price, wide = map(np.array, (diff, half, true, price, wide))
    c1, c2 = (np.abs(diff - true.mean()) <= half).mean(), (np.abs(price) <= wide).mean()
    assert abs(diff.mean() - true.mean()) < .03 and abs(price.mean()) < .02 and c1 > .87 and c2 > .87, (diff.mean(), true.mean(), price.mean(), c1, c2)
    print(f"  reports to be repeated: true {100 * true.mean():.0f} points, found {100 * diff.mean():.0f} (with all reports that people read {100 * np.mean(sure):.0f}), half width {100 * half.mean():.0f}, interval right in {100 * c1:.0f} of 100; price of the state: true 0, found {100 * price.mean():.1f}, half width {100 * wide.mean():.0f}, right in {100 * c2:.0f}")


def test_small_things():
    assert agree.verdict(.01, .05, 0) == "held" and agree.verdict(-.09, -.06, -.05) == "refuted" and agree.verdict(-.09, .01, -.05) == "open"
    assert agree.verdict(-.02, .06, 0, .1) == "refuted" and agree.verdict(-.02, .16, 0, .1) == "open"
    r = np.random.default_rng(0)
    for k in (2, 3, 4):
        v = r.dirichlet(np.ones(k) * .4, 20000)
        same, best = (v ** 2).sum(1).mean(), v.max(1).mean()
        assert same <= best <= agree.highest_rate(same, k)


if __name__ == "__main__":
    for n, f in sorted(globals().items()):
        if n.startswith("test_"):
            f()
            print("passed", n, flush=True)
