"""python -m tanik.selftest: about half a minute, because a forest is grown twice. The vote of similar alloys against plain loops, a forest that must not see what it foretells, and wrong input that has to be refused."""
import math
import sys

import numpy as np

from . import CLASSES, __version__, ask, ask_all, repeat_first, similar
from .core import BANDS, COUNTS, KEYS, NAMES, PAPERS, _inputs, band, class_of, read


def main():
    ok = []

    def check(name, good):
        ok.append(bool(good))
        print(f"{'PASS' if good else 'FAIL'}  {name}", flush=True)
    check(f"the table: {len(NAMES):,} alloys, {int(PAPERS.sum()):,} reports", len(NAMES) == len(set(KEYS)) and abs(COUNTS.sum() - PAPERS.sum()) < .5)
    check("formulas and phases in words", read("AlCoCrFeNi") == read("Al20Co20Cr20Fe20Ni20") and dict(read("Al0.5CoCrFeNi"))["Al"] == 111 and [class_of(w) for w in ("FCC", "B2", "fcc + bcc", "FCC + sigma", "Laves")] == [0, 1, 2, 3, 3])
    near, vote = similar("AlCoCrFeNi")
    d = _inputs(KEYS)[1]
    use = [i for i in range(len(KEYS)) if COUNTS[i].sum() > 0]
    m, s, me = d[use].mean(0) * 0, None, _inputs([read("AlCoCrFeNi")])[1][0]
    twins = {i for i in use if tuple(e for e, _ in KEYS[i]) == ("Al", "Co", "Cr", "Fe", "Ni") and sum(abs(a - b) for (_, a), (_, b) in zip(KEYS[i], read("AlCoCrFeNi"))) <= 20}
    use = [i for i in use if i not in twins]
    m, s = d[use].mean(0), d[use].std(0) + 1e-12
    far = sorted((math.sqrt(sum(((a - c) / b) ** 2 for a, b, c in zip(me, s, d[i]))), i) for i in use)
    edge = far[24][0]
    votes = [(1 / (f + 1) ** 2, COUNTS[i] / COUNTS[i].sum()) for f, i in far if f <= edge + 1e-9]
    want = sum(w * q for w, q in votes) / sum(w for w, _ in votes)
    check(f"the vote of the {len(near)} most similar alloys equals plain loops, and the alloy itself has no vote", np.allclose([vote[c] for c in CLASSES], want, atol=1e-9) and all(a.alloy != "Al20.0Co20.0Cr20.0Fe20.0Ni20.0" for a in near))
    a = ask("AlCoCrFeNi", "FCC")
    check(f"one alloy: {a.papers} papers, {100 * a.named['only fcc']:.0f} of 100 name only fcc; the model gives it {100 * a.share:.0f} %", a.papers > 200 and a.share < .3 and a.fifth <= 2 and abs(sum(a.model.values()) - 1) < 1e-9)
    b = repeat_first([("CoCrFeNi", "FCC"), ("AlCoCrFeNi", "FCC"), ("TiZrHfNbTa", "BCC")])
    check("a table of reports in the order of its support", [x.alloy[:2] for x in b][0] == "Al" and b[0].share <= b[1].share <= b[2].share)
    check("more support, more often confirmed", BANDS["confirmed"][0] < BANDS["confirmed"][1] < BANDS["confirmed"][2] and band(0.0)[0] == 1 and band(1.0)[0] == 5)
    said = []
    for bad in (lambda: ask("AlCo"), lambda: ask("AlxCoCrFeNi"), lambda: ask("Al-Co-Cr"), lambda: ask("Al20Co20Cr20Fe20Ni20 wt%"), lambda: ask("AlCoCrFeNi", "nice"), lambda: ask("TiC2N2"), lambda: repeat_first([("CoCrFeNi", None)]), lambda: ask_all([("Xx2Co", "FCC")]), lambda: ask(None)):
        try:
            bad()
        except ValueError as e:
            said.append(len(str(e)) > 15)
    check("nine kinds of wrong input are refused in words", said == [True] * 9)
    print(f"{sum(ok)} of {len(ok)} checks passed, tanik {__version__}")
    return 0 if all(ok) else 1


if __name__ == "__main__":
    sys.exit(main())
