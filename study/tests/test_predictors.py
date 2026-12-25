"""Descriptors, rules, distances and models against hand values, plain loops and other libraries."""
import os
import sys

import numpy as np

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
from second_paper import alloys, predictors as P

METALS = "Al Co Cr Cu Fe Hf Mn Mo Nb Ni Ta Ti V W Zr".split()
KEY = lambda f: alloys.key(alloys.read_formula(f))


def tables():
    """The real element tables if the folder of the environment variable SECOND_PAPER_DATA holds them, otherwise made-up ones."""
    folder = os.environ.get("SECOND_PAPER_DATA")
    if folder:
        from second_paper import sources
        return sources.element_tables(folder), True
    r = np.random.default_rng(3)
    t = {n: {s: float(v) for s, v in zip(alloys.SYMBOLS, r.uniform(lo, hi, len(alloys.SYMBOLS)))} for n, lo, hi in (("radius", 100, 180), ("melting", 500, 3500), ("electronegativity", 1, 2.5))}
    t["column"] = {s: float(r.integers(1, 19)) for s in alloys.SYMBOLS}
    t["pairs"] = {}
    for i, a in enumerate(alloys.SYMBOLS):
        for b in alloys.SYMBOLS[i + 1:]:
            t["pairs"][a, b] = t["pairs"][b, a] = float(r.uniform(-50, 20))
    return t, False


def some(n, seed=0):
    r = np.random.default_rng(seed)
    return sorted({alloys.key({e: int(v) for e, v in zip(r.choice(METALS, 5, replace=False), r.integers(1, 10, 5))}) for _ in range(n)})


def test_descriptors():
    t, real = tables()
    keys = some(40)
    x = P.amounts(keys)
    d = P.descriptors(x, t)
    vec = dict(zip(alloys.SYMBOLS, P.electron_count(t)))
    for k, row in zip(keys, d):
        c = {e: n / sum(m for _, m in k) for e, n in k}
        rad = {e: t["radius"][e] for e in c}
        m = sum(c[e] * rad[e] for e in c)
        size = 100 * np.sqrt(sum(c[e] * (1 - rad[e] / m) ** 2 for e in c))
        h = sum(4 * t["pairs"][a, b] * c[a] * c[b] for a in c for b in c if a < b)
        s = -8.314462618 * sum(v * np.log(v) for v in c.values())
        tm = sum(c[e] * t["melting"][e] for e in c)
        chi = sum(c[e] * t["electronegativity"][e] for e in c)
        spread = np.sqrt(sum(c[e] * (t["electronegativity"][e] - chi) ** 2 for e in c))
        big, small = max(rad.values()), min(rad.values())
        w = lambda q: 1 - np.sqrt(((q + m) ** 2 - m ** 2) / (q + m) ** 2)
        want = [size, h, s, tm, min(tm * s / abs(h) / 1000, 100), spread, sum(c[e] * vec[e] for e in c), min(s / size ** 2, 100), w(small) / w(big)]
        assert np.allclose(row[:9], want, rtol=1e-9), (row[:9], want)
    if real:                                                                                  # published values (size mismatch, omega, electron count)
        d = P.descriptors(P.amounts([KEY("HfMoNbTiZr"), KEY("MoNbTiVZr"), KEY("CoCrFeMnNi")]), t)
        assert abs(d[0, 0] - 5.59) < .006 and abs(d[1, 0] - 5.61) < .006 and abs(d[0, 4] - 20.4) < .06 and abs(d[1, 4] - 11.7) < .06 and abs(d[0, 6] - 4.6) < 1e-9 and abs(d[2, 6] - 8.0) < 1e-9


def test_rules():
    d = np.zeros((6, 15))
    d[:, 0], d[:, 1], d[:, 2], d[:, 4], d[:, 6], d[:, 7], d[:, 8] = [3, 7, 3, 3, 3, 9], [-5, -5, -20, -5, 5, -30], 13, [5, 5, .9, 5, 5, .5], [8.0, 8.0, 8.5, 6.86, 7.5, 5], [1.4, .2, 1.4, .9, 1.4, .1], [1.1, 1.2, 1.1, 1.1, 1.1, 1.3]
    assert P.rule("Omega and size", d).tolist() == [P.F, P.O, P.O, P.B, P.D, P.O]
    assert P.rule("enthalpy and size", d).tolist() == [P.F, P.O, P.O, P.B, P.O, P.O]
    assert P.rule("entropy over size", d).tolist() == [P.F, P.O, P.F, P.O, P.D, P.O]
    assert P.rule("packing", d).tolist() == [P.F, P.O, P.F, P.B, P.D, P.O]
    assert P.rule("first window", d).tolist() == [P.F, P.F, P.F, P.B, P.D, P.O]
    assert P.rule("electrons alone", d).tolist() == [P.F, P.F, P.F, P.B, P.D, P.B]


def test_distances():
    from scipy.stats import wasserstein_distance
    keys = some(14, 1)
    x = P.amounts(keys)
    d = np.random.default_rng(0).normal(size=(len(keys), 4))
    ex, eu, mo, de = (P.distance(k, x, x, d, d) for k in ("exchanged", "euclid", "mover", "descriptors"))
    for i, a in enumerate(keys):
        for j, b in enumerate(keys):
            assert abs(ex[i, j] - alloys.exchanged(a, b)) < 1e-6
            assert abs(eu[i, j] - 100 * np.sqrt(((x[i] - x[j]) ** 2).sum())) < 1e-9
            pa, pb = [P.PETTIFOR[e] for e, _ in a], [P.PETTIFOR[e] for e, _ in b]
            assert abs(mo[i, j] - wasserstein_distance(pa, pb, [n for _, n in a], [n for _, n in b])) < 1e-9
            z = (d[i] - d[j]) / (d.std(0) + 1e-12)
            assert abs(de[i, j] - np.sqrt((z ** 2).sum())) < 1e-9


def test_neighbours():
    r = np.random.default_rng(5)
    dist, t = r.integers(0, 12, (20, 30)).astype(float), r.integers(0, 3, (30, 4)) + np.eye(4)[r.integers(0, 4, 30)]
    for k, power in ((1, 0.0), (3, 1.0), (10, 2.0)):
        got = P.neighbours(dist, t, dict(k=k, power=power))
        for i in range(20):
            limit = sorted(dist[i])[k - 1]
            num, den = np.zeros(4), 0.0
            for j in range(30):
                if dist[i, j] <= limit:
                    w = 1 / (dist[i, j] + 1) ** power
                    num, den = num + w * t[j] / t[j].sum(), den + w
            assert np.allclose(got[i], num / den)


def test_refitted_rule():
    """The search over four limits finds the same best share of right reports as a listing of all of them."""
    r = np.random.default_rng(6)
    d = np.zeros((60, 15))
    d[:, 0], d[:, 4], d[:, 6] = r.uniform(2, 10, 60), r.uniform(0, 4, 60), r.uniform(4, 9, 60)
    t = np.eye(4)[np.where(d[:, 0] > 7.5, 3, np.where(d[:, 6] > 7.7, 0, np.where(d[:, 6] < 6.6, 1, 2)))] * r.uniform(.5, 2, (60, 1))
    named, limits = P.refitted_rule(d, t, d)
    share = lambda g: (t[np.arange(60), g]).sum() / t.sum()
    best = 0
    for size in (4.0, 5.0, 5.5, 6.0, 6.6, 7.2, 8.0, 9.0, 99.0):
        for omega in (0.0, 0.8, 1.1, 1.5, 2.0, 3.0):
            for lo in np.arange(5.0, 8.21, 0.1):
                for hi in np.arange(5.0, 8.21, 0.1):
                    if hi >= lo - 1e-9:
                        g = np.where((d[:, 0] <= size) & (d[:, 4] >= omega), np.where(d[:, 6] >= hi - 1e-9, 0, np.where(d[:, 6] < lo - 1e-9, 1, 2)), 3)
                        best = max(best, share(g))
    assert abs(share(named) - best) < 1e-9 and best > .9, (share(named), best, limits)


def test_models_learn():
    """Every family finds a simple rule on made-up alloys; the same seed gives the same shares."""
    r = np.random.default_rng(7)
    x = r.normal(size=(900, 6))
    y = np.where(x[:, 0] > .7, 3, np.where(x[:, 1] > .4, 0, np.where(x[:, 1] < -.4, 1, 2)))
    t = np.eye(4)[y] * r.integers(1, 4, (900, 1))
    good = {"logistic regression": dict(c=10.0, squares=True), "support vectors": dict(c=10.0, gamma=1.0), "forest": dict(trees=100, extra=False, share=.7, leaf=1),
            "boosting": dict(rate=.1, rounds=100, leaves=15, leaf=10, l2=.1), "neural network": dict(width=64, rate=5e-3, decay=1e-4, epochs=60)}
    for family, s in good.items():
        p = P.LEARN[family](x[:600], t[:600], x[600:], s, 1)
        right = (p.argmax(1) == y[600:]).mean()
        assert p.shape == (300, 4) and np.allclose(p.sum(1), 1, atol=1e-6) and right > .85, (family, right)
        assert np.allclose(p, P.LEARN[family](x[:600], t[:600], x[600:], s, 1))
        print(f"  {family}: {100 * right:.0f} of 100 right")
    assert P.draw("forest", 3, 1) == P.draw("forest", 3, 1) and P.draw("forest", 3, 1) != P.draw("forest", 4, 1)


if __name__ == "__main__":
    for n, f in sorted(globals().items()):
        if n.startswith("test_"):
            f()
            print("passed", n, flush=True)
