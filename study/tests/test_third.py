"""What a third paper says: against plain loops, and on made-up collections with a known answer."""
import os
import sys

import numpy as np

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from second_paper import agree, reports, third
from test_agree import LETTERS, collection, slow_pairs, slow_z


def slow_sides(R, q, h, guess, second, target):
    P, sums = slow_pairs(R), []
    for a in range(len(R.alloys)):
        g, per_report = int(np.argmax(guess[a])), []
        for j in np.nonzero(R.a == a)[0]:
            y, rows = slow_z(q, h, target, j), []
            for i in range(len(R.a)):
                z = slow_z(q, h, second, i) if (i, j) in P else None
                if z is None or y is None:
                    continue
                zg, yg, zy = z[g] + .25, y[g] + .25, sum((z[c] + .25) * (y[c] + .25) for c in range(4))
                rows.append([zg, zg * yg, zy - zg * yg, (1 - zg) * yg])
            if rows:
                per_report.append(np.mean(rows, 0))
        if per_report:
            sums.append(np.mean(per_report, 0))
    s = np.mean(sums, 0)
    return [s[0], s[1] / s[0], s[2] / (1 - s[0]), s[3] / (1 - s[0]), (s[2] - s[3]) / (1 - s[0])]


def slow_judged(R, q, x, y, reader):
    P, sums = slow_pairs(R), []
    for a in range(len(R.alloys)):
        rows = []
        for j in np.nonzero(R.a == a)[0]:
            if np.isnan(q[x][j][0]) or np.isnan(q[y][j][0]):
                continue
            other = [slow_z(q, agree.NO_REPAIR, reader, i) for i in range(len(R.a)) if (i, j) in P]
            other = [z + .25 for z in other if z is not None]
            if other:
                rows.append([np.mean([sum(q[v][j][c] * z[c] for c in range(4)) for z in other]) - .25 for v in (x, y)])
        if rows:
            sums.append(np.mean(rows, 0))
    s = np.mean(sums, 0)
    return s[1] / s[0]


def test_against_loops():
    for seed in range(4):
        lines, facts, pairs, *_ = collection(seed, 25, 30)
        R = reports.Reports(lines, facts, pairs)
        q, ij, h = R.share("four"), R.pairs(), {"A": .9, "B": .8, "C": .97, "M": .97}
        read = agree.Reading(q, R.p)
        read.a, read.b, read.people, read.moves = .9, .8, .97, []
        guess = np.eye(4)[np.random.default_rng(seed).integers(0, 4, len(R.alloys))]
        for second in ("AB", "AC", "B"):
            e = third.sides(R, q, ij, read, guess, second)
            assert np.allclose([v["value"] for v in e.values()], slow_sides(R, q, h, guess, second, "AB")), (seed, second)
        for reader in ("AB", "B"):
            assert np.isclose(third.judged(R, q, ij, "A", "B", reader)["value"], slow_judged(R, q, "A", "B", reader))


def test_known_answer():
    """Two readers of different quality: the four shares are found again after the repair with the ratio that the other papers tell; the intervals hold them."""
    ratio, found, true, inside, tilt = [], [], [], [], []
    for seed in range(60):
        lines, facts, pairs, names, a, p, shares, y = collection(seed, 260, 300, h=(.95, .76, .9), famous=5, twice=.6)
        R = reports.Reports(lines, facts, pairs)
        T = reports.Reports([(names[a[u]], f"p{p[u]:04d}", "A", "cast", LETTERS[y[u]]) for u in range(len(a))], facts, pairs)
        g = shares.argmax(1)
        g = np.where(np.random.default_rng(seed).random(len(g)) < .3, (g + 1) % 4, g)                    # a model that is wrong now and then
        where = {names[x]: g[x] for x in set(a)}
        q, ij = R.share("four"), R.pairs()
        guess = np.eye(4)[[where[k] for k in R.alloys]]
        e = third.judged(R, q, ij, "A", "B")
        ratio.append((e["value"], e["low"] <= .8 <= e["high"]))
        read, t = third.weighed(q, R.p, .8)
        tilt.append(t)
        s = third.sides(R, q, ij, read, guess)
        w = third.sides(T, T.share("four"), T.pairs(), read, np.eye(4)[[where[k] for k in T.alloys]], repair=False)
        found.append([v["value"] for v in s.values()])
        true.append([v["value"] for v in w.values()])
        inside.append([abs(v["value"] - x["value"]) <= v["half"] for v, x in zip(s.values(), w.values())])
    r = np.array([x[0] for x in ratio])
    print("ratio of the readers, true 0.80, found", r.mean().round(3), "inside the interval in", round(100 * np.mean([x[1] for x in ratio])), "of 100")
    print("tilt", np.mean(tilt).round(3), " true", np.mean(true, 0).round(3), " found", np.mean(found, 0).round(3), " inside", np.mean(inside, 0).round(2))
    assert abs(r.mean() - .8) < .03 and np.mean([x[1] for x in ratio]) > .88
    assert np.abs(np.mean(found, 0) - np.mean(true, 0)).max() < .02


if __name__ == "__main__":
    for name, f in list(globals().items()):
        if name.startswith("test_") and callable(f):
            f()
            print("PASS", name)
