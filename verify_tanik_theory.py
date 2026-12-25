#!/usr/bin/env python3
"""The statements behind the numbers, checked on made-up papers with known answers. A few seconds; --full: ten times as many cases.

1. Repair of misreadings. A reader names the class of a paper with share h, otherwise a class by chance. Then z = b + (q - b) / h with b = 1/4 is, on average, 1 for the true class and 0 for the others.
2. With repaired readings the agreement of two papers comes out as if nobody had misread, however bad the two readers are. As read it comes out too low.
3. How often two readers of the same paper agree, beyond chance, is the product of their shares h. So three readers tell their shares without anybody who knows the truth.
4. A source that knows only the class of a report, and nothing about the alloy, seems to foretell which reports are confirmed. Compared inside a class this gap is zero.
5. The commonest class of an alloy names the next paper at least as often as one other paper does, and never more often than a bound that follows from the agreement of two papers (Cover and Hart, 1967).
6. Alloys that stand in one paper are not independent. A standard error that adds their products is right; one that forgets them is too small."""
import itertools
import math
import os
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "study"))
from recount_from_alloys import error, gap                                   # noqa: E402

DONE = []


def check(name, good, more=""):
    DONE.append(bool(good))
    print(f"{'PASS' if good else 'FAIL'}  {name} {more}", flush=True)


def read(g, true, h):
    """what a reader names who is right with share h and guesses otherwise"""
    return np.where(g.random(len(true)) < h, true, g.integers(0, 4, len(true)))


def repaired(named, h):
    return .25 + (np.eye(4)[named] - .25) / h


def main():
    many = 10 if "--full" in sys.argv else 1
    g = np.random.default_rng(7)
    n = 200_000 * many
    far = 0.0
    for h in (.5, .7, .9, 1):
        true = g.integers(0, 4, n)
        z = repaired(read(g, true, h), h)
        far = max(far, *(abs(z[true == a, c].mean() - (a == c)) for a in range(4) for c in range(4)))
    check("1. a repaired reading is right on average", far < .02, f"largest difference {far:.3f}")

    share = g.dirichlet([.5] * 4, 60)
    alloy = g.integers(0, 60, n)
    draw = lambda: (share[alloy].cumsum(1) < g.random(n)[:, None]).sum(1).clip(max=3)      # noqa: E731
    one, two = draw(), draw()
    truth = float((one == two).mean())
    worst, low = 0.0, []
    for h1, h2 in ((.9, .9), (.6, .9), (.6, .5)):
        a, b = read(g, one, h1), read(g, two, h2)
        worst = max(worst, abs(float((repaired(a, h1) * repaired(b, h2)).sum(1).mean()) - truth))
        low.append(float((a == b).mean()))
    check("2. agreement of two papers after the repair", worst < .015, f"true {truth:.3f}, largest difference {worst:.3f}")
    check("2. as read it is too low", max(low) < truth, "as read " + ", ".join(f"{x:.3f}" for x in low))

    h = (.95, .8, .6)
    names = [read(g, one, x) for x in h]
    r = {p: (float((names[p[0]] == names[p[1]]).mean()) - .25) / .75 for p in itertools.combinations(range(3), 2)}
    got = (math.sqrt(r[0, 1] * r[0, 2] / r[1, 2]), math.sqrt(r[0, 1] * r[1, 2] / r[0, 2]), math.sqrt(r[0, 2] * r[1, 2] / r[0, 1]))
    check("3. three readers tell their shares", max(abs(a - b) for a, b in zip(got, h)) < .02, " ".join(f"{a:.2f} (true {b})" for a, b in zip(got, h)))

    confirmed, supported = (.9, .7, .5, .3), (.9, .8, .4, .2)                  # for each class: how often other papers confirm it, how often the source names it, without looking at the alloy
    inside, together = [], []
    for _ in range(200 * many):
        J = []
        for a in range(150):
            c = int(g.integers(0, 4))
            y = float(g.random() < confirmed[c])
            J.append((a, "FBDO"[c], 1.0, [y] * 3, bool(g.random() < supported[c])))
        inside.append(gap(J, [])[0]["value"])
        together.append(gap(J, [], within=False)[0]["value"])
    se = np.std(inside) / math.sqrt(len(inside))
    check("4. a source that knows the class alone: no gap inside a class", abs(np.mean(inside)) < 4 * se, f"{np.mean(inside):+.1f} points on average, but {np.mean(together):+.1f} over all classes together")
    check("4. and a gap over all classes together", np.mean(together) > 15)

    p = np.vstack([g.dirichlet([a] * 4, 20_000 * many) for a in (.2, 1, 5)])
    L, top = (p ** 2).sum(1), p.max(1)
    bound = .25 + np.sqrt(.75 * np.maximum(L - .25, 0))
    check("5. the commonest class lies between the agreement of two papers and the bound", (top >= L - 1e-12).all() and (top <= bound + 1e-12).all(), f"{len(p):,} alloys")
    x = np.linspace(.25, 1, 50)
    q = np.stack([x, *[(1 - x) / 3] * 3], 1)
    check("5. the bound is reached if the other three classes are equally rare", np.allclose(.25 + np.sqrt(.75 * np.maximum((q ** 2).sum(1) - .25, 0)), x))

    sizes = [1] * 40 + [2] * 20 + [4] * 10 + [12] * 3
    first = np.cumsum([0, *sizes])
    pairs = [(a, b) for s, f in zip(sizes, first) for a, b in itertools.combinations(range(f, f + s), 2)]
    paper = np.repeat(np.arange(len(sizes)), sizes)
    means, right, naive = [], [], []
    for _ in range(1500 * many):
        v = g.normal(0, 1, len(sizes))[paper] + g.normal(0, 1, len(paper))
        d = dict(enumerate(((v - v.mean()) / len(v)).tolist()))
        means.append(v.mean())
        right.append(error(d, pairs))
        naive.append(math.sqrt(sum(x * x for x in d.values())))
    spread = float(np.std(means))
    size = lambda x: float(np.sqrt(np.mean(np.square(x)))) / spread          # noqa: E731
    check("6. standard error with the products of alloys in one paper", abs(size(right) - 1) < .12, f"{size(right):.2f} times the true spread")
    check("6. without them it is too small", size(naive) < .8, f"{size(naive):.2f} times")
    print(f"{sum(DONE)} of {len(DONE)} statements hold")
    return 0 if all(DONE) else 1


if __name__ == "__main__":
    sys.exit(main())
