"""What do papers say about an alloy, what about the alloys most like it, and what does a model expect that has not seen it? And how often is a report with so little support confirmed by another paper?

Four classes: only fcc (with its ordered form L1_2), only bcc (with B2), fcc and bcc, and "a further phase" (anything else beside or instead: hexagonal, sigma, Laves, carbides, glass and so on)."""
import csv
import json
import os
import re

import numpy as np

from . import alloys, phases, predictors

HERE = os.path.dirname(os.path.abspath(__file__))
CLASSES = ("only fcc", "only bcc", "fcc and bcc", "a further phase")
FOREST = {"trees": 300, "extra": True, "share": 0.4, "leaf": 3}             # the setting that the study chose for four of its five blocks of alloys
SEED = 20261225
ALIKE = 25                                                                  # so many alloys count as the most similar ones


def _load():
    with open(os.path.join(HERE, "alloys.csv"), encoding="utf-8", newline="") as f:
        rows = list(csv.DictReader(f))
    names = [r["alloy"] for r in rows]
    keys = [tuple((e, int(round(10 * float(n)))) for e, n in re.findall(r"([A-Z][a-z]?)([\d.]+)", k)) for k in names]      # as they stand there, in tenths of a percent
    two = np.array([[float(r[c]) for c in ("fcc", "bcc", "both", "further")] for r in rows])
    four = np.array([[float(r[c + "_all"]) for c in ("fcc", "bcc", "both", "further")] for r in rows])
    with open(os.path.join(HERE, "elements.json"), encoding="utf-8") as f:
        t = json.load(f)
    t["pairs"] = {k: v for a, b, v in t["pairs"] for k in ((a, b), (b, a))}
    with open(os.path.join(HERE, "bands.json"), encoding="utf-8") as f:
        bands = json.load(f)
    return names, keys, np.array([int(r["papers"]) for r in rows]), two, four, t, bands


NAMES, KEYS, PAPERS, COUNTS, COUNTS_ALL, TABLES, BANDS = _load()
PLACE = {k: i for i, k in enumerate(KEYS)}
_X = predictors.amounts(KEYS)
_RAW = predictors.descriptors(_X, TABLES)
_MIDDLE = np.nanmedian(_RAW, 0)
_D = predictors.fill(_RAW)
_COLUMNS = _X.any(0)


def read(formula):
    """Formula -> composition in tenths of an atomic percent, sorted by element. Percent by weight is refused, and so are names that leave an amount open."""
    k = None
    if isinstance(formula, str):
        s = re.sub(r"\s", "", formula)
        x = {}
        if re.fullmatch(r"(?:[A-Z][a-z]?(?:\d+\.?\d*|\.\d+)?)+", s):          # nothing but symbols and amounts. The reader of the experiments takes the W and T of MoNbWTa for "wt", percent by weight
            for e, n in re.findall(r"([A-Z][a-z]?)(\d+\.?\d*|\.\d+)?", s):
                x[e] = x.get(e, 0) + alloys.Fraction(n or 1)
        k = alloys.key(x if x and all(e in alloys.NUMBER for e in x) and sum(x.values()) > 0 else alloys.read_formula(formula))
    if k is None:
        raise ValueError(f"cannot read the composition {formula!r}: write atomic parts, for example Al0.5CoCrFeNi or Fe50Mn30Co10Cr10")
    if not alloys.is_alloy(k):
        raise ValueError(f"{formula!r}: the table holds alloys of at least three elements with at most a third of nonmetals")
    lost = [e for e, _ in k if e not in TABLES["radius"] or e not in TABLES["melting"]]
    if lost:
        raise ValueError(f"{formula!r}: no element data for {', '.join(lost)}")
    return k


def class_of(words, k=None):
    """Phases in words, such as "FCC + sigma" or "bcc, B2" -> number of the class"""
    if words in CLASSES:
        return CLASSES.index(words)
    letters = phases.read_phases(words, k) if isinstance(words, str) else None
    if not letters:
        raise ValueError(f"cannot read the phases {words!r}: write for example FCC, BCC + B2, FCC + BCC, or FCC + sigma")
    return phases.FOUR.index(phases.four(letters))


def _inputs(keys):
    x = predictors.amounts(keys)
    d = predictors.descriptors(x, TABLES)
    return x, np.where(np.isnan(d), _MIDDLE, d)


def _twins(k):
    """places of this alloy and of its near twins (at most one percent of the atoms exchanged)"""
    same = tuple(e for e, _ in k)
    return [i for i, o in enumerate(KEYS) if tuple(e for e, _ in o) == same and alloys.exchanged(k, o) <= 1 + 1e-9]


def foretell(keys, hide=True):
    """Class shares of the forest for these compositions. hide: the alloys themselves and their near twins are taken out of the table before the forest is grown, so that it has not seen them.
    Needs scikit-learn and some seconds for each call, whatever the number of alloys."""
    x, d = _inputs(keys)
    t = COUNTS_ALL.copy()
    if hide:
        t[sorted({i for k in keys for i in _twins(k)})] = 0
    old = np.flatnonzero(t.sum(1) > 0)
    return predictors.forest(np.hstack([100 * _X[old][:, _COLUMNS], _D[old]]), t[old], np.hstack([100 * x[:, _COLUMNS], d]), FOREST, SEED)


class Alike:
    """One of the most similar alloys: alloy, distance (in the 15 descriptors), papers, shares (class -> share of its papers), weight in the vote"""

    def __init__(self, **k):
        self.__dict__.update(k)

    def __repr__(self):
        return f"{self.alloy} ({self.papers} paper{'s' * (self.papers != 1)}: {_words(self.shares)})"


def _words(shares, least=0.005):
    return ", ".join(f"{100 * v:.0f} % {c}" for c, v in sorted(shares.items(), key=lambda x: -x[1]) if v >= least)


def similar(formula, k=ALIKE):
    """The k alloys of the table that are most like this one (the alloy itself and its near twins are left out), and their vote: class -> share. Nearer alloys count more."""
    key = read(formula) if isinstance(formula, str) else formula
    x, d = _inputs([key])
    ok = (COUNTS.sum(1) > 0) & ~np.isin(np.arange(len(KEYS)), _twins(key))
    old = np.flatnonzero(ok)
    far = predictors.distance("descriptors", x, _X[old], d, _D[old])[0]
    edge = np.partition(far, k - 1)[k - 1]
    near = np.flatnonzero(far <= edge + 1e-9)
    near = near[np.lexsort((old[near], far[near]))]
    q = COUNTS[old[near]] / COUNTS[old[near]].sum(1, keepdims=True)
    w = 1 / (far[near] + 1) ** 2
    vote = (w[:, None] * q).sum(0) / w.sum()
    return [Alike(alloy=NAMES[old[i]], distance=float(far[i]), papers=int(PAPERS[old[i]]), shares=dict(zip(CLASSES, q[n].tolist())), weight=float(w[n] / w.sum())) for n, i in enumerate(near)], dict(zip(CLASSES, vote.tolist()))


def band(share):
    """The fifth of our reports in which a report with this share of the model falls: (number from 1, the least supported, to 5; of 100 such reports another paper confirmed so many)"""
    n = int(np.searchsorted(BANDS["edges"], share, side="right"))
    return n + 1, BANDS["confirmed"][n]


class Answer:
    """alloy; papers (in the table, on this very alloy) and named (class -> share of these papers); similar (list) and vote (class -> share); model (class -> share); expected (the class that the model names);
    and, if a report was given: reported (its class), share (what the model gives this class), fifth (1 to 5) and confirmed (of 100 reports with so much support another paper confirmed so many)"""

    def __init__(self, **k):
        self.__dict__.update(k)

    def __str__(self):
        out = [self.alloy]
        out.append(f"  papers in the table: {self.papers}" + (f" ({_words(self.named)})" if self.papers else ""))
        out.append(f"  {len(self.similar)} most similar alloys: {_words(self.vote)}")
        if self.distance > BANDS["far"]:
            out.append("  careful: no alloy of the table is much like this one")
        out.append(f"  model that has not seen this alloy: {_words(self.model)}")
        if self.reported:
            out.append(f"  reported: {self.reported}; the model gives it {100 * self.share:.0f} %. Of 100 reports with so {'little' if self.fifth < 3 else 'much'} support, another paper confirmed {self.confirmed}.")
            if self.fifth == 1:
                out.append("  Read the paper again; if it says so, this is a measurement to repeat first.")
        return "\n".join(out)


def ask(formula, reported=None):
    """Everything about one alloy; reported: the phases that a paper names, in words"""
    return ask_all([(formula, reported)])[0]


def ask_all(reports):
    """The same for a list of (formula, reported phases or None). The model is grown once, without any of these alloys."""
    keys = [read(f) for f, _ in reports]
    told = [None if w in (None, "") else class_of(w, k) for (_, w), k in zip(reports, keys)]
    out = []
    for k, y, p in zip(keys, told, foretell(keys)):
        near, vote = similar(k)
        i, model = PLACE.get(k), dict(zip(CLASSES, p.tolist()))
        n = int(PAPERS[i]) if i is not None else 0
        a = Answer(alloy=alloys.name(k), papers=n, named=dict(zip(CLASSES, (COUNTS[i] / COUNTS[i].sum()).tolist())) if n else {}, similar=near, distance=near[0].distance, vote=vote, model=model, expected=CLASSES[int(p.argmax())],
                   reported=None if y is None else CLASSES[y], share=None if y is None else float(p[y]))
        a.fifth, a.confirmed = band(a.share) if y is not None else (None, None)
        out.append(a)
    return out


def repeat_first(reports):
    """Reports in the order in which they deserve a second look: the least supported first. reports: list of (formula, phases in words)."""
    if any(w in (None, "") for _, w in reports):
        raise ValueError("every report needs its phases")
    return sorted(ask_all(reports), key=lambda a: (a.share, a.alloy))
