"""Table of reports.

A report is what one paper says about one alloy, as one reader took it down: the set of its different (state, phases) lines.
A paper that names several classes for an alloy counts for each of them with its share."""
import collections
import csv
import hashlib

import numpy as np

from . import alloys, phases

READERS = "ABCM"                    # A and B were read by language models, C and M by people


def clean(entries, count=None):
    """Alloys of at least three elements with phases and a paper; count collects what is left out."""
    count = count if count is not None else {}
    out = []
    for e in entries:
        why = "no paper" if not e["paper"] else "no formula" if e["alloy"] is None else "no alloy of three elements" if not alloys.is_alloy(e["alloy"]) else "no phases" if not e["letters"] else "used"
        count[e["reader"], why] = count.get((e["reader"], why), 0) + 1
        if why == "used":
            out.append(e)
    return out


def table(entries):
    """Sorted different lines (alloy, paper, reader, state, letters)."""
    return sorted({(alloys.name(e["alloy"]), e["paper"], e["reader"], e["state"] or "", "".join(sorted(e["letters"]))) for e in entries})


def scramble(text, secret):
    """Exclusive or with a stream made from the secret; the same call opens what it closed."""
    data, out, n = text if isinstance(text, bytes) else text.encode(), bytearray(), 0
    while len(out) < len(data):
        out += hashlib.sha256(f"{secret}:{n}".encode()).digest()
        n += 1
    return bytes(a ^ b for a, b in zip(data, out))


def write_lines(path, lines):
    with open(path, "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f)
        w.writerow(["alloy", "paper", "reader", "state", "letters"])
        w.writerows(lines)


def read_lines(text):
    return [tuple(r) for r in csv.reader(text.splitlines())][1:]


class Reports:
    """The table as arrays. unit = one alloy in one paper; share(scheme, state)[reader] = class shares of every unit, nan where that reader has none."""

    def __init__(self, lines, papers=None, common=()):
        self.lines = [tuple(x) for x in lines]
        self.alloys = sorted({x[0] for x in self.lines})
        self.papers = sorted({x[1] for x in self.lines})
        ia, ip = {k: i for i, k in enumerate(self.alloys)}, {p: i for i, p in enumerate(self.papers)}
        units = sorted({(ia[x[0]], ip[x[1]]) for x in self.lines})
        self.unit = {u: i for i, u in enumerate(units)}
        self.a, self.p = (np.array([u[i] for u in units], int) for i in (0, 1))
        self.keys = [tuple((e, int(round(float(n) * 10))) for e, n in alloys.re.findall(r"([A-Z][a-z]?)([\d.]+)", k)) for k in self.alloys]
        facts = papers or {}
        self.year = np.array([facts.get(p, (None, False, True))[0] or 0 for p in self.papers])
        self.review = np.array([bool(facts.get(p, (None, False, True))[1]) for p in self.papers])
        self.known = np.array([bool(facts.get(p, (None, False, True))[2]) for p in self.papers])
        self.common = {(ip[p], ip[q]) for p, q in common if p in ip and q in ip}
        self._ix = [(self.unit[ia[x[0]], ip[x[1]]], x[2], x[3], frozenset(x[4])) for x in self.lines]

    def share(self, scheme="four", state=None):
        classes, name = phases.SCHEMES[scheme]
        seen = collections.defaultdict(set)
        for u, r, s, letters in self._ix:
            if state is None or s == state:
                seen[r, u].add((s, name(letters)))
        q = {r: np.full((len(self.a), len(classes)), np.nan) for r in READERS}
        for (r, u), lines in seen.items():
            v = np.zeros(len(classes))
            for _, c in lines:
                v[classes.index(c)] += 1
            q[r][u] = v / v.sum()
        return q

    def pairs(self, independent=True, use=None):
        """Ordered pairs (i, j) of units: the same alloy in two papers that are no reviews and have no author in common (or have one)."""
        ok = ~self.review[self.p] & self.known[self.p]
        if use is not None:
            ok &= use
        members, i, j = collections.defaultdict(list), [], []
        for u in np.nonzero(ok)[0]:
            members[self.a[u]].append(u)
        for m in members.values():
            for n, u in enumerate(m):
                for v in m[n + 1:]:
                    x, y = self.p[u], self.p[v]
                    if ((min(x, y), max(x, y)) in self.common) != independent:
                        i += [u, v]
                        j += [v, u]
        return np.array(i, int), np.array(j, int)
