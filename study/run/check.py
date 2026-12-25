#!/usr/bin/env python3
"""The check list between the two openings (first half of the alloys only). Every line prints PASS or FAIL.

usage: check.py COMPILED EXPECTED_COUNTS [--halves 1]
EXPECTED_COUNTS: result.json of the dress rehearsal, in which all phases were made up. The drawn lines of sample_1.csv are read by eye."""
import argparse
import json
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np

import common
from second_paper import agree, phases

a = argparse.ArgumentParser()
a.add_argument("compiled")
a.add_argument("expected")
a.add_argument("--halves", default="1")
a.add_argument("--seal", default="SEAL.txt")
a = a.parse_args()
bad = 0


def line(good, *text):
    global bad
    bad += not good
    print("PASS" if good else "FAIL", *text)


r = common.load(a.compiled, tuple(int(x) for x in a.halves.split(",")), a.seal)
q = r.share("four")
for c in "ABCM":
    s = 100 * np.nanmean(q[c], 0)
    line(s.min() >= 2 and s.max() <= 75, f"classes of collection {c} between 2 and 75 percent:", ", ".join(f"{n} {x:.1f}" for n, x in zip(phases.FOUR, s)))
h = agree.Reading(q, r.p)
line(h.a > .75, f"share of right readings of A above 0.75: {h.a:.3f}")
line(h.b > .6, f"share of right readings of B above 0.6: {h.b:.3f}")
print("      share of right readings of the people:", round(h.people, 3))
for k, v in h.rates.items():
    print("     ", k, None if v is None else f"{v[0]:.3f} (standard error {v[1]:.3f}, {v[2]} reports)")


def numbers(x, name=""):
    if isinstance(x, dict):
        for k, v in x.items():
            yield from numbers(v, f"{name}/{k}")
    elif isinstance(x, (int, float)) and not isinstance(x, bool):
        yield name, x


got, want = (dict(numbers({k: v for k, v in json.load(open(p)).items() if k in ("sets", "ways", "read_twice", "cast")})) for p in (os.path.join(a.compiled, "result.json"), a.expected))
off = {k: (want[k], got.get(k)) for k in want if abs(got.get(k, 0) - want[k]) > max(.03 * want[k], 3)}
line(not off, f"{len(want)} counts of alloys, papers and reports within 3 percent (or 3) of the rehearsal", off or "")
print("all passed" if not bad else f"{bad} failed")
