"""Analyses A to E of plans/PLAN_SOURCES_AND_CHECKS.md (every source, the classes, the share as a threshold, checks of the inference, the margin), from the stored rows of the study. Uses the estimator of recount_from_alloys.py (the study's second, independent counting).
Usage, inside study/: python3 -B added_later/rows_analyses.py . OUT_FOLDER"""
import collections, csv, json, math, os, sys
import numpy as np
sys.path.insert(0, sys.argv[1]); import recount_from_alloys as R
OUT = sys.argv[2]; os.makedirs(OUT, exist_ok=True)
CL = R.CLASSES
bonds, named = R.load()
SAY = {r["alloy"]: r for r in named}
SOURCES = [c for c in list(named[0])[3:] if not c.startswith("share ")]
RUNS = {"second": "test half", "all": "all alloys"}
J = {run: [(a, c, float(w), [float(x) for x in h]) for r, a, c, w, *h in R.rows("judged") if r == run] for run in RUNS}
SHARE = {(r["alloy"], c): float(r["share " + c]) for r in named for c in CL}
TOP = {r["alloy"]: max(float(r["share " + c]) for c in CL) for r in named}
def put(name, head, body):
    with open(os.path.join(OUT, name + ".csv"), "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f); w.writerow(head); w.writerows(body)
def f9(x): return repr(round(float(x), 9))

def counts(J_, supported):
    yes = [x for x in J_ if supported(x[0], x[1])]; no = [x for x in J_ if not supported(x[0], x[1])]
    return dict(reports_supported=sum(1 for _ in yes), reports_contradicted=sum(1 for _ in no), alloys_supported=len({x[0] for x in yes}), alloys_contradicted=len({x[0] for x in no}),
                weight_supported=sum(x[2] for x in yes), weight_contradicted=sum(x[2] for x in no))

def gap_of(run, supported, J_=None, within=True):
    J_ = J[run] if J_ is None else J_
    return R.gap([(a, c, w, h, supported(a, c)) for a, c, w, h in J_], bonds[run, "H3"], within)[0]

# A. every source
body = []
for run, where in RUNS.items():
    for who in SOURCES:
        J_ = [x for x in J[run] if SAY[x[0]][who] != ""]
        sup = lambda a, c, who=who: SAY[a][who] == c
        e = gap_of(run, sup, J_)
        body.append([where, who, e["alloys"], f9(e["value"]), f9(e["low"]), f9(e["high"]), f9(e["rate_if_contradicted"]), f9(e["rate_if_confirmed"]), f9(e["share_contradicted"])])
put("gap_by_source", ["where", "source", "alloys", "gap", "low", "high", "rate_contradicted", "rate_supported", "share_contradicted"], body)
LEADS = {}
for run, where in RUNS.items():
    LEADS[where] = R.leads(run, bonds, named)
body = []
for where, N in LEADS.items():
    for who in SOURCES:
        if who == "the model, told that the alloy is cast": continue
        tests = {"any": N["H1 any"] if who == "the model" else N["lead " + who]}
        body.append([where, who, f9(tests["any"]["value"]), f9(tests["any"]["low"]), f9(tests["any"]["high"]), f9(tests["any"]["right"])])
put("lead_by_source", ["where", "source", "lead", "low", "high", "right"], body)

# B. classes
model = lambda a, c: SAY[a]["the model"] == c
body, loco = [], []
for run, where in RUNS.items():
    size, hits, n = collections.Counter(), collections.Counter(), collections.Counter()
    for a, c, w, h in J[run]:
        s = model(a, c); size[c, s] += w; hits[c, s] += h[0]; n[c, s] += 1
    least = {c: min(size[c, True], size[c, False]) for c in CL}; total = sum(v for v in least.values() if v > 0)
    for c in CL:
        body.append([where, c, n[c, True], n[c, False], f9(size[c, True]), f9(size[c, False]), f9(100 * hits[c, True] / size[c, True]) if size[c, True] else "", f9(100 * hits[c, False] / size[c, False]) if size[c, False] else "", f9(100 * least[c] / total)])
    for c in CL:
        e = gap_of(run, model, [x for x in J[run] if x[1] != c])
        loco.append([where, "without " + c, e["alloys"], f9(e["value"]), f9(e["low"]), f9(e["high"])])
    e = gap_of(run, model, within=False); loco.append([where, "without classes", e["alloys"], f9(e["value"]), f9(e["low"]), f9(e["high"])])
    # equal class weights: mean of the class differences, each class one; influence as in R.gap with share 1/k
    ks = [c for c in CL if least[c] > 0]
    three = [sum((sum(h[m] for a, cc, w, h in J[run] if cc == c and model(a, cc)) / size[c, True]) - (sum(h[m] for a, cc, w, h in J[run] if cc == c and not model(a, cc)) / size[c, False]) for c in ks) / len(ks) for m in range(3)]
    infl = collections.defaultdict(float)
    for a, c, w, h in J[run]:
        s = model(a, c); infl[a] += 0.0
        if c in ks: infl[a] += (1 if s else -1) / len(ks) / size[c, s] * (h[0] - hits[c, s] / size[c, s] * w)
    e = R.estimate(three, R.error(infl, bonds[run, "H3"])); loco.append([where, "classes weighted equally", len(infl), f9(e["value"]), f9(e["low"]), f9(e["high"])])
put("classes", ["where", "class", "supported", "contradicted", "weight_supported", "weight_contradicted", "confirmed_supported", "confirmed_contradicted", "stratum_weight"], body)
put("classes_gap", ["where", "variant", "alloys", "gap", "low", "high"], loco)

# C. share threshold and model's top share
body = []
for run, where in RUNS.items():
    rules = [("not the largest share", model)] + [(f"share below {t}", (lambda a, c, t=t: SHARE[a, c] >= t)) for t in (0.1, 0.2, 0.3, 0.4, 0.5)]
    for name, sup in rules:
        k = counts(J[run], sup); e = gap_of(run, sup)
        body.append([where, name, k["reports_contradicted"], k["alloys_contradicted"], f9(e["share_contradicted"]), f9(e["rate_if_contradicted"]), f9(e["rate_if_confirmed"]), f9(e["value"]), f9(e["low"]), f9(e["high"])])
put("threshold", ["where", "rule", "reports_contradicted", "alloys_contradicted", "share_contradicted", "rate_contradicted", "rate_supported", "gap", "low", "high"], body)
body = []
for run, where in RUNS.items():
    med = float(np.median([TOP[a] for a in sorted({x[0] for x in J[run]})]))
    for name, keep in (("largest share at least the median", lambda a: TOP[a] >= med), ("largest share below the median", lambda a: TOP[a] < med)):
        J_ = [x for x in J[run] if keep(x[0])]; k = counts(J_, model); e = gap_of(run, model, J_)
        body.append([where, name, f9(med), k["reports_contradicted"], e["alloys"], f9(e["share_contradicted"]), f9(e["rate_if_contradicted"]), f9(e["rate_if_confirmed"]), f9(e["value"]), f9(e["low"]), f9(e["high"])])
put("confidence", ["where", "alloys_kept", "median", "reports_contradicted", "alloys", "share_contradicted", "rate_contradicted", "rate_supported", "gap", "low", "high"], body)

# D. inference checks
def value(J_, says):
    size = np.zeros((4, 2)); hits = np.zeros((4, 2))
    for i, c, w, h in J_:
        s = int(says[i] == c); size[c, s] += w; hits[c, s] += h
    least = size.min(1); ok = least > 0
    return float((least[ok] * (hits[ok, 1] / size[ok, 1] - hits[ok, 0] / size[ok, 0])).sum() / least[ok].sum())
body = []
for run, where in RUNS.items():
    al = sorted({x[0] for x in J[run]}, key=int); ix = {a: i for i, a in enumerate(al)}
    C_ = np.array([CL.index(x[1]) for x in J[run]]); A_ = np.array([ix[x[0]] for x in J[run]]); W_ = np.array([x[2] for x in J[run]]); H_ = np.array([x[3][0] for x in J[run]])
    says = np.array([CL.index(SAY[a]["the model"]) for a in al])
    def val(s, mult=None):
        w = W_ if mult is None else W_ * mult[A_]; h = H_ if mult is None else H_ * mult[A_]
        y = (s[A_] == C_).astype(int); idx = C_ * 2 + y
        size = np.bincount(idx, w, 8).reshape(4, 2); hits = np.bincount(idx, h, 8).reshape(4, 2); least = size.min(1); ok = least > 0
        if not ok.any(): return np.nan
        return float((least[ok] * (hits[ok, 1] / size[ok, 1] - hits[ok, 0] / size[ok, 0])).sum() / least[ok].sum())
    obs = val(says); rng = np.random.default_rng(20270101); N = 20000; ge = 0; top = -1e9; per = []
    for _ in range(N):
        v = val(rng.permutation(says)); per.append(v); ge += v >= obs - 1e-12
    per = np.array(per)
    groups = [int(SAY[a]["group"]) for a in al]; left = {}
    for g in sorted(set(groups)):
        mult = np.array([0.0 if x == g else 1.0 for x in groups]); left[g] = val(says, mult)
    rng = np.random.default_rng(20270101); boot = []
    for _ in range(5000):
        mult = np.bincount(rng.integers(0, len(al), len(al)), minlength=len(al)).astype(float); boot.append(val(says, mult))
    boot = np.array(boot); boot = boot[~np.isnan(boot)]
    e = gap_of(run, model)
    assert abs(100 * obs - e["value"]) < 1e-6
    body.append([where, len(al), f9(100 * obs), N, ge, f9((ge + 1) / (N + 1)), f9(100 * np.nanpercentile(per, 99.9)), f9(100 * np.nanmax(per)), len(left), f9(100 * min(left.values())), f9(100 * max(left.values())), f9(100 * np.percentile(boot, 2.5)), f9(100 * np.percentile(boot, 97.5))])
put("inference", ["where", "alloys", "gap", "permutations", "at_least_as_large", "p_one_sided", "permuted_999", "permuted_max", "groups", "leave_group_min", "leave_group_max", "boot_low", "boot_high"], body)

# E. margin at which the main test would have been passed
body = []
for where, N in LEADS.items():
    lows = {k: N[k]["low"] for k in ("H1 any", "H1 well read", "H1 read by people", "H1 any, A without error", "H1 any, B without error")}
    worst = min(lows, key=lows.get)
    body.append([where, worst, f9(N[worst]["value"]), f9(lows[worst]), f9(-lows[worst])])
put("margin", ["where", "line", "lead", "low", "margin_needed"], body)
print("done")
