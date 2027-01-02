"""Alloys, phases, descriptors, distances and rules as used when the method was tried, before the tests. Element tables: matminer 0.10.1, in the folder named by CP2_TABLES."""
import collections, os, re
import numpy as np
T = os.environ["CP2_TABLES"]
SYM = "H He Li Be B C N O F Ne Na Mg Al Si P S Cl Ar K Ca Sc Ti V Cr Mn Fe Co Ni Cu Zn Ga Ge As Se Br Kr Rb Sr Y Zr Nb Mo Tc Ru Rh Pd Ag Cd In Sn Sb Te I Xe Cs Ba La Ce Pr Nd Pm Sm Eu Gd Tb Dy Ho Er Tm Yb Lu Hf Ta W Re Os Ir Pt Au Hg Tl Pb Bi Po At Rn Fr Ra Ac Th Pa U Np Pu Am Cm Bk Cf Es Fm Md No Lr".split()
Z = {s: i + 1 for i, s in enumerate(SYM)}
def table(name):
    a = np.full(119, np.nan)
    for i, l in enumerate(open(f"{T}/{name}.table", encoding="latin-1").read().split("\n")[:112]):
        try: a[i + 1] = float(l.split()[0])
        except (ValueError, IndexError): pass
    return a
R_, TM, CHI, COL, MEN = (table(n) for n in ("MiracleRadius", "MeltingT", "Electronegativity", "Column", "MendeleevNumber"))
VEC = np.array([np.nan if z == 0 or z > 103 else 3 if 57 <= z <= 71 or 89 <= z <= 103 else COL[z] if COL[z] <= 12 else COL[z] - 10 for z in range(119)])
H = np.full((119, 119), np.nan); np.fill_diagonal(H, 0.0)
for l in open(f"{T}/MiedemaLiquidDeltaHf.tsv").read().split("\n")[1:]:
    p = l.split()
    if len(p) == 3: H[Z[p[0]], Z[p[1]]] = H[Z[p[1]], Z[p[0]]] = float(p[2])
def parse(f):
    """Formula -> tuple of (element, percent of atoms rounded to 0.1), or None if it cannot be read."""
    s = re.sub(r"\s", "", str(f))
    for _ in range(4):
        m = re.search(r"[(\[]([A-Za-z0-9.]+)[)\]]([0-9.]*)", s)
        if not m: break
        inner = re.findall(r"([A-Z][a-z]?)([0-9.]*)", m.group(1)); k = float(m.group(2) or 1); tot = sum(float(n or 1) for _, n in inner) or 1
        s = s[:m.start()] + "".join(f"{e}{float(n or 1) * k / (tot if k > 20 else 1):.6f}" for e, n in inner) + s[m.end():]
    if re.sub(r"[A-Z][a-z]?[0-9]*\.?[0-9]*", "", s): return None
    x = collections.defaultdict(float)
    for e, n in re.findall(r"([A-Z][a-z]?)([0-9]*\.?[0-9]*)", s):
        if e not in Z: return None
        x[e] += float(n) if n not in ("", ".") else 1.0
    t = sum(x.values())
    if t <= 0 or len(x) < 2: return None
    return tuple(sorted((e, round(100 * v / t, 1)) for e, v in x.items() if v > 0))
def phase_class(s):
    """Four classes: F, B, D, O. Accepts the words of the MPEA table and of the Peivaste list."""
    w = [t.strip().upper().rstrip(".") for t in re.split(r"[+/,]", str(s)) if t.strip()]
    if not w: return None
    fam = {"FCC": "F", "L12": "F", "BCC": "B", "B2": "B"}; k = {fam.get(t, "O") for t in w}
    return "O" if "O" in k else "D" if len(k) == 2 else k.pop()
def matrix(keys):
    X = np.zeros((len(keys), 119))
    for i, k in enumerate(keys):
        for e, v in k: X[i, Z[e]] = v
    return X / X.sum(1, keepdims=True)
def descriptors(X):
    """delta (percent), H_mix (kJ/mol), S_mix (J/mol K), T_m (K), Omega, spread of electronegativity, electron count."""
    n0 = lambda a: np.nan_to_num(a, nan=0.0)
    use = X > 0; bad = (use & (np.isnan(R_) | np.isnan(TM) | np.isnan(CHI) | np.isnan(VEC))).any(1)
    r = X @ n0(R_); d = 100 * np.sqrt(np.maximum(X @ n0(R_) ** 2 / r ** 2 - 1, 0)); hm = 2 * np.einsum("ni,ij,nj->n", X, n0(H), X)
    s = -8.314462618 * (X * np.log(np.where(use, X, 1.0))).sum(1); tm = X @ n0(TM); c = X @ n0(CHI); dc = np.sqrt(np.maximum(X @ n0(CHI) ** 2 - c ** 2, 0))
    with np.errstate(divide="ignore"): om = tm * s / (1000 * np.abs(hm))
    D = np.stack([d, hm, s, tm, om, dc, X @ n0(VEC)], 1); D[bad] = np.nan; return D
def atoms_exchanged(X, Y): return np.stack([50 * np.abs(x - Y).sum(1) for x in X])
def euclid(X, Y): return np.stack([100 * np.sqrt(((x - Y) ** 2).sum(1)) for x in X])
def emd_line(X, Y):
    """Earth mover's distance when elements stand on a line at their Mendeleev numbers."""
    o = np.argsort(np.where(np.isnan(MEN), 1e9, MEN)); m = np.where(np.isnan(MEN), 0, MEN)[o]; gap = np.diff(m, append=m[-1]); gap[gap < 0] = 0
    a, b = np.cumsum(X[:, o], 1), np.cumsum(Y[:, o], 1); return np.stack([(np.abs(x - b) * gap).sum(1) for x in a])
def standard(D):
    E = D.copy(); E[:, 4] = np.minimum(E[:, 4], 50); return (E - np.nanmean(E, 0)) / np.nanstd(E, 0)
C4 = "FBDO"
def vec_rule(D): v = D[:, 6]; return np.where(v >= 8 - 1e-9, 0, np.where(v < 6.87 - 1e-9, 1, 2))
def rules(D):
    d, h, om = D[:, 0], D[:, 1], D[:, 4]; r1 = vec_rule(D)
    return {"R1 electrons": r1, "R2 Omega, size, electrons": np.where((om < 1.1) | (d > 6.6), 3, r1), "R3 enthalpy, size, electrons": np.where((h <= -11.6) | (h >= 3.2) | (d >= 6.6), 3, r1)}
if __name__ == "__main__":
    k = [parse("HfMoNbTiZr"), parse("MoNbTiVZr"), parse("Al0.3CoCrFeNi"), parse("CoCrFeNiMn")]; D = descriptors(matrix(k)); print(np.round(D, 3))
    assert abs(D[0, 0] - 5.59) < .006 and abs(D[1, 0] - 5.61) < .006 and abs(D[0, 4] - 20.4) < .06 and abs(D[1, 4] - 11.7) < .06 and abs(D[0, 6] - 4.6) < 1e-9 and abs(D[1, 6] - 4.8) < 1e-9
    X = matrix(k); A = atoms_exchanged(X, X); assert abs(A[0, 1] - 20) < 1e-9 and abs(A[0, 0]) < 1e-12; E = emd_line(X, X)
    rng = np.random.default_rng(0); P = [tuple((e, 1.0) for e in rng.choice(["Al", "Co", "Cr", "Fe", "Ni", "Ti", "V", "Mo"], 3, replace=False)) for _ in range(12)]; Q = matrix(P)
    from scipy.stats import wasserstein_distance as W
    for i in range(12):
        for j in range(12): assert abs(emd_line(Q[i:i + 1], Q[j:j + 1])[0, 0] - W(MEN[Q[i] > 0], MEN[Q[j] > 0], Q[i][Q[i] > 0], Q[j][Q[j] > 0])) < 1e-9
    assert [phase_class(x) for x in ("FCC", "BCC+B2", "FCC+B2", "BCC+Laves", "AM", "L12+B2", "Other", "BCC+FCC", "BCC+Sec.")] == list("FBDOODODO"); print("tests passed")
