"""recount_last.py PACKAGE RESULTS: makes the counts of added_later/last_counts.py a second time.
Written from the definitions alone: plain loops and dictionaries, no numerical library, no line of last_counts.py, of the package or of the older recounts.
PACKAGE: the folder study; RESULTS: results/later with the tables of the first program. A third paper is found by subtraction (all other papers less the second one and those that share an author with it), not by a table of pairs."""
import csv, hashlib, json, math, os, sys, zlib
from collections import defaultdict
PACKAGE, RESULTS = sys.argv[1], sys.argv[2]


def rows_of(path):
    with open(PACKAGE + "/" + path, encoding="utf-8", newline="") as f: return [x for x in csv.reader(f)][1:]


def sealed(path):
    """the closed half of a table: exclusive or with a chain of checksums made from the seal, then unpacked"""
    seal = open(PACKAGE + "/SEAL.txt", encoding="utf-8").read().strip() if os.path.exists(PACKAGE + "/SEAL.txt") else "rehearsal"; data = bytearray(open(PACKAGE + "/" + path, "rb").read())
    for block in range(0, len(data), 32):
        key = hashlib.sha256(f"{seal}:{block // 32}".encode()).digest()
        for k in range(block, min(block + 32, len(data))): data[k] ^= key[k - block]
    return [x for x in csv.reader(zlib.decompress(bytes(data)).decode("utf-8").splitlines())][1:]


SOURCE = {"raw answers": (rows_of("compiled/reports_1.csv"), sealed("compiled/reports_2.bin")), "published table": (rows_of("compiled/table_1.csv"), sealed("compiled/table_2.bin"))}
REVIEW, KNOWN = {}, {}
for paper, _, review, known in rows_of("compiled/papers.csv"): REVIEW[paper], KNOWN[paper] = review == "1", known == "1"
KIN = defaultdict(set)
for one, two in rows_of("compiled/common.csv"): KIN[one].add(two); KIN[two].add(one)
WINNER = json.load(open(PACKAGE + "/predictions/chosen.json"))["winner"]; SAYS = {"the model": {}, "nearest alloys": {}, "best published rule": {}}
for kind, name, alloy, part, *shares in rows_of("predictions/predictions.csv"):
    if kind != "four": continue
    shares = [float(s) if s else 0.0 for s in shares]; best = shares.index(max(shares))
    if name == WINNER[str(int(part.split()[-1]) % 5)]: SAYS["the model"][alloy] = best
    if name == "nearest alloys": SAYS["nearest alloys"][alloy] = best
    if name == "Omega and size": SAYS["best published rule"][alloy] = best


def class_of(letters): return 3 if "x" in letters else {1: "fb".find(letters), 2: 2}[len(letters)]


class Table:
    def __init__(self, form, halves):
        lines = defaultdict(set)
        for h in halves:
            for alloy, paper, reader, state, letters in SOURCE[form][h - 1]: lines[alloy, paper, reader].add((state, class_of(letters)))
        self.said = defaultdict(dict)                                                     # (alloy, paper) -> reader -> shares of the four classes
        for (alloy, paper, reader), found in lines.items():
            v = [0, 0, 0, 0]
            for _, c in found: v[c] += 1
            self.said[alloy, paper][reader] = [x / len(found) for x in v]
        self.on = defaultdict(list)                                                       # alloy -> its papers that are no reviews and whose authors are known
        for alloy, paper in self.said:
            if not REVIEW[paper] and KNOWN[paper]: self.on[alloy].append(paper)
        self.shares = self.reading()

    def reading(self):
        """h of the two language models and of people, and the same with each of the two agreement rates moved by one standard error"""
        def agreement(second):
            top, low, by = 0.0, 0.0, defaultdict(lambda: [0.0, 0.0])
            for (alloy, paper), r in self.said.items():
                y = next((r[c] for c in second if c in r), None)
                if "A" not in r or y is None: continue
                x = r["A"]; a = sum((s - .25) * (t - .25) for s, t in zip(x, y)); b = .5 * (sum((s - .25) ** 2 for s in x) + sum((t - .25) ** 2 for t in y))
                top += a; low += b; by[paper][0] += a; by[paper][1] += b
            rate = top / low; return rate, math.sqrt(sum((a - rate * b) ** 2 for a, b in by.values())) / low
        (ab, e1), (ap, e2) = agreement("B"), agreement("CM"); limit = lambda x: max(.05, min(1.0, x))
        def h(ab, ap): m = math.sqrt(limit(ab)); return {"A": m, "B": m, "C": limit(ap / m), "M": limit(ap / m)}
        return [h(ab, ap), h(ab, ap + e2), h(ab + e1, ap)]

    def fixed(self, alloy, paper, readers, h):
        got = [self.said[alloy, paper][c] for c in readers if c in self.said[alloy, paper]]; hs = [h[c] for c in readers if c in self.said[alloy, paper]]
        return [sum(.25 + (v[k] - .25) / s for v, s in zip(got, hs)) / len(got) for k in range(4)] if got else None

    def sure(self, alloy, paper):
        """class shares of a report that two collections recorded alike; the two made by people count as one"""
        r = self.said[alloy, paper]; people = r["C"] if "C" in r else r.get("M"); have = [v for v in (r.get("A"), r.get("B"), people) if v is not None]
        for n in range(len(have)):
            for m in range(n + 1, len(have)):
                if all(abs(s - t) < 1e-9 for s, t in zip(have[n], have[m])): return have[n]
        return None


def spread(effect, papers, moved):
    """half of the interval: two standard errors; the products of all pairs of alloys that share a paper are added, and what the uncertainty of h adds"""
    alloys_of = defaultdict(list)
    for a, ps in papers.items():
        for p in ps: alloys_of[p].append(a)
    met = {}
    for group in alloys_of.values():
        for a in group: met.setdefault(a, set()).update(group)
    total = sum(effect[a] * sum(effect[b] for b in met[a]) for a in effect); return 2 * math.sqrt(max(total, sum(v * v for v in effect.values())) + sum(m * m for m in moved))


# ---- 1. is there a further phase?
def further(T, says, readers):
    def once(h):
        right, other, papers = {}, {}, {}
        for alloy, ps in T.on.items():
            if alloy not in SAYS["the model"]: continue
            as_judged = {p: T.fixed(alloy, p, "AB", h) for p in ps}; as_other = {p: T.fixed(alloy, p, readers, h) for p in ps}; r1, r2, used = [], [], set()
            for p in ps:
                z = as_judged[p]; mates = [o for o in ps if o != p and as_other[o] and o not in KIN[p]]
                if not z or not mates: continue
                yes = z[3]; no = z[0] + z[1] + z[2]; r2.append(sum(yes * as_other[o][3] + no * sum(as_other[o][:3]) for o in mates) / len(mates)); r1.append(yes if says(alloy) == 3 else no); used.update([p], mates)
            if r1: right[alloy], other[alloy], papers[alloy] = sum(r1) / len(r1), sum(r2) / len(r2), used
        return right, other, papers
    first = once(T.shares[0]); n = len(first[0]); mean = lambda d: sum(d.values()) / n; lead = mean(first[0]) - mean(first[1]); moved = [mean(x[0]) - mean(x[1]) - lead for x in map(once, T.shares[1:])]
    half = spread({a: (first[0][a] - first[1][a] - lead) / n for a in first[0]}, first[2], moved); return dict(alloys=n, right=100 * mean(first[0]), other_paper=100 * mean(first[1]), lead=100 * lead, low=100 * (lead - half), high=100 * (lead + half))


# ---- 2 and 3. the gap from shares of support
def collect(T, h, source, only=None, three=False, raw=False):
    """alloy -> (list of (class shares of the judged report, share of support for each class, support and confirmed, confirmed), papers used)
    source: alloy -> class, or None for a second paper; three: only second papers that have a third one count, and the third one judges"""
    out = {}
    for alloy, ps in T.on.items():
        if alloy not in SAYS["the model"] or (only is not None and alloy not in only): continue
        judged = [(p, T.sure(alloy, p)) for p in ps]; judged = [(p, s) for p, s in judged if s]
        if not judged: continue
        z = {p: T.fixed(alloy, p, "AB", h) for p in ps}; z = {p: v for p, v in z.items() if v}; y = z if not raw else {p: T.fixed(alloy, p, "AB", dict.fromkeys("ABCM", 1.0)) for p in z}; rows, used = [], set()
        for p, sure in judged:
            others = [o for o in z if o != p and o not in KIN[p]]
            if not others: continue
            if not three: third = [sum(z[o][c] for o in others) / len(others) for c in range(4)]; seconds = []; used.update(others)
            else:
                whole = [sum(z[o][c] for o in others) for c in range(4)]; inside = set(others); seconds = []
                for s in others:
                    out_ = [s] + [k for k in KIN[s] if k in inside]; left = len(others) - len(out_)
                    if left: seconds.append((s, [(whole[c] - sum(z[k][c] for k in out_)) / left for c in range(4)])); used.add(s); used.update(inside.difference(out_))
                if not seconds: continue
                third = [sum(t[c] for _, t in seconds) / len(seconds) for c in range(4)]
            if source is None: sup = [sum(y[s][c] for s, _ in seconds) / len(seconds) for c in range(4)]; both = [sum(y[s][c] * t[c] for s, t in seconds) / len(seconds) for c in range(4)]
            else: sup = [float(source[alloy] == c) for c in range(4)]; both = [sup[c] * third[c] for c in range(4)]
            rows.append((sure, sup, both, third)); used.add(p)
        if rows: out[alloy] = (rows, used)
    return out


def summed(found):
    S, C, per = [0.0] * 4, [0.0] * 4, {}; Sh, Ch = [0.0] * 4, [0.0] * 4
    for alloy, (rows, _) in found.items():
        n = len(rows); a = [[sum(sure[c] * f(c, sup, both, third) for sure, sup, both, third in rows) / n for c in range(4)] for f in (lambda c, s, b, t: s[c], lambda c, s, b, t: 1 - s[c], lambda c, s, b, t: b[c], lambda c, s, b, t: t[c] - b[c])]
        per[alloy] = a
        for c in range(4): S[c] += a[0][c]; C[c] += a[1][c]; Sh[c] += a[2][c]; Ch[c] += a[3][c]
    use = [c for c in range(4) if min(S[c], C[c]) > 0]
    if not use: return None
    total = sum(min(S[c], C[c]) for c in use); w = {c: min(S[c], C[c]) / total for c in use}; value = sum(w[c] * (Sh[c] / S[c] - Ch[c] / C[c]) for c in use)
    effect = {a: sum(w[c] * ((x[2][c] - Sh[c] / S[c] * x[0][c]) / S[c] - (x[3][c] - Ch[c] / C[c] * x[1][c]) / C[c]) for c in use) for a, x in per.items()}
    return value, effect, dict(rate_contradicted=100 * sum(Ch) / sum(C), rate_supported=100 * sum(Sh) / sum(S), share_contradicted=100 * sum(C) / (sum(C) + sum(S)))


def gap(T, source, **k):
    first = collect(T, T.shares[0], source, **k); got = summed(first)
    if got is None: return dict(alloys=len(first), reports=sum(len(r) for r, _ in first.values()))
    value, effect, rates = got; moved = [summed(collect(T, h, source, **k))[0] - value for h in T.shares[1:]]; half = spread(effect, {a: u for a, (_, u) in first.items()}, moved)
    return dict(rates, alloys=len(first), reports=sum(len(r) for r, _ in first.values()), gap=100 * value, low=100 * (value - half), high=100 * (value + half))


def ahead(T, one, two, raw=False):
    got = [[collect(T, h, s, three=True, raw=raw) for s in (one, two)] for h in T.shares]; v = [[summed(x) for x in pair] for pair in got]; d = [a[0] - b[0] for a, b in v]; effect = {a: v[0][0][1][a] - v[0][1][1][a] for a in v[0][0][1]}
    half = spread(effect, {a: got[0][0][a][1] | got[0][1][a][1] for a in effect}, [x - d[0] for x in d[1:]]); return dict(alloys=len(effect), gap=100 * d[0], low=100 * (d[0] - half), high=100 * (d[0] + half))


# ---- everything beside the first program
good = bad = 0; worst = 0.0; FIRST = {n: list(csv.DictReader(open(f"{RESULTS}/{n}.csv", encoding="utf-8"))) for n in ("yes_or_no", "both_forms", "another_paper", "alloy_kinds")}
def beside(what, mine, row):
    global good, bad, worst
    far = {k: abs(v - float(row[k])) for k, v in mine.items() if row[k] not in ("", "nan")}; d = max(far.values()); worst = max(worst, d); fine = d < 1e-6; good += fine; bad += not fine
    print(f"{what:104s}", *(f"{k}={mine[k]:.2f}" for k in ("right", "other_paper", "lead", "gap", "low", "high") if k in mine), "PASS" if fine else f"FAIL {({k: (mine[k], row[k]) for k in far if far[k] >= 1e-6})}")
TABLES = {(w, form): Table(form, halves) for w, halves in (("test half", (2,)), ("all alloys", (1, 2))) for form in SOURCE}
for w in ("test half", "all alloys"):
    T = TABLES[w, "raw answers"]
    for who, says in [(n, d.get) for n, d in SAYS.items()] + [("always none", lambda a: 0)]:
        for way, readers in (("another paper", "AB"), ("a reliably read paper", "AC"), ("a paper read by people", "CM")): beside(f"{w}: further phase, {who} beside {way}", further(T, says, readers), next(r for r in FIRST["yes_or_no"] if r["where"].startswith(w) and r["question"] == "further phase" and r["source"] == who and r["beside"] == way))
    found = {form: set(collect(TABLES[w, form], TABLES[w, form].shares[0], SAYS["the model"])) for form in SOURCE}
    for form in SOURCE:
        T = TABLES[w, form]; other = next(f for f in SOURCE if f != form)
        for part, only in (("all alloys of the form", found[form]), ("alloys judged in both forms", found[form] & found[other]), ("alloys judged in this form only", found[form] - found[other])):
            mine = gap(T, SAYS["the model"], only=only); n = {"contradicted": 0, "supported": 0, "divided": 0}; on = {k: set() for k in n}
            for a, (rows, _) in collect(T, T.shares[0], SAYS["the model"], only=only).items():
                for sure, *_ in rows: k = "divided" if max(sure) < 1 - 1e-9 else "supported" if sure[SAYS["the model"][a]] == max(sure) else "contradicted"; n[k] += 1; on[k].add(a)
            mine.update(n, contradicted_alloys=len(on["contradicted"]), supported_alloys=len(on["supported"])); beside(f"{w}, {form}: {part}", mine, next(r for r in FIRST["both_forms"] if r["where"] == f"{w}, {form}" and r["part"] == part))
        for who in ("another paper", *SAYS, "another paper as recorded"): beside(f"{w}, {form}, judged by a third paper: {who}", gap(T, SAYS.get(who), three=True, raw=who.endswith("recorded")), next(r for r in FIRST["another_paper"] if r["where"] == f"{w}, {form}" and r["source"] == who))
        for who in ("another paper", "another paper as recorded"): beside(f"{w}, {form}: the model minus {who}", ahead(T, SAYS["the model"], None, raw=who.endswith("recorded")), next(r for r in FIRST["another_paper"] if r["where"] == f"{w}, {form}" and r["source"] == "the model minus " + who))
T = TABLES["all alloys", "raw answers"]; papers, reviews, everything = defaultdict(set), defaultdict(set), set()
for (a, p), r in T.said.items():
    everything.add(a)
    if "A" in r or "B" in r: (reviews if REVIEW[p] else papers)[a].add(p)
one = [a for a in papers if len(papers[a]) == 1]; clear = sum(all(max(v) == 1 and v == next(iter(x)) for v in x) for x in ([r[c] for c in "AB" if c in r] for r in (T.said[a, next(iter(papers[a]))] for a in one)))
kinds = [len(everything), sum(len(v) >= 2 for v in papers.values()), clear, len(one) - clear, len(set(reviews) - set(papers)), len(everything - set(papers) - set(reviews))]
for mine, row in zip(kinds, FIRST["alloy_kinds"]): beside("alloys: " + row["kind"], {"alloys": mine}, row)
print(good, "PASS,", bad, "FAIL, largest difference %.2g" % worst)
