"""The package against its definition in plain loops, on alloys that hypothesis draws, and a few stored numbers (a changed constant shows there).   python -m pytest tests"""
import math
import os
import sys

import numpy as np
import pytest
from hypothesis import given, settings
from hypothesis import strategies as st

import tanik
from tanik import CLASSES, core, similar

USUAL = "Al Co Cr Fe Ni Mn Cu Ti V Zr Nb Mo Hf Ta W Si".split()
ALLOY = st.dictionaries(st.sampled_from(USUAL), st.integers(1, 40), min_size=3, max_size=7)


def by_hand(k):
    """the 15 descriptors of a composition, written out"""
    T, t = core.TABLES, sum(n for _, n in k)
    x = {e: n / t for e, n in k}
    mean = lambda q: sum(v * q[e] for e, v in x.items())                     # noqa: E731
    r, melt, chi = (T[n] for n in ("radius", "melting", "electronegativity"))
    vec = {}
    for e in x:
        z = core.alloys.SYMBOLS.index(e) + 1
        c = T["column"][e]
        vec[e] = 3 if 57 <= z <= 71 else c if c <= 12 else c - 10
    spread = lambda q: math.sqrt(max(sum(v * q[e] ** 2 for e, v in x.items()) - mean(q) ** 2, 0))      # noqa: E731
    mr = mean(r)
    size = 100 * spread(r) / mr
    mix = 4 * sum(x[a] * x[b] * T["pairs"].get((a, b), 0) for a in x for b in x if a < b)
    s = -8.314462618 * sum(v * math.log(v) for v in x.values())
    tm = mean(melt)
    angle = lambda q: 1 - math.sqrt(max((q + mr) ** 2 - mr ** 2, 0)) / (q + mr)      # noqa: E731
    omega = min(tm * s / (1000 * abs(mix)), 100) if mix else 100
    lam = min(s / size ** 2, 100) if size else 100
    return [size, mix, s, tm, omega, spread(chi), mean(vec), lam, angle(min(r[e] for e in x)) / angle(max(r[e] for e in x)), mr, spread(melt) / tm, mean(chi), spread(vec), len(x), max(x.values())]


def key(d):
    return core.alloys.key({e: core.alloys.Fraction(n) for e, n in d.items()})


@settings(max_examples=80, deadline=None)
@given(ALLOY)
def test_descriptors(d):
    k = key(d)
    got = core._inputs([k])[1][0]
    assert np.allclose(got, by_hand(k), rtol=1e-7, atol=1e-7)


@settings(max_examples=12, deadline=None)
@given(ALLOY, st.sampled_from([3, 10, 25]))
def test_vote_of_similar_alloys(d, n):
    k = key(d)
    near, vote = similar(k, n)
    me = core._inputs([k])[1][0]
    twin = lambda o: tuple(e for e, _ in o) == tuple(e for e, _ in k) and 50 * sum(abs(a / sum(v for _, v in o) - b / sum(v for _, v in k)) for (_, a), (_, b) in zip(o, k)) <= 1 + 1e-9      # noqa: E731
    use = [i for i in range(len(core.KEYS)) if core.COUNTS[i].sum() > 0 and not twin(core.KEYS[i])]
    D = core._D[use]
    m, s = D.mean(0), D.std(0) + 1e-12
    far = {i: math.sqrt(sum((((a - c) / b) - ((v - c) / b)) ** 2 for a, b, c, v in zip(me, s, m, core._D[i]))) for i in use}
    edge = sorted(far.values())[n - 1]
    best = [i for i in use if far[i] <= edge + 1e-9]
    assert {a.alloy for a in near} == {core.NAMES[i] for i in best} and len(near) >= n
    w = {i: 1 / (far[i] + 1) ** 2 for i in best}
    for c, name in enumerate(CLASSES):
        assert abs(vote[name] - sum(w[i] * core.COUNTS[i][c] / core.COUNTS[i].sum() for i in best) / sum(w.values())) < 1e-9
    assert near == sorted(near, key=lambda a: a.distance) and abs(sum(a.weight for a in near) - 1) < 1e-9


def test_forest_has_not_seen_the_alloy(monkeypatch):
    """what the forest gets: every alloy but those that are asked for and their near twins, each with the counts of its reports"""
    seen = {}

    def spy(x, t, z, s, seed):
        seen.update(x=x, t=t, z=z, s=s, seed=seed)
        return np.full((len(z), 4), .25)
    monkeypatch.setattr(core.predictors, "forest", spy)
    asked = [core.read("CoCrFeNi"), core.read("AlCoCrFeNi")]
    core.foretell(asked)
    away = set()
    for k in asked:
        away |= {o for o in core.KEYS if tuple(e for e, _ in o) == tuple(e for e, _ in k) and core.alloys.exchanged(k, o) <= 1 + 1e-9}
    stay = [i for i, k in enumerate(core.KEYS) if k not in away and core.COUNTS_ALL[i].sum() > 0]
    assert set(asked) <= away and len(away) >= 2 and np.array_equal(seen["t"], core.COUNTS_ALL[stay]) and seen["s"] == {"trees": 300, "extra": True, "share": .4, "leaf": 3} and seen["seed"] == 20261225
    elements = [e for i, e in enumerate(core.alloys.SYMBOLS) if any(e == a for k in core.KEYS for a, _ in k)]
    want = [[100 * dict(k).get(e, 0) / sum(n for _, n in k) for e in elements] + by_hand(k) for k in asked]
    assert np.allclose(seen["z"], want, rtol=1e-6, atol=1e-6) and seen["x"].shape == (len(stay), len(elements) + 15)
    core.foretell(asked, hide=False)
    assert len(seen["t"]) == int((core.COUNTS_ALL.sum(1) > 0).sum())


@settings(max_examples=200, deadline=None)
@given(ALLOY, st.randoms())
def test_reading_of_plain_formulas(d, r):
    """any order of the elements, also W before Ta and Ti, which the reader of the experiments takes for percent by weight; where that one reads a formula, both say the same"""
    order = list(d)
    r.shuffle(order)
    text = "".join(e + ("" if d[e] == 1 else str(d[e])) for e in order)
    assert core.read(text) == key(d)
    other = core.alloys.read_formula(text)
    assert other is None and "WT" in text or core.alloys.key(other) == key(d)


def test_bands_and_order(monkeypatch):
    e, c = core.BANDS["edges"], core.BANDS["confirmed"]
    for share in (0, e[0] - 1e-6, e[0], e[1], (e[2] + e[3]) / 2, e[3], 1):
        n = sum(share >= x for x in e)
        assert core.band(share) == (n + 1, c[n])
    table = {"CoCrFeNi": [.1, .2, .3, .4], "AlCoCrFeNi": [.7, .1, .1, .1], "TiZrHfNbTa": [.05, .9, .03, .02]}
    monkeypatch.setattr(core, "foretell", lambda keys, hide=True: np.array([next(v for f, v in table.items() if core.read(f) == k) for k in keys]))
    out = tanik.repeat_first([("CoCrFeNi", "FCC + sigma"), ("AlCoCrFeNi", "fcc and bcc"), ("TiZrHfNbTa", "BCC"), ("CoCrFeNi", "FCC")])
    assert [(a.reported, a.share) for a in out] == [("fcc and bcc", .1), ("only fcc", .1), ("a further phase", .4), ("only bcc", .9)] or [(a.reported, a.share) for a in out] == [("only fcc", .1), ("fcc and bcc", .1), ("a further phase", .4), ("only bcc", .9)]
    assert [a.expected for a in out if a.reported == "only bcc"] == ["only bcc"] and "to repeat first" in str(out[0]) and "to repeat first" not in str(out[-1])


VOTE, NEAR, PAPERS, SHARE = [.1267, .3188, .4898, .0647], "Al20.8Co20.8Cr16.7Fe20.8Ni20.8", 56, .7489      # taken from the first build of this package


def test_stored_numbers():
    """a changed constant or table shows here"""
    assert core.read("MoNbWTa") == core.read("NbMoTaW") == core.read("W25 Ta25 Mo25 Nb25")
    assert (len(core.NAMES), int(core.PAPERS.sum()), len(core.TABLES["pairs"]) // 2) == (5983, 11480, 2628)
    near, vote = similar("AlCoCrFeNi")
    assert [round(vote[c], 4) for c in CLASSES] == VOTE and near[0].alloy == NEAR
    a = tanik.ask("Al0.5CoCrFeNi", "FCC + BCC")
    assert a.papers == PAPERS and abs(a.model["fcc and bcc"] - SHARE) < .02 and a.reported == "fcc and bcc"      # another version of scikit-learn may move the last digits of a share




def test_sources_are_those_of_the_experiments():
    here = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "study", "second_paper")
    if not os.path.isdir(here):
        pytest.skip("the folder study is not here")
    for f in ("alloys.py", "phases.py", "predictors.py"):
        with open(os.path.join(here, f), encoding="utf-8") as a, open(os.path.join(os.path.dirname(core.__file__), f), encoding="utf-8") as b:
            assert a.read() == b.read()
    assert "second_paper" not in sys.modules
