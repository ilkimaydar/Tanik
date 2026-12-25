"""Predictors of the phase class from the composition: descriptors, published rules, distances between alloys, trained models.

Every trained predictor has the same form: fit_predict(x, t, x_new, setting) gives one row of class shares for each new alloy.
x holds one row per training alloy, t the weights of the classes that were reported for it."""
import numpy as np

from .alloys import SYMBOLS

GAS = 8.314462618
# place of the elements on the modified Pettifor scale (Glawe et al. 2016, doi 10.1088/1367-2630/18/9/093011), on which the element mover's distance moves atoms
PETTIFOR = dict(zip("H Li Be B C N O F Na Mg Al Si P S Cl K Ca Sc Ti V Cr Mn Fe Co Ni Cu Zn Ga Ge As Se Br Rb Sr Y Zr Nb Mo Tc Ru Rh Pd Ag Cd In Sn Sb Te I Cs Ba La Ce Pr Nd Pm Sm Eu Gd Tb Dy Ho Er Tm Yb Lu Hf Ta W Re Os Ir Pt Au Hg Tl Pb Bi Po At Rn Fr Ra Ac Th Pa U He Ne Ar Kr Xe".split(),
    [102, 11, 76, 85, 86, 87, 96, 101, 10, 72, 77, 84, 88, 95, 100, 9, 15, 47, 50, 53, 54, 71, 70, 69, 68, 67, 73, 78, 83, 89, 94, 99, 8, 14, 20, 48, 52, 55, 58, 60, 62, 64, 66, 74, 79, 82, 90, 93, 98, 7, 13, 31, 30, 29, 28, 27, 26, 16, 25, 24, 23, 22, 21, 19, 17, 18,
     49, 51, 56, 57, 59, 61, 63, 65, 75, 80, 81, 91, 92, 97, 5, 6, 12, 32, 33, 34, 35, 0, 1, 2, 3, 4]))
NAMES = ["size mismatch", "enthalpy of mixing", "entropy of mixing", "melting temperature", "omega", "electronegativity spread", "electron count", "lambda", "gamma",
         "mean radius", "melting temperature spread", "mean electronegativity", "electron count spread", "elements", "largest amount"]


def amounts(keys):
    x = np.zeros((len(keys), len(SYMBOLS)))
    place = {s: i for i, s in enumerate(SYMBOLS)}
    for i, k in enumerate(keys):
        for e, n in k:
            x[i, place[e]] = n
    return x / x.sum(1, keepdims=True)


def electron_count(table):
    """Valence electrons with the d electrons, as in the rule of Guo et al. 2011; three for the lanthanides."""
    out = np.full(len(SYMBOLS), np.nan)
    for i, s in enumerate(SYMBOLS):
        c = table["column"].get(s)
        out[i] = np.nan if c is None else 3 if 57 <= i + 1 <= 71 or 89 <= i + 1 <= 103 else c if c <= 12 else c - 10
    return out


def descriptors(x, table):
    """15 numbers for each alloy, in the order of NAMES; elements without a value in a table leave the alloy without that number."""
    col = lambda t: np.array([t.get(s, np.nan) for s in SYMBOLS])
    r, tm, chi, vec = col(table["radius"]), col(table["melting"]), col(table["electronegativity"]), electron_count(table)
    h = np.zeros((len(SYMBOLS),) * 2)
    for (a, b), v in table["pairs"].items():
        if a in SYMBOLS and b in SYMBOLS:
            h[SYMBOLS.index(a), SYMBOLS.index(b)] = v
    used = x > 0
    def mean(v):
        out = x @ np.nan_to_num(v)
        out[(used & np.isnan(v)).any(1)] = np.nan
        return out
    def spread(v):
        m = mean(v)
        return np.sqrt(np.maximum(x @ np.nan_to_num(v) ** 2 - m ** 2, 0))
    mr = mean(r)
    size = 100 * spread(r) / mr
    mixing = 2 * np.einsum("ni,ij,nj->n", x, h, x)
    entropy = -GAS * (x * np.log(np.where(used, x, 1.0))).sum(1)
    melting = mean(tm)
    with np.errstate(divide="ignore", invalid="ignore"):
        omega = np.minimum(melting * entropy / (1000 * np.abs(mixing)), 100.0)
        lam = np.minimum(entropy / size ** 2, 100.0)
    big, small = np.where(used, np.nan_to_num(r), -1).max(1), np.where(used, np.nan_to_num(r, nan=1e9), 1e9).min(1)
    angle = lambda q: 1 - np.sqrt(np.maximum((q + mr) ** 2 - mr ** 2, 0)) / (q + mr)
    with np.errstate(invalid="ignore"):
        gamma = angle(small) / angle(big)
    return np.stack([size, mixing, entropy, melting, omega, spread(chi), mean(vec), lam, gamma, mr, spread(tm) / melting, mean(chi), spread(vec), used.sum(1), x.max(1)], 1)


def fill(d):
    """Missing numbers become the median of their column."""
    return np.where(np.isnan(d), np.nanmedian(d, 0), d)


# --- published rules: a first step decides whether a further phase is expected, the electron count chooses the family
F, B, D, O = 0, 1, 2, 3


def by_electrons(d):
    v = d[:, 6]
    return np.where(v >= 8 - 1e-9, F, np.where(v < 6.87 - 1e-9, B, D))


RULES = {
    "Omega and size": (lambda d: (d[:, 4] >= 1.1) & (d[:, 0] <= 6.6), 2012),                              # Yang and Zhang 2012
    "enthalpy and size": (lambda d: (d[:, 1] > -11.6) & (d[:, 1] < 3.2) & (d[:, 0] < 6.6), 2013),          # Guo, Hu, Ng, Liu 2013
    "entropy over size": (lambda d: d[:, 7] > 0.96, 2014),                                                 # Singh et al. 2014
    "packing": (lambda d: d[:, 8] < 1.175, 2015),                                                          # Wang et al. 2015
    "first window": (lambda d: (d[:, 1] >= -22) & (d[:, 1] <= 7) & (d[:, 0] <= 8.5) & (d[:, 2] >= 11) & (d[:, 2] <= 19.5), 2011),   # Guo and Liu 2011
    "electrons alone": (lambda d: np.ones(len(d), bool), 2011),                                            # Guo, Ng, Lu, Liu 2011
}


def rule(name, d):
    d = fill(d)
    return np.where(RULES[name][0](d), by_electrons(d), O)


# --- distances between alloys, in percent of the atoms or in units of the scale
def distance(kind, new, old, d_new=None, d_old=None):
    if kind == "exchanged":
        return np.stack([50 * np.abs(old - v).sum(1) for v in new])
    if kind == "euclid":
        return np.stack([100 * np.sqrt(((old - v) ** 2).sum(1)) for v in new])
    if kind == "mover":
        order = np.argsort([PETTIFOR[s] for s in SYMBOLS])
        place = np.array([PETTIFOR[s] for s in SYMBOLS])[order]
        gap = np.append(np.diff(place), 0)
        a, b = np.cumsum(new[:, order], 1), np.cumsum(old[:, order], 1)
        return np.stack([(np.abs(b - v) * gap).sum(1) for v in a])
    if kind == "descriptors":
        m, s = d_old.mean(0), d_old.std(0) + 1e-12
        a, b = (d_new - m) / s, (d_old - m) / s
        return np.stack([np.sqrt(((b - v) ** 2).sum(1)) for v in a])
    raise ValueError(kind)


def _rows(t):
    i, y = np.nonzero(t > 0)
    return i, y, t[i, y]


def _shares(p, classes, k):
    out = np.zeros((len(p), k))
    out[:, np.asarray(classes, int)] = p
    return out


def _standard(x, z):
    m, s = x.mean(0), x.std(0)
    s = np.where(s > 1e-9, s, 1.0)
    return np.clip((x - m) / s, -8, 8), np.clip((z - m) / s, -8, 8)


def logistic(x, t, z, s, seed=0):
    from sklearn.linear_model import LogisticRegression
    i, y, w = _rows(t)
    a, b = _standard(x, z)
    if s["squares"]:
        a, b = np.hstack([a, a ** 2]), np.hstack([b, b ** 2])
    m = LogisticRegression(C=s["c"], max_iter=400).fit(a[i], y, sample_weight=w / w.mean())
    return _shares(m.predict_proba(b), m.classes_, t.shape[1])


def vectors(x, t, z, s, seed=0):
    from sklearn.svm import SVC
    i, y, w = _rows(t)
    a, b = _standard(x, z)
    m = SVC(C=s["c"], gamma=s["gamma"] / a.shape[1], decision_function_shape="ovr", cache_size=500).fit(a[i], y, sample_weight=w / w.mean())
    f = m.decision_function(b)
    f = np.stack([-f, f], 1) if f.ndim == 1 else f
    out = _shares(np.exp(f - f.max(1, keepdims=True)), m.classes_, t.shape[1])
    out /= out.sum(1, keepdims=True)
    named = _shares(np.eye(len(m.classes_))[np.searchsorted(m.classes_, m.predict(b))], m.classes_, t.shape[1])
    return 0.5 * out + 0.5 * named                                                            # the class that the machine names keeps the largest share


def forest(x, t, z, s, seed=0):
    from sklearn.ensemble import ExtraTreesClassifier, RandomForestClassifier
    i, y, w = _rows(t)
    kind = ExtraTreesClassifier if s["extra"] else RandomForestClassifier
    m = kind(s["trees"], max_features=s["share"], min_samples_leaf=s["leaf"], random_state=seed, n_jobs=1).fit(x[i], y, sample_weight=w / w.mean())
    return _shares(m.predict_proba(z), m.classes_, t.shape[1])


def boosting(x, t, z, s, seed=0):
    from sklearn.ensemble import HistGradientBoostingClassifier
    i, y, w = _rows(t)
    m = HistGradientBoostingClassifier(learning_rate=s["rate"], max_iter=s["rounds"], max_leaf_nodes=s["leaves"], min_samples_leaf=s["leaf"], l2_regularization=s["l2"], random_state=seed, early_stopping=False)
    m.fit(x[i], y, sample_weight=w / w.mean())
    return _shares(m.predict_proba(z), m.classes_, t.shape[1])


def network(x, t, z, s, seed=0):
    """Two layers of rectified units, Adam, weight decay; written out so that it takes weights and needs no other library."""
    rng = np.random.default_rng(seed)
    a, b = _standard(x, z)
    a, b = a.astype(np.float32), b.astype(np.float32)
    w = t.sum(1)
    q, w = (t / w[:, None]).astype(np.float32), (w / w.mean()).astype(np.float32)
    sizes = [a.shape[1], s["width"], s["width"] // 2, t.shape[1]]
    par = [rng.normal(0, np.sqrt(2 / n), (n, m)).astype(np.float32) for n, m in zip(sizes, sizes[1:])] + [np.zeros(m, np.float32) for m in sizes[1:]]
    m1, m2, step = [np.zeros_like(p) for p in par], [np.zeros_like(p) for p in par], 0
    def forward(v):
        h1 = np.maximum(v @ par[0] + par[3], 0)
        h2 = np.maximum(h1 @ par[1] + par[4], 0)
        o = h2 @ par[2] + par[5]
        o = np.exp(o - o.max(1, keepdims=True))
        return h1, h2, o / o.sum(1, keepdims=True)
    total = s["epochs"] * -(-len(a) // 128)
    for _ in range(s["epochs"]):
        order = rng.permutation(len(a))
        for lo in range(0, len(a), 128):
            j = order[lo:lo + 128]
            v, (h1, h2, o) = a[j], forward(a[j])
            e = (o - q[j]) * w[j][:, None] / len(j)
            g2 = (e @ par[2].T) * (h2 > 0)
            g1 = (g2 @ par[1].T) * (h1 > 0)
            grad = [v.T @ g1, h1.T @ g2, h2.T @ e, g1.sum(0), g2.sum(0), e.sum(0)]
            step += 1
            rate = s["rate"] * 0.5 * (1 + np.cos(np.pi * step / total))
            for n, g in enumerate(grad):
                m1[n] = 0.9 * m1[n] + 0.1 * g
                m2[n] = 0.999 * m2[n] + 0.001 * g * g
                par[n] -= (rate * (m1[n] / (1 - 0.9 ** step) / (np.sqrt(m2[n] / (1 - 0.999 ** step)) + 1e-8) + (rate * s["decay"] * par[n] if n < 3 else 0))).astype(np.float32)
    return forward(b)[2].astype(float)


def neighbours(dist, t, s):
    """Shares of the classes among the k nearest alloys; dist has one row per new alloy, one column per training alloy."""
    q = t / t.sum(1, keepdims=True)
    k = min(s["k"], dist.shape[1])
    out = np.empty((len(dist), t.shape[1]))
    for n, row in enumerate(dist):
        limit = np.partition(row, k - 1)[k - 1]
        near = np.nonzero(row <= limit + 1e-9)[0]                                             # ties belong to the neighbourhood
        w = 1 / (row[near] + 1.0) ** s["power"]
        out[n] = (w[:, None] * q[near]).sum(0) / w.sum()
    return out


def refitted_rule(d, t, d_new, scheme_size=4):
    """The form of the rule on Omega and size with the electron count, its four limits fitted to the training reports."""
    d, d_new, w = fill(d), fill(d_new), t / t.sum()
    v, best = d[:, 6], (-1.0, None)
    for size in (4.0, 5.0, 5.5, 6.0, 6.6, 7.2, 8.0, 9.0, 99.0):
        for omega in (0.0, 0.8, 1.1, 1.5, 2.0, 3.0):
            ok = (d[:, 0] <= size) & (d[:, 4] >= omega)
            base = w[~ok, O].sum()
            order = np.argsort(v[ok], kind="stable")
            vs, cum = v[ok][order], np.vstack([np.zeros(4), np.cumsum(w[ok][order], 0)])
            low = np.arange(5.0, 8.21, 0.1)
            at = np.searchsorted(vs, low - 1e-9)
            for i, a in enumerate(at):                                                         # bcc below the first limit, fcc from the second on, both between
                gain = cum[a, B] + (cum[at[i:], D] - cum[a, D]) + (cum[-1, F] - cum[at[i:], F])
                j = int(gain.argmax())
                if base + gain[j] > best[0] + 1e-12:
                    best = (base + gain[j], (size, omega, low[i], low[i + j]))
    size, omega, lo, hi = best[1]
    ok = (d_new[:, 0] <= size) & (d_new[:, 4] >= omega)
    return np.where(ok, np.where(d_new[:, 6] >= hi - 1e-9, F, np.where(d_new[:, 6] < lo - 1e-9, B, D)), O), best[1]


FAMILIES = ("logistic regression", "support vectors", "forest", "boosting", "neural network", "nearest alloys")
LEARN = {"logistic regression": logistic, "support vectors": vectors, "forest": forest, "boosting": boosting, "neural network": network}


def draw(family, n, seed):
    """Setting number n of a family: the same numbers on every machine."""
    r = np.random.default_rng([seed, FAMILIES.index(family), n])
    log = lambda a, b: float(np.exp(r.uniform(np.log(a), np.log(b))))
    pick = lambda *v: v[int(r.integers(len(v)))]
    s = dict(tables=pick("AB", "ABCM", "ACM", "CM"), weight=pick("report", "root", "alloy"), inputs=pick("amounts", "descriptors", "both"))
    if family == "logistic regression":
        s.update(c=log(1e-3, 1e2), squares=pick(False, True))
    elif family == "support vectors":
        s.update(c=log(1e-1, 1e3), gamma=log(3e-2, 1e1))
    elif family == "forest":
        s.update(trees=300, extra=pick(False, True), share=pick("sqrt", 0.2, 0.4, 0.7), leaf=pick(1, 2, 3, 5, 10))
    elif family == "boosting":
        s.update(rate=log(2e-2, 2e-1), rounds=pick(50, 100, 200, 300), leaves=pick(7, 15, 31), leaf=pick(5, 10, 20, 40), l2=log(1e-3, 1e1))
    elif family == "neural network":
        s.update(width=pick(32, 64, 128), rate=log(5e-4, 1e-2), decay=log(1e-6, 1e-1), epochs=pick(20, 40, 80))
    else:
        s.update(distance=pick("exchanged", "euclid", "mover", "descriptors"), k=pick(1, 2, 3, 5, 7, 10, 15, 25), power=pick(0.0, 1.0, 2.0, 3.0))
    return s
