"""Predictions for alloys that a model has never seen, with settings chosen inside the training papers.

Hidden from a model that foretells an alloy: the alloy, its near twins (at most one percent of the atoms exchanged) and every paper that reports it.
The repeated alloys stand in 20 groups by checksum; the settings are chosen for five blocks of four groups each, by five folds inside what is left."""
import collections
import time

import numpy as np

from . import alloys, predictors, reports

GROUPS, BLOCKS, FOLDS, SEED = 20, 5, 5, 20261225


class Study:
    """Everything that the models see: one row of inputs per alloy, the table of reports, near twins, distances."""

    def __init__(self, r, tables, scheme="four"):
        self.r, self.scheme = r, scheme
        self.x = predictors.amounts(r.keys)
        self.raw = predictors.descriptors(self.x, tables)
        self.d = predictors.fill(self.raw)
        self.inputs = {"amounts": 100 * self.x[:, self.x.any(0)], "descriptors": self.d}
        self.inputs["both"] = np.hstack([self.inputs["amounts"], self.d])
        near = alloys.near_twins(r.keys)
        place = {k: i for i, k in enumerate(r.keys)}
        self.twins = [sorted(place[t] for t in near.get(k, ())) for k in r.keys]
        self.q = r.share(scheme)
        self.k = self.q["A"].shape[1]
        self.papers_of = collections.defaultdict(set)
        for a, p in zip(r.a, r.p):
            self.papers_of[a].add(p)
        self.dist = {}
        self.seen = {t: self._mean([c for c in t if c in reports.READERS]) for t in ("AB", "ABCM", "ACM", "CM")}
        self.target = self.seen["AB"]

    def _mean(self, readers, q=None):
        z = np.stack([(q or self.q)[c] for c in readers])
        n = (~np.isnan(z[:, :, 0])).sum(0)
        out = np.nansum(z, 0) / np.maximum(n, 1)[:, None]
        out[n == 0] = np.nan
        return out

    def distances(self, kind):
        if kind not in self.dist:
            self.dist[kind] = predictors.distance(kind, self.x, self.x, self.d, self.d).astype(np.float32)
        return self.dist[kind]

    def visible(self, hidden, mask=None):
        """Units that a model may see when these alloys are hidden."""
        hide = set(hidden)
        for a in hidden:
            hide.update(self.twins[a])
        papers = set().union(*[self.papers_of[a] for a in hidden]) if len(hidden) else set()
        ok = ~np.isin(self.r.a, sorted(hide)) & ~np.isin(self.r.p, sorted(papers)) & ~self.r.review[self.r.p]
        return ok if mask is None else ok & mask

    def weights(self, mask, tables, how):
        """Weights of the classes for every alloy: each report one, each alloy one, or in between."""
        v = self.seen[tables]
        u = np.nonzero(mask & ~np.isnan(v[:, 0]))[0]
        t = np.stack([np.bincount(self.r.a[u], v[u, c], len(self.r.alloys)) for c in range(self.k)], 1)
        n = np.maximum(t.sum(1, keepdims=True), 1e-12)
        return t if how == "report" else t / n if how == "alloy" else t / np.sqrt(n)

    def foretell(self, family, setting, mask, new, seed=SEED):
        """Class shares for the alloys `new` from the units of the mask."""
        t = self.weights(mask, setting["tables"], setting["weight"])
        old = np.nonzero(t.sum(1) > 0)[0]
        if family == "nearest alloys":
            return predictors.neighbours(self.distances(setting["distance"])[np.ix_(new, old)], t[old], setting)
        x = self.inputs[setting["inputs"]]
        return predictors.LEARN[family](x[old], t[old], x[new], setting, seed)

    def foretell_in_state(self, family, setting, mask, new, state="cast", seed=SEED):
        """The same for alloys in one state of processing. The model learns from all reports and gets the state as three more inputs;
        the nearest alloys are taken among reports in that state."""
        kinds, rows, t = ("cast", "heat", "powder"), [], []
        if not hasattr(self, "by_state"):
            self.by_state = {}
            for k in kinds + ("",):
                q = self.r.share(self.scheme, k)
                self.by_state[k] = {tables: self._mean([c for c in tables], q) for tables in ("AB", "ABCM", "ACM", "CM")}
        if family == "nearest alloys":
            kept, self.seen = self.seen, self.by_state[state]
            try:
                return self.foretell(family, setting, mask, new, seed)
            finally:
                self.seen = kept
        for n, k in enumerate(kinds + ("",)):
            v = self.by_state[k][setting["tables"]]
            u = np.nonzero(mask & ~np.isnan(v[:, 0]))[0]
            w = np.stack([np.bincount(self.r.a[u], v[u, c], len(self.r.alloys)) for c in range(self.k)], 1)
            old = np.nonzero(w.sum(1) > 0)[0]
            rows += [(a, n) for a in old]
            t.append(w[old])
        rows, t = np.array(rows), np.vstack(t)
        n = t.sum(1, keepdims=True)
        t = t if setting["weight"] == "report" else t / n if setting["weight"] == "alloy" else t / np.sqrt(n)
        x, told = self.inputs[setting["inputs"]], np.vstack([np.eye(3), np.zeros(3)])
        old = np.hstack([x[rows[:, 0]], told[rows[:, 1]]])
        z = np.hstack([x[new], np.repeat(told[[kinds.index(state)]], len(new), 0)])
        return predictors.LEARN[family](old, t, z, setting, seed)

    def group(self, a):
        return alloys.lot(self.r.keys[a], "group", GROUPS)

    def repeated(self):
        """Alloys with two reports of A or B from papers that are no reviews and have no author in common."""
        i, _ = self.r.pairs(use=~np.isnan(self.target[:, 0]))
        return np.unique(self.r.a[i])

    def inner(self, block, fold, rep):
        """Units to learn from and alloys to be foretold in one inner fold of a block."""
        outer = self.visible([a for a in rep if self.group(a) % BLOCKS == block])
        left = np.unique(self.r.a[outer & ~np.isnan(self.target[:, 0])])
        val = np.array([a for a in left if alloys.lot(self.r.keys[a], "fold", FOLDS) == fold])
        return outer, self.visible(val, outer), val

    def right(self, shares, val, mask):
        """Sum over the alloys of the share of their reports that are named rightly, and the number of alloys."""
        u = np.nonzero(mask & ~np.isnan(self.target[:, 0]) & np.isin(self.r.a, val))[0]
        g = np.full(len(self.r.alloys), -1)
        g[val] = shares.argmax(1)
        hit = self.target[u, g[self.r.a[u]]]
        a, inv = np.unique(self.r.a[u], return_inverse=True)
        return float((np.bincount(inv, hit) / np.bincount(inv)).sum()), len(a)


_S = {}


def _start(study, rep):
    _S["study"], _S["rep"], _S["inner"] = study, rep, {}


def try_setting(task):
    """(family, number of the setting, block, fold) -> its sum of right shares, the number of alloys, a message if it failed, processor seconds."""
    family, n, block, fold = task
    t0 = time.process_time()
    s, setting = _S["study"], predictors.draw(family, n, SEED)
    if (block, fold) not in _S["inner"]:
        _S["inner"].clear()
        _S["inner"][block, fold] = s.inner(block, fold, _S["rep"])
    outer, learn, val = _S["inner"][block, fold]
    try:
        total, count = s.right(s.foretell(family, setting, learn, val), val, outer)
    except Exception as e:                                                                    # a setting that cannot be fitted loses
        return task, 0.0, len(val), f"{type(e).__name__}: {e}"[:120], time.process_time() - t0
    return task, total, count, "", time.process_time() - t0


def choose(scores):
    """{(family, setting, block): share right} -> best setting of every family and best family for every block; ties go to the smaller number."""
    best, winner = {}, {}
    for (family, n, block), v in sorted(scores.items(), key=lambda z: (z[0][2], predictors.FAMILIES.index(z[0][0]), z[0][1])):
        if (family, block) not in best or v > best[family, block][1] + 1e-12:
            best[family, block] = (n, v)
    for (family, block), (n, v) in sorted(best.items(), key=lambda z: (z[0][1], predictors.FAMILIES.index(z[0][0]))):
        if block not in winner or v > best[winner[block], block][1] + 1e-12:
            winner[block] = family
    return best, winner
