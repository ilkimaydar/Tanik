"""Made-up collections with a known answer."""
import numpy as np

METALS = "Al Co Cr Cu Fe Hf Mn Mo Nb Ni Ta Ti V W Zr".split()


def pattern(seed, n_alloys=120, n_papers=160, famous=6):
    """Who reports what: (alloy names, unit alloy, unit paper). A few alloys stand in many papers, most in one or two."""
    r = np.random.default_rng(seed)
    names = set()
    while len(names) < n_alloys:
        k = int(r.integers(3, 6))
        e = sorted(r.choice(METALS, k, replace=False))
        n = r.multinomial(20, np.ones(k) / k) * 50
        if (n > 0).all():
            names.add("".join(f"{x}{v / 10}" for x, v in zip(e, n)))
    names = sorted(names)
    units = set()
    for a in range(n_alloys):
        many = int(r.integers(8, 25)) if a < famous else int(r.choice([1, 1, 1, 2, 2, 3, 4]))
        units.update((a, int(p)) for p in r.choice(n_papers, many, replace=False))
    u = sorted(units)
    return names, np.array([x[0] for x in u]), np.array([x[1] for x in u])


def truth(seed, a, p, k=4, sharp=0.5, strict=0.2):
    """Class shares of every alloy, and the class that every paper names: its own draw, with a few papers that see a further phase more often."""
    r = np.random.default_rng(seed)
    shares = r.dirichlet(sharp * np.array([.33, .28, .15, .24][:k]) * k / 4 * 4 / k * 1.0, a.max() + 1)
    y = (shares[a].cumsum(1) < r.random(len(a))[:, None]).sum(1).clip(0, k - 1)
    s = r.random(p.max() + 1) < strict
    y[s[p] & (r.random(len(a)) < .15)] = k - 1
    return shares, y


def misread(r, y, h, k=4):
    """With share h the class of the paper, otherwise a class by chance."""
    return np.where(r.random(len(y)) < h, y, r.integers(0, k, len(y)))


def one_hot(y, k=4):
    return np.eye(k)[y]


def relabel(entries, seed, h=None):
    """A dress rehearsal: every entry keeps its paper, alloy, reader and state, but gets made-up phases. The class of a paper follows from the
    composition with some scatter; a reader takes it down rightly with share h."""
    h = h or {"A": .93, "B": .85, "C": .97, "M": .97}
    r, letters = np.random.default_rng(seed), ["f", "b", "bf", "x"]
    keys = sorted({e["alloy"] for e in entries})
    score = []
    for k in keys:
        x = {e: n / 1000 for e, n in k}
        score.append([sum(x.get(e, 0) for e in ("Ni", "Co", "Cu", "Mn")), sum(x.get(e, 0) for e in ("Al", "V", "Nb", "Ta", "W", "Mo")), .35, sum(x.get(e, 0) for e in ("Ti", "Zr", "Hf")) + .05])
    s = np.array(score) * 9
    p = np.exp(s - s.max(1, keepdims=True))
    p = dict(zip(keys, (p / p.sum(1, keepdims=True)).cumsum(1)))
    told, out = {}, []
    for e in sorted(entries, key=lambda e: (e["alloy"], e["paper"], e["reader"], e["state"] or "", sorted(e["letters"]))):
        u = e["alloy"], e["paper"]
        if u not in told:
            told[u] = int((p[e["alloy"]] < r.random()).sum().clip(0, 3))
        if (u, e["reader"]) not in told:
            told[u, e["reader"]] = told[u] if r.random() < h[e["reader"]] else int(r.integers(0, 4))
        out.append(dict(e, letters=frozenset(letters[told[u, e["reader"]]])))
    return out
