"""recount_later.py PACKAGE WHEEL RESULTS: counts the look in time, the counts behind the gap and the differences between sources a second time.
Written from the definitions alone: plain loops and dictionaries, no line of later_papers.py, gap_difference.py or the package, no numerical library."""
import collections, csv, hashlib, itertools, json, math, os, re, statistics, sys, zipfile, zlib
PK, WHEEL, RES = sys.argv[1:4]
table = lambda p: list(csv.reader(open(os.path.join(PK, p), encoding="utf-8", newline="")))[1:]
secret = open(os.path.join(PK, "SEAL.txt")).read().strip() if os.path.exists(os.path.join(PK, "SEAL.txt")) else "rehearsal"
def closed(p):
    raw = open(os.path.join(PK, p), "rb").read(); key = b"".join(hashlib.sha256(("%s:%d" % (secret, n)).encode()).digest() for n in range(len(raw) // 32 + 1))
    return list(csv.reader(zlib.decompress(bytes(x ^ y for x, y in zip(raw, key))).decode().splitlines()))[1:]
HALF = {("raw", 1): table("compiled/reports_1.csv"), ("raw", 2): closed("compiled/reports_2.bin"), ("table", 1): table("compiled/table_1.csv"), ("table", 2): closed("compiled/table_2.bin")}
FACT = {x[0]: (int(x[1] or 0), x[2] == "1", x[3] == "1") for x in table("compiled/papers.csv")}; KIN = {frozenset(x) for x in table("compiled/common.csv")}
def kind(letters): return 3 if "x" in letters else {"bf": 2, "f": 0, "b": 1}["".join(sorted(letters))]
def reports(lines):
    """alloy -> paper -> reader -> shares of the four classes among its different (state, class) lines"""
    seen = collections.defaultdict(set)
    for a, p, reader, state, letters in lines: seen[a, p, reader].add((state, kind(letters)))
    out = collections.defaultdict(lambda: collections.defaultdict(dict))
    for (a, p, reader), s in seen.items(): out[a][p][reader] = [sum(1 for _, k in s if k == c) / len(s) for c in range(4)]
    return out
def people(r): return r.get("C") or r.get("M")

# ---- named classes: the stored predictions, and the vote of the nearest alloys by year, computed here
WIN = json.load(open(os.path.join(PK, "predictions/chosen.json")))["winner"]; MODEL, NEAR, GROUP = {}, {}, {}
for k, name, alloy, part, *v in table("predictions/predictions.csv"):
    if k != "four": continue
    v = [float(x or 0) for x in v]; what, g = part.split()
    if name == WIN[str(int(g) % 5)]: MODEL[alloy] = v.index(max(v))
    if name == "nearest alloys": NEAR[alloy] = v.index(max(v))
    if what == "group": GROUP[alloy] = int(g)
RULE = {x[2]: [float(u or 0) for u in x[4:]].index(1.0) for x in table("predictions/predictions.csv") if x[0] == "four" and x[1] == "Omega and size"}
SYM = "H He Li Be B C N O F Ne Na Mg Al Si P S Cl Ar K Ca Sc Ti V Cr Mn Fe Co Ni Cu Zn Ga Ge As Se Br Kr Rb Sr Y Zr Nb Mo Tc Ru Rh Pd Ag Cd In Sn Sb Te I Xe Cs Ba La Ce Pr Nd Pm Sm Eu Gd Tb Dy Ho Er Tm Yb Lu Hf Ta W Re Os Ir Pt Au Hg Tl Pb Bi Po At Rn Fr Ra Ac Th Pa U Np Pu Am Cm Bk Cf Es Fm Md No Lr".split()
Z = zipfile.ZipFile(WHEEL); B = "matminer/utils/data_files/"
def column(n):
    out = {}
    for s, l in zip(SYM, Z.read(B + "magpie_elementdata/%s.table" % n).decode("latin-1").split("\n")):
        try: out[s] = float(l.split()[0])
        except (ValueError, IndexError): pass
    return out
RAD, MELT, NEG, COL = map(column, ("MiracleRadius", "MeltingT", "Electronegativity", "Column")); HEAT = {}
for l in Z.read(B + "MiedemaLiquidDeltaHf.tsv").decode("latin-1").split("\n"):
    w = l.split()
    if len(w) == 3 and w[0] in SYM and w[1] in SYM: HEAT[frozenset(w[:2])] = float(w[2])
VAL = {s: 3.0 if 57 <= SYM.index(s) + 1 <= 71 or SYM.index(s) + 1 >= 89 else c if c <= 12 else c - 10 for s, c in COL.items()}
def parts_of(alloy): return [(e, float(n)) for e, n in re.findall(r"([A-Z][a-z]?)([\d.]+)", alloy)]
def fifteen(alloy):
    """the fifteen numbers of Section S4; None where an element has no value"""
    q = parts_of(alloy); tot = sum(n for _, n in q); q = [(e, n / tot) for e, n in q]
    def two(t):
        if any(e not in t for e, _ in q): return None, None
        m = sum(c * t[e] for e, c in q); return m, math.sqrt(max(sum(c * t[e] ** 2 for e, c in q) - m * m, 0))
    r, dr = two(RAD); t, dt = two(MELT); x, dx = two(NEG); v, dv = two(VAL)
    heat = sum(4 * a * b * HEAT.get(frozenset((e, f)), 0.0) for (e, a), (f, b) in itertools.combinations(q, 2)); mix = -8.314462618 * sum(c * math.log(c) for _, c in q)
    size = None if r is None else 100 * dr / r; cone = lambda s: 1 - math.sqrt(max((s + r) ** 2 - r ** 2, 0)) / (s + r)
    omega = None if t is None else 100.0 if heat == 0 else min(t * mix / (1000 * abs(heat)), 100.0)
    return [size, heat, mix, t, omega, dx, v, None if size is None else 100.0 if size == 0 else min(mix / size ** 2, 100.0), None if r is None else cone(min(RAD[e] for e, _ in q)) / cone(max(RAD[e] for e, _ in q)), r, None if t is None else dt / t, x, dv, float(len(q)), max(c for _, c in q)]
ALL = reports(HALF["raw", 1] + HALF["raw", 2]); names = sorted(ALL); D = [fifteen(a) for a in names]
for c in range(15):
    m = statistics.median(d[c] for d in D if d[c] is not None)
    for d in D: d[c] = m if d[c] is None else d[c]
    mu = math.fsum(d[c] for d in D) / len(D); sd = math.sqrt(math.fsum((d[c] - mu) ** 2 for d in D) / len(D)) + 1e-12
    for d in D: d[c] = (d[c] - mu) / sd
place = {a: i for i, a in enumerate(names)}; family = collections.defaultdict(list)
for a in names: family[tuple(sorted(e for e, _ in parts_of(a)))].append(a)
def twins(a):
    """the same elements and at most one percent of the atoms exchanged; the printed amounts do not always add up to 100"""
    u = dict(parts_of(a)); su = sum(u.values()); out = set()
    for b in family[tuple(sorted(u))]:
        v = dict(parts_of(b)); sv = sum(v.values())
        if b != a and sum(abs(u[e] / su - v[e] / sv) for e in u) * 50 <= 1.0 + 1e-9: out.add(b)
    return out
VOTE = {}
for g in range(20):
    mine = [a for a in GROUP if GROUP[a] == g]; hide = set(mine).union(*map(twins, mine)); papers = {p for a in mine for p in ALL[a]}; learn = []
    for i, a in enumerate(names):
        if a in hide: continue
        rows = [(FACT[p][0], [sum(v) / len(got) for v in zip(*got)]) for p, r in ALL[a].items() for got in [[r[x] for x in "AB" if x in r]] if got and p not in papers and not FACT[p][1] and FACT[p][0]]
        if rows: learn.append((i, rows))
    for a in mine:
        d = D[place[a]]; order = sorted((math.sqrt(sum((x - y) ** 2 for x, y in zip(d, D[i]))), i, rows) for i, rows in learn)
        for year in {FACT[p][0] for p in ALL[a]} - {0}:
            near, limit = [], None
            for dist, i, rows in order:
                if limit is not None and dist > limit + 1e-7: break
                s = [q for y, q in rows if y <= year]
                if not s: continue
                near.append((dist, [sum(v) / len(s) for v in zip(*s)]))
                if len(near) == 25: limit = dist
            if limit is None: continue
            VOTE[a, year] = [sum(q[c] / (x + 1) ** 2 for x, q in near) for c in range(4)]

# ---- the gap with its interval
def cut(x): return min(max(x, .05), 1.0)
def rate(units, first, second):
    """agreement of two readings of a report beyond chance, and its standard error over papers"""
    got = [(p, sum((a - .25) * (b - .25) for a, b in zip(x, y)), (sum((a - .25) ** 2 for a in x) + sum((b - .25) ** 2 for b in y)) / 2) for p, r in units for x, y in [(first(r), second(r))] if x and y]
    m = sum(s for *_, s in got) / len(got); k = sum(b for _, b, _ in got) / len(got) / m; per = collections.Counter()
    for p, b, s in got: per[p] += (b - k * s) / m / len(got)
    return k, math.sqrt(sum(e * e for e in per.values()))
def readings(R):
    units = [(p, r) for a in R for p, r in R[a].items()]; ab, sab = rate(units, lambda r: r.get("A"), lambda r: r.get("B")); ap, sap = rate(units, lambda r: r.get("A"), people)
    f = lambda ap, ab: (math.sqrt(cut(ab)),) * 2
    return [f(ap, ab), f(ap + sap, ab), f(ap, ab + sab)]
def judged(R, later=False, first=False):
    """alloy -> [(paper, year, class shares of a report that two collections recorded alike, its other papers)]"""
    out = {}
    for a, papers in R.items():
        if a not in MODEL: continue
        ok = {p: r for p, r in papers.items() if not FACT[p][1] and FACT[p][2]}; rows = []
        for p, r in ok.items():
            v = [x for x in (r.get("A"), r.get("B"), people(r)) if x]; sure = next((x for x, y in itertools.combinations(v, 2) if max(abs(s - t) for s, t in zip(x, y)) < 1e-9), None)
            others = [o for o, s in ok.items() if o != p and ("A" in s or "B" in s) and frozenset((p, o)) not in KIN and (not later or (FACT[p][0] and FACT[o][0] > FACT[p][0]))]
            if sure and others: rows.append((p, FACT[p][0], sure, others))
        if first and rows: rows = [x for x in rows if x[1] == min(y[1] for y in rows)]
        if rows: out[a] = rows
    return out
def measure(R, J, h, name):
    """gap, influence of every alloy, rates; name(alloy, year) -> class or None"""
    size, hits, per = collections.Counter(), collections.Counter(), {}
    n = collections.Counter(); on = collections.defaultdict(set)
    for a, rows in J.items():
        rows = [x for x in rows if name(a, x[1]) is not None]
        if not rows: continue
        s, b = collections.Counter(), collections.Counter()
        for p, y, sure, others in rows:
            z = [0.0] * 4
            for o in others:
                got = [[.25 + (u - .25) / h["AB".index(c)] for u in R[a][o][c]] for c in "AB" if c in R[a][o]]
                for c in range(4): z[c] += sum(g[c] for g in got) / len(got) / len(others)
            k = name(a, y); what = "divided" if max(sure) < 1 - 1e-9 else "supported" if sure[k] > .5 else "contradicted"; n[what] += 1; on[what].add(a)
            for c in range(4): s[c, c == k] += sure[c] / len(rows); b[c, c == k] += sure[c] * z[c] / len(rows)
        per[a] = (s, b)
        for x in s: size[x] += s[x]; hits[x] += b[x]
    w = {c: min(size[c, True], size[c, False]) for c in range(4)}; W = sum(w.values()); t = {x: hits[x] / size[x] for x in size if size[x] > 0}
    gap = sum(w[c] * (t[c, True] - t[c, False]) for c in w if w[c] > 0) / W
    infl = {a: sum(w[c] / W * ((b[c, True] - t[c, True] * s[c, True]) / size[c, True] - (b[c, False] - t[c, False] * s[c, False]) / size[c, False]) for c in w if w[c] > 0) for a, (s, b) in per.items()}
    side = lambda k: sum(hits[c, k] for c in range(4)) / sum(size[c, k] for c in range(4))
    return gap, infl, dict(alloys=len(per), reports=sum(n.values()), contradicted=n["contradicted"], contradicted_alloys=len(on["contradicted"]), supported=n["supported"], supported_alloys=len(on["supported"]), divided=n["divided"], rate_contradicted=100 * side(False), rate_supported=100 * side(True))
def half(J, name, infl, shifts):
    at = collections.defaultdict(set)
    for a in infl:
        for p, y, _, others in J[a]:
            if name(a, y) is not None:
                for x in [p] + others: at[x].add(a)
    pairs = {(a, b) for s in at.values() for a in s for b in s}
    return 2 * math.sqrt(max(sum(infl[a] * infl[b] for a, b in pairs), sum(x * x for x in infl.values())) + sum(x * x for x in shifts))
def line(R, J, H, name):
    g, e, info = measure(R, J, H[0], name); s = half(J, name, e, [measure(R, J, h, name)[0] - g for h in H[1:]]); return dict(info, gap=100 * g, low=100 * (g - s), high=100 * (g + s))
def ahead(R, J, H, one, two):
    x = [[measure(R, J, h, n) for n in (one, two)] for h in H]; d = [a[0] - b[0] for a, b in x]; e = {a: x[0][0][1][a] - x[0][1][1][a] for a in x[0][0][1]}; s = half(J, one, e, [v - d[0] for v in d[1:]])
    return dict(difference=100 * d[0], low=100 * (d[0] - s), high=100 * (d[0] + s))

# ---- the forests by year: fits are not made again, their stored shares are read (added_later/forest_by_year.py); the counting is this program's own
def shares_of(name): return {(x["alloy"], int(x["year"])): [float(x["p%d" % k]) for k in (1, 2, 3, 4)] for x in csv.DictReader(open(os.path.join(RES, name), encoding="utf-8"))}
YEARLY, AGAIN = shares_of("forest_by_year.csv"), shares_of("forest_all_papers.csv")
def early(a, y):
    """the forest of the year, only where the vote of the year has an answer, too"""
    if VOTE.get((a, y)) is None: return None
    return YEARLY[a, y].index(max(YEARLY[a, y]))
def fitted_here(a, y): return AGAIN[a, 0].index(max(AGAIN[a, 0])) if (a, 0) in AGAIN else MODEL.get(a)

# ---- everything once more, beside the first program
model, near, rule = (lambda a, y: MODEL.get(a)), (lambda a, y: NEAR.get(a)), (lambda a, y: RULE.get(a)); vote = lambda a, y: (lambda v: None if v is None else v.index(max(v)))(VOTE.get((a, y)))
read = lambda n: list(csv.DictReader(open(os.path.join(RES, n), encoding="utf-8"))); good = bad = 0; worst = 0.0
def compare(where, what, mine, row):
    global good, bad, worst
    d = max(abs(mine[k] - float(row[k])) for k in mine); worst = max(worst, d); ok = d < 1e-6; good += ok; bad += not ok
    print("%-26s %-36s %s %s" % (where, what, " ".join("%s=%.2f" % (k, mine[k]) for k in ("gap", "difference", "low", "high") if k in mine), "PASS" if ok else "FAIL %.4g %s" % (d, {k: (round(mine[k], 4), row[k]) for k in mine if abs(mine[k] - float(row[k])) >= 1e-6})))
for form, word in (("raw", "raw answers"), ("table", "published table")):
    for halves, w in (((2,), "test half"), ((1, 2), "all alloys")):
        R = reports([x for h in halves for x in HALF[form, h]]); H = readings(R); J = judged(R); L = judged(R, later=True); F = judged(R, later=True, first=True); where = "%s, %s" % (w, word)
        for what, n, rows in (("the model", model, J), ("nearest alloys", near, J)): compare(where, what, line(R, rows, H, n), next(x for x in read("behind_the_gap.csv") if x["where"] == where and x["line"] == what))
        for what, n, rows in (("A later papers, the model", model, L), ("B first report, the model", model, F), ("C later papers, vote up to the year", vote, L), ("D later papers, vote from all papers", near, L), ("E later papers, the model up to the year", early, L), ("A' later papers, the model fitted here", fitted_here, L)):
            compare(where, what, line(R, rows, H, n), next(x for x in read("later.csv") if x["where"] == where and x["line"] == what))
        compare(where, "E minus C", ahead(R, {a: [x for x in rows if VOTE.get((a, x[1])) is not None] for a, rows in L.items() if any(VOTE.get((a, x[1])) is not None for x in rows)}, H, early, vote), next(x for x in read("forest_minus_vote.csv") if x["where"] == where))
        for what, n in (("nearest alloys", near), ("best published rule", rule)): compare(where, "model minus " + what, ahead(R, J, H, model, n), next(x for x in read("gap_difference.csv") if x["where"] == where and x["rival"] == what))
stored = {(x["alloy"], int(x["year"])): [float(x["p%d" % k]) for k in (1, 2, 3, 4)] for x in read("vote_by_year.csv")}; both = [k for k in VOTE if k in stored]; own = {k: [x / sum(VOTE[k]) for x in VOTE[k]] for k in both}; diff = [k for k in both if stored[k].index(max(stored[k])) != own[k].index(max(own[k]))]
print(len(VOTE), "votes counted here (years in which the alloy has a paper),", len(both), "of them in the table of the first program,", len(diff), "name another class"); print("largest difference of a share", max(abs(x - y) for k in both for x, y in zip(own[k], stored[k])), "votes with a share that differs by more than 1e-5:", sum(max(abs(x - y) for x, y in zip(own[k], stored[k])) > 1e-5 for k in both))
for k in diff: print("  ", k, [round(x, 6) for x in own[k]], stored[k])
print(good, "PASS,", bad, "FAIL, largest difference %.3g" % worst)
