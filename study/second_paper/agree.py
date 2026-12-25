"""How often does a source name the class of a report? Agreement of papers, right predictions, repair of misreadings, intervals.

A reader names the class of the paper with share h, otherwise a class by chance (b: all classes alike, or as often as they occur). A reported class is a
vector q of zeros and a one, and z = b + (q - b) / h is right on average. With these repaired vectors two papers agree in z.z' and a prediction g is right
in z.g of all cases. Each alloy has the same weight; inside it each report that is foretold; for it each other paper."""
import numpy as np


class Reading:
    """Shares h of right readings with their uncertainty, from reports that two readers took down.

    A and B agree beyond chance in h_A h_B of the cases. Both are taken as equally good (tilt 1/2); tilt 0 puts all differences on B, tilt 1 on A.
    The share of the people follows from their agreement with A. If `people` is given, it is set instead, and h_A and h_B follow from it."""

    def __init__(self, q, papers, people=None, base=None, tilt=0.5):
        k = q["A"].shape[1]
        b = self.base = np.full(k, 1 / k) if base is None else np.asarray(base, float)
        q = dict(q, P=np.where(np.isnan(q["C"]), q["M"], q["C"]))
        def rate(x, y):
            """Estimate of h_x h_y and its standard error over papers."""
            m = ~np.isnan(q[x][:, 0]) & ~np.isnan(q[y][:, 0])
            if not m.any():
                return None
            both = ((q[x][m] - b) * (q[y][m] - b)).sum(1)
            size = (((q[x][m] - b) ** 2).sum(1) + ((q[y][m] - b) ** 2).sum(1)) / 2
            r = both.mean() / size.mean()
            e = (both - r * size) / size.mean() / m.sum()
            return r, np.sqrt(np.square(np.bincount(papers[m], e)).sum()), int(m.sum())
        self.rates = {"A with B": rate("A", "B"), "A with C": rate("A", "C"), "A with M": rate("A", "M"), "C with M": rate("C", "M"), "B with C": rate("B", "C"), "B with M": rate("B", "M"), "A with people": rate("A", "P"), "B with people": rate("B", "P")}
        ap, ab = self.rates["A with people"], self.rates["A with B"]
        cut = lambda x: float(min(max(x, .05), 1.0))
        def solve(ap, ab):
            if people is not None:
                a = cut(ap / people) if ap is not None else 1.0
                return a, cut(ab / a) if ab is not None else 1.0, people
            r = cut(ab) if ab is not None else 1.0
            return r ** tilt, r ** (1 - tilt), cut(ap / r ** tilt) if ap is not None else 1.0
        self.a, self.b, self.people = solve(ap and ap[0], ab and ab[0])
        moved = [solve(ap[0] + d1, ab[0] + d2) for d1, d2 in ((ap[1], 0.0), (0.0, ab[1]))] if ap and ab else []
        self.moves = [dict(A=a, B=b, C=p, M=p, S=1.0) for a, b, p in moved]

    def shares(self):
        """S stands for reports that two readers read alike."""
        return {"A": self.a, "B": self.b, "C": self.people, "M": self.people, "S": 1.0}


class Pattern:
    """The same for misreadings that follow the observed table of A against B instead of chance. Both readers are taken as equally good: if the table of
    the reports that both read has the shares J with margins d, then one reading is the square root of this table, C = d^-1/2 (d^-1/2 J d^-1/2)^1/2 d^1/2
    (row: class of the paper, column: class that is written down), and q C^-1 is right on average."""

    def __init__(self, q):
        m = ~np.isnan(q["A"][:, 0]) & ~np.isnan(q["B"][:, 0])
        J = q["A"][m].T @ q["B"][m]
        J = (J + J.T) / 2 / J.sum()
        d = np.sqrt(J.sum(0))
        w, V = np.linalg.eigh(J / np.outer(d, d))
        self.channel = (V * np.sqrt(np.clip(w, .05, None))) @ V.T * d[None] / d[:, None]
        self.base, self.moves = np.full(len(d), 1 / len(d)), []

    def shares(self):
        return dict.fromkeys("AB", np.linalg.inv(self.channel))


NO_REPAIR = dict.fromkeys("ABCMS", 1.0)


def repaired(q, h, readers, base=None):
    """Mean of the repaired vectors of the readers that took the report down; nan where none did."""
    b = 1 / q[readers[0]].shape[1] if base is None else base
    z = np.stack([q[r] @ h[r] if np.ndim(h[r]) == 2 else b + (q[r] - b) / h[r] for r in readers])
    n = (~np.isnan(z[:, :, 0])).sum(0)
    out = np.nansum(z, 0) / np.maximum(n, 1)[:, None]
    out[n == 0] = np.nan
    return out


def alike(q):
    """Reports that two collections name alike; the two made by people share their parents and do not count as two."""
    people, out = np.where(np.isnan(q["C"]), q["M"], q["C"]), np.full(q["A"].shape, np.nan)
    for x, y in ((q["A"], q["B"]), (q["A"], people), (q["B"], people)):
        same = np.abs(x - y).max(1) < 1e-9                                                    # False where one of them is missing
        out[same] = x[same]
    return out


def per_target(i, j, second, target):
    """For every report j that has a partner: its mean agreement with the partners. Returns the reports and the agreements."""
    m = ~np.isnan(second[i, 0]) & ~np.isnan(target[j, 0])
    i, j = i[m], j[m]
    n = np.bincount(j, minlength=len(target))
    s = np.bincount(j, (second[i] * target[j]).sum(1), len(target))
    t = np.nonzero(n)[0]
    return t, s[t] / n[t], i, j


def over_alloys(alloy, value):
    """Mean of the values inside each alloy: (alloys, means)."""
    a, inv = np.unique(alloy, return_inverse=True)
    return a, np.bincount(inv, value) / np.bincount(inv)


def neighbours_by_paper(alloy, paper, alloys):
    """Which alloys depend on each other because one paper reports both."""
    a = np.searchsorted(alloys, alloy)
    _, p = np.unique(paper, return_inverse=True)
    s = np.zeros((len(alloys), p.max() + 1), np.float32)
    s[a, p] = 1
    return (s @ s.T) > 0


def standard_error(influence, near):
    """influence adds up to the deviation of the estimate; pairs of alloys that share a paper add their product."""
    e = np.asarray(influence, float)
    return float(np.sqrt(max((near * np.outer(e, e)).sum(), (e ** 2).sum())))


def mean_with_error(value, near):
    v = np.asarray(value, float)
    return float(v.mean()), standard_error((v - v.mean()) / len(v), near)


class Estimate(dict):
    """value, half (two standard errors: sampling and reading), low, high, and what went in."""

    @classmethod
    def make(cls, value, sampling, reading=0.0, **more):
        half = 2 * float(np.hypot(sampling, reading))
        return cls(value=float(value), half=half, low=float(value) - half, high=float(value) + half, sampling=2 * float(sampling), reading=2 * float(reading), **more)


def with_reading(f, reading, repair=True):
    """f(h) -> (value, sampling error, more). The uncertainty of h is added by moving each of its two rates by one standard error."""
    if not repair:
        v, s, more = f(NO_REPAIR)
        return Estimate.make(v, s, 0.0, **more)
    v, s, more = f(reading.shares())
    moved = [f(h)[0] - v for h in reading.moves]
    return Estimate.make(v, s, float(np.sqrt(np.square(moved).sum())), **more)


def lead(r, q, pairs, reading, guess, second="AB", target="AB", repair=True, keep=None):
    """Right predictions minus agreement with another paper, on the same reports.

    guess: one row of class shares for every alloy of the table (a row of zeros and a one for a predictor that names one class).
    second, target: readers of the other paper and of the report that is foretold. keep: units that may be used."""
    i, j = pairs
    if keep is not None:
        m = keep[i] & keep[j]
        i, j = i[m], j[m]
    def f(h):
        z2, z1 = repaired(q, h, second, reading.base), repaired(q, h, target, reading.base)
        t, agree, i2, j2 = per_target(i, j, z2, z1)
        right = (z1[t] * guess[r.a[t]]).sum(1)
        a, l = over_alloys(r.a[t], agree)
        _, p = over_alloys(r.a[t], right)
        used = np.unique(np.concatenate([i2, j2]))
        near = neighbours_by_paper(r.a[used], r.p[used], a)
        value, se = mean_with_error(p - l, near)
        lv, lse = mean_with_error(l, near)
        pv, pse = mean_with_error(p, near)
        return value, se, dict(alloys=len(a), reports=len(t), pairs=len(i2), papers=int(len(np.unique(r.p[used]))), another_paper=lv, another_paper_half=2 * lse, right=pv, right_half=2 * pse, per_alloy=dict(alloy=a, another=l, right=p), near=near)
    return with_reading(f, reading, repair)


def joint(r, q, pairs, h, second="AB", target="AB", base=None):
    """Repaired table of shares: class of the report (rows) against class in another paper (columns); each alloy the same weight."""
    i, j = pairs
    z2, z1 = repaired(q, h, second, base), repaired(q, h, target, base)
    m = ~np.isnan(z2[i, 0]) & ~np.isnan(z1[j, 0])
    i, j = i[m], j[m]
    n = np.bincount(j, minlength=len(z1))
    t = np.nonzero(n)[0]
    per_a = np.bincount(r.a[t], minlength=len(r.alloys))
    w = 1 / (n[j] * per_a[r.a[j]] * (per_a > 0).sum())
    return np.einsum("pc,pd,p->cd", z1[j], z2[i], w)


def confirmed(r, q, pairs, reading, guess, second="AB", well_read=None, keep=None, repair=True, within=True):
    """Is a report that a predictor contradicts confirmed by another paper less often than a report of the same class that it confirms?

    well_read: (units, K) class shares of the reports to be judged, taken only from reports whose reading is sure; nan elsewhere.
    Returns the difference (confirmed minus contradicted), inside a class unless within is False, and the two rates."""
    i, j = pairs
    k = guess.shape[1]
    if keep is not None:
        m = keep[i] & keep[j]
        i, j = i[m], j[m]
    named = guess.argmax(1)
    def f(h):
        z = repaired(q, h, second, reading.base)
        m = ~np.isnan(z[i, 0]) & ~np.isnan(well_read[j, 0])
        i2, j2 = i[m], j[m]
        n = np.bincount(j2, minlength=len(z))
        t = np.nonzero(n)[0]
        mean_z = np.stack([np.bincount(j2, z[i2, c], len(z)) for c in range(k)], 1)[t] / n[t][:, None]                # chance that another paper names class c
        a, inv = np.unique(r.a[t], return_inverse=True)
        w = 1 / np.bincount(inv)[inv]
        size, hits = np.zeros((k, 2, len(a))), np.zeros((k, 2, len(a)))
        yes = named[r.a[t]]
        for c in range(k):
            v = w * well_read[t, c]
            for side in (0, 1):
                m2 = (yes == c) == bool(side)
                size[c, side] = np.bincount(inv, v * m2, len(a))
                hits[c, side] = np.bincount(inv, v * m2 * mean_z[:, c], len(a))
        s, b = size.sum(2), hits.sum(2)
        with np.errstate(divide="ignore", invalid="ignore"):
            rate = b / s
        both = np.minimum(s[:, 0], s[:, 1]) if within else None
        influence = np.zeros(len(a))
        if within:
            ok = both > 0
            value = float((both[ok] * (rate[ok, 1] - rate[ok, 0])).sum() / both[ok].sum())
            for c in np.nonzero(ok)[0]:
                share = both[c] / both[ok].sum()
                influence += share * ((hits[c, 1] - rate[c, 1] * size[c, 1]) / s[c, 1] - (hits[c, 0] - rate[c, 0] * size[c, 0]) / s[c, 0])
        else:
            s2, b2 = size.sum(0), hits.sum(0)
            r2 = b2.sum(1) / s2.sum(1)
            value = float(r2[1] - r2[0])
            influence = (b2[1] - r2[1] * s2[1]) / s2[1].sum() - (b2[0] - r2[0] * s2[0]) / s2[0].sum()
        used = np.unique(np.concatenate([i2, j2]))
        near = neighbours_by_paper(r.a[used], r.p[used], a)
        s2, b2 = s.sum(0), b.sum(0)
        return value, standard_error(influence, near), dict(alloys=len(a), reports=len(t), rate_if_confirmed=float(b2[1] / s2[1]), rate_if_contradicted=float(b2[0] / s2[0]), share_contradicted=float(s2[0] / s2.sum()), by_class=dict(rate=rate, weight=s))
    return with_reading(f, reading, repair)


def same_state(states, pairs, reading, second="AB", repair=True):
    """Price of a missing column. states: list of (alloy, paper, state, q) with q = {reader: shares}, one line for each state of a report.
    pairs: allowed pairs of papers as a function (paper, paper) -> bool. Agreement of lines in the same state minus agreement in another state, on alloys that have both."""
    alloy = np.array([x[0] for x in states])
    paper = np.array([x[1] for x in states])
    kind = np.array([x[2] for x in states])
    q = {rd: np.stack([x[3][rd] for x in states]) for rd in "ABCM"}
    i, j = [], []
    order = np.argsort(alloy, kind="stable")
    start = np.searchsorted(alloy[order], np.unique(alloy))
    for lo, hi in zip(start, np.append(start[1:], len(order))):
        m = order[lo:hi]
        for n, u in enumerate(m):
            for v in m[n + 1:]:
                if paper[u] != paper[v] and pairs(paper[u], paper[v]):
                    i.append(u)
                    j.append(v)
    i, j = np.array(i, int), np.array(j, int)
    def f(h):
        z = repaired(q, h, second, reading.base)
        ok = ~np.isnan(z[i, 0]) & ~np.isnan(z[j, 0])
        u, v = i[ok], j[ok]
        agree = (z[u] * z[v]).sum(1)
        same = kind[u] == kind[v]
        n = alloy.max() + 1
        c1, c0 = np.bincount(alloy[u], same, n), np.bincount(alloy[u], ~same, n)
        a = np.nonzero((c1 > 0) & (c0 > 0))[0]
        s1, s0 = np.bincount(alloy[u], agree * same, n)[a] / c1[a], np.bincount(alloy[u], agree * ~same, n)[a] / c0[a]
        used = np.unique(np.concatenate([u, v]))
        used = used[np.isin(alloy[used], a)]
        near = neighbours_by_paper(alloy[used], paper[used], a)
        value, se = mean_with_error(s1 - s0, near)
        return value, se, dict(alloys=len(a), same=float(s1.mean()), other=float(s0.mean()), alloys_with_same=int((c1 > 0).sum()), alloys_with_other=int((c0 > 0).sum()), per_alloy=dict(alloy=a, same=s1, other=s0))
    return with_reading(f, reading, repair)


def others_together(r, q, pairs, h, guess=None, least=2, second="AB", target="AB", base=None):
    """The commonest class among all other independent papers against one other paper, on reports with at least `least` other papers.
    The votes of the others are taken as they were read (a vote cannot be repaired), so both values are a little too low; `one_repaired` is the
    agreement with one other paper after repair. Ties are shared. Returns values per alloy, and the prediction if one is given."""
    i, j = pairs
    votes_of, z2, z1 = repaired(q, NO_REPAIR, second), repaired(q, h, second, base), repaired(q, h, target, base)
    m = ~np.isnan(z2[i, 0]) & ~np.isnan(z1[j, 0])
    i, j = i[m], j[m]
    k = z1.shape[1]
    n = np.bincount(j, minlength=len(z1))
    votes, sums = (np.stack([np.bincount(j, x[i, c], len(z1)) for c in range(k)], 1) for x in (votes_of, z2))
    t = np.nonzero(n >= least)[0]
    top = votes[t] >= votes[t].max(1, keepdims=True) - 1e-9
    top = top / top.sum(1, keepdims=True)
    a, all_ = over_alloys(r.a[t], (z1[t] * top).sum(1))
    out = dict(alloy=a, all_others=all_, one_other=over_alloys(r.a[t], (z1[t] * votes[t]).sum(1) / n[t])[1], one_repaired=over_alloys(r.a[t], (z1[t] * sums[t]).sum(1) / n[t])[1])
    if guess is not None:
        out["prediction"] = over_alloys(r.a[t], (z1[t] * guess[r.a[t]]).sum(1))[1]
    used = np.unique(np.concatenate([i[np.isin(j, t)], t]))
    out["near"] = neighbours_by_paper(r.a[used], r.p[used], a)
    return out


def best_single_class(r, q, pairs, h, target="AB"):
    """The one class that is right most often on the same reports, chosen with hindsight: a lower mark, not a rival."""
    i, j = pairs
    z = repaired(q, h, target)
    t = np.unique(j[~np.isnan(z[j, 0]) & ~np.isnan(z[i, 0])])
    k = z.shape[1]
    rates = [over_alloys(r.a[t], z[t, c])[1].mean() for c in range(k)]
    return int(np.argmax(rates)), [float(x) for x in rates]


def highest_rate(agreement, k):
    """Whoever knows nothing but the composition can name the commonest class at most: between the agreement and this bound (Cover and Hart 1967, Jensen)."""
    return 1 / k + np.sqrt((k - 1) / k * max(agreement - 1 / k, 0))


def verdict(low, high, limit, upper=None):
    """Three outcomes for a claim 'above limit'. With upper: refuted when the interval does not lie above the limit but ends below upper."""
    if low > limit:
        return "held"
    if upper is None:
        return "refuted" if high < limit else "open"
    return "refuted" if high < upper else "open"


def by_class(r, q, pairs, reading, guess=None, second="AB", target="AB", keep=None, repair=True):
    """Of the reports that name a class, how many does another paper (or a prediction) name alike? One estimate per class."""
    i, j = pairs
    if keep is not None:
        m = keep[i] & keep[j]
        i, j = i[m], j[m]
    k, out = q[target[0]].shape[1], []
    for c in range(k):
        def f(h):
            z2, z1 = repaired(q, h, second, reading.base), repaired(q, h, target, reading.base)
            m = ~np.isnan(z2[i, 0]) & ~np.isnan(z1[j, 0])
            i2, j2 = i[m], j[m]
            n = np.bincount(j2, minlength=len(z1))
            t = np.nonzero(n)[0]
            other = np.bincount(j2, z2[i2, c], len(z1))[t] / n[t] if guess is None else guess[r.a[t], c]
            a, num = over_alloys(r.a[t], z1[t, c] * other)
            _, den = over_alloys(r.a[t], z1[t, c])
            rate = num.sum() / den.sum()
            used = np.unique(np.concatenate([i2, j2]))
            near = neighbours_by_paper(r.a[used], r.p[used], a)
            return rate, standard_error((num - rate * den) / den.sum(), near), dict(share=float(den.mean()))
        out.append(with_reading(f, reading, repair))
    return out


def share_right(r, q, reading, guess, alloys, target="AB", repair=True):
    """Share of the reports on some alloys that a prediction names rightly; needs no second paper."""
    pick = np.isin(r.a, alloys) & ~r.review[r.p]
    def f(h):
        z = repaired(q, h, target, reading.base)
        t = np.nonzero(pick & ~np.isnan(z[:, 0]) & ~np.isnan(guess[r.a, 0]))[0]
        a, v = over_alloys(r.a[t], (z[t] * guess[r.a[t]]).sum(1))
        value, se = mean_with_error(v, neighbours_by_paper(r.a[t], r.p[t], a))
        return value, se, dict(alloys=len(a), reports=len(t))
    return with_reading(f, reading, repair)


def draw_papers(r, q, pairs, reading, guess, second="AB", target="AB", draws=500, seed=1):
    """Check of the interval of the lead: papers drawn with replacement, 2.5 and 97.5 percent points."""
    i, j = pairs
    h = reading.shares()
    z2, z1 = repaired(q, h, second, reading.base), repaired(q, h, target, reading.base)
    m = ~np.isnan(z2[i, 0]) & ~np.isnan(z1[j, 0])
    i, j = i[m], j[m]
    agree = (z2[i] * z1[j]).sum(1)
    right = np.where(np.isnan(z1[:, 0]), 0, np.nan_to_num(z1 * guess[r.a]).sum(1))
    rng, out, n = np.random.default_rng(seed), [], len(r.alloys)
    for _ in range(draws):
        w = np.bincount(rng.integers(0, len(r.papers), len(r.papers)), minlength=len(r.papers)).astype(float)[r.p]
        s = np.bincount(j, w[i], len(z1))
        t = np.nonzero((s > 0) & (w > 0))[0]
        l = np.bincount(j, w[i] * agree, len(z1))[t] / s[t]
        d = np.bincount(r.a[t], w[t], n)
        a = np.nonzero(d)[0]
        out.append(((np.bincount(r.a[t], w[t] * (right[t] - l), n)[a]) / d[a]).mean())
    return [float(x) for x in np.percentile(out, [2.5, 97.5])]


def several_papers(r, q, pairs, h, sizes=(1, 2, 3, 5, 10, 20), draws=30, seed=2, second="AB", target="AB", base=None):
    """How often does the commonest class of m other papers, drawn at random, name the next report? Only alloys that have more than max(sizes) others
    would carry all points, so each point is given for the alloys that reach it, beside one other paper on the same alloys."""
    i, j = pairs
    z2, z1 = repaired(q, NO_REPAIR, second), repaired(q, h, target, base)                     # votes are taken as they were read
    m = ~np.isnan(z2[i, 0]) & ~np.isnan(z1[j, 0])
    i, j = i[m], j[m]
    order = np.argsort(j, kind="stable")
    i, j = i[order], j[order]
    t, start, count = np.unique(j, return_index=True, return_counts=True)
    rng, out = np.random.default_rng(seed), []
    for size in sizes:
        got, one, who = [], [], []
        for u, s, n in zip(t, start, count):
            if n < size:
                continue
            others, hit = z2[i[s:s + n]], 0.0
            for _ in range(1 if n == size else draws):
                v = others[rng.choice(n, size, replace=False)].sum(0)
                top = v >= v.max() - 1e-9
                hit += (z1[u] * top).sum() / top.sum()
            got.append(hit / (1 if n == size else draws))
            one.append(float((others @ z1[u]).mean()))
            who.append(r.a[u])
        a, x = over_alloys(np.array(who), np.array(got))
        _, y = over_alloys(np.array(who), np.array(one))
        out.append(dict(papers=size, alloys=len(a), commonest=float(x.mean()), one=float(y.mean())))
    return out
