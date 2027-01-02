"""second_count_null_v2.py (second_count_null.py with one line repaired: judged.csv holds `confirmed` as a sum already weighted, see study/recount_from_alloys.py): a second count of the simulated gaps of the model, written from plans/PLAN_ACCURACY_ALONE.md alone (addendum of 1 January 2027).
Reads the stored rows of the study and RESULTS_FOLDER/null_by_source.csv, writes OUT_FOLDER/second_count_null_v2.csv and prints PASS or FAIL per value.
Usage, inside study/: python3 -B added_later/second_count_null_v2.py . results/accuracy_alone OUT_FOLDER (a folder that exists)"""
import csv, os, sys
import numpy as np
from scipy.optimize import minimize
from scipy.special import gammaln

ROWS = os.path.join(sys.argv[1], "results", "rows", "")
FIRST, OUT = sys.argv[2], sys.argv[3]
CLASSES = "FBDO"
WORLDS, SEED = 2000, 987654


def read(name):
    with open(ROWS + name, encoding="utf-8") as handle:
        return list(csv.DictReader(handle))


def simplex(values):
    v = np.clip(np.asarray(values, float), 0.0, None)
    return v / v.sum(axis=-1, keepdims=True)


sides, judged, named = read("sides.csv"), read("judged.csv"), read("named.csv")
call = {r["alloy"]: CLASSES.index(r["the model"]) for r in named}
alloy_rows = {run: {r["alloy"]: r for r in sides if r["run"] == run and r["test"] == "H1 any"} for run in ("all", "second")}


def dirichlet_fit():
    rows = list(alloy_rows["all"].values())
    n = np.array([int(r["reports"]) for r in rows], float)
    x = simplex([[float(r[c]) for c in CLASSES] for r in rows]) * n[:, None]

    def nll(log_a):
        a = np.exp(log_a)
        return -np.sum(gammaln(a.sum()) - gammaln(n + a.sum()) + np.sum(gammaln(x + a) - gammaln(a), axis=1))

    best = minimize(nll, np.zeros(4), method="L-BFGS-B")
    assert best.success, best.message
    return np.exp(best.x)


def observed(run):
    entries = [r for r in judged if r["run"] == run]
    num, den = np.zeros((4, 2)), np.zeros((4, 2))
    for r in entries:
        c = CLASSES.index(r["class"])
        s = int(call[r["alloy"]] == c)
        w = float(r["weight"])
        num[c, s] += float(r["confirmed"])
        den[c, s] += w
    total, weights = 0.0, 0.0
    for c in range(4):
        if den[c, 0] > 0 and den[c, 1] > 0:
            w = min(den[c, 0], den[c, 1])
            total += w * (num[c, 1] / den[c, 1] - num[c, 0] / den[c, 0])
            weights += w
    ids = sorted({r["alloy"] for r in entries}, key=int)
    acc = np.mean([float(alloy_rows[run][a][CLASSES[call[a]]]) for a in ids])
    return ids, 100 * total / weights, 100 * acc


def simulate(run, ids, acc_target, world, form, alpha, rng):
    rows = [alloy_rows[run][a] for a in ids]
    n = np.array([int(r["reports"]) for r in rows])
    shares = simplex([[float(r[c]) for c in CLASSES] for r in rows])
    judged_reports = {"all": 612, "second": 261}[run]
    ratio = judged_reports / n.sum()
    m = np.maximum(1, np.rint(n * ratio).astype(int))
    A = len(ids)
    if world == "fitted":
        p = np.stack([rng.dirichlet(alpha + shares[i] * n[i], WORLDS) for i in range(A)], axis=1)
    else:
        p = np.broadcast_to(shares, (WORLDS, A, 4)).copy()
    # reports of every alloy in every world, then the judged ones drawn without replacement
    count = np.stack([rng.multinomial(n[i], p[:, i, :]) for i in range(A)], axis=1)
    taken = np.zeros_like(count)
    left = np.broadcast_to(m, (WORLDS, A)).copy()
    rest = np.broadcast_to(n, (WORLDS, A)).copy()
    for c in range(3):
        rest = rest - count[:, :, c]
        taken[:, :, c] = rng.hypergeometric(count[:, :, c], rest, left)
        left = left - taken[:, :, c]
    taken[:, :, 3] = left
    # the source: its accuracy and nothing else
    calls_seen = np.bincount([call[a] for a in ids], minlength=4) / A
    best = p.argmax(axis=2)
    acc_best = p.max(axis=2).mean()
    if form == "M":
        acc_chance = (p * calls_seen).sum(axis=2).mean()
        lam = min(1.0, (acc_target / 100 - acc_chance) / (acc_best - acc_chance))
        other = np.searchsorted(np.cumsum(calls_seen), rng.random((WORLDS, A)), side="right").clip(0, 3)
        guess = np.where(rng.random((WORLDS, A)) < lam, best, other)
    else:
        def expected(beta):
            q = np.power(p, beta)
            q /= q.sum(axis=2, keepdims=True)
            return (q * p).sum(axis=2).mean()
        if acc_target / 100 >= acc_best:
            guess = best
        else:
            lo, hi = 0.0, 1.0
            while expected(hi) < acc_target / 100 and hi < 512:
                hi *= 2
            for _ in range(40):
                mid = (lo + hi) / 2
                lo, hi = (mid, hi) if expected(mid) < acc_target / 100 else (lo, mid)
            q = np.power(p, hi)
            q /= q.sum(axis=2, keepdims=True)
            guess = (rng.random((WORLDS, A))[:, :, None] > np.cumsum(q, axis=2)).sum(axis=2).clip(0, 3)
    # the gap of every world
    weight = taken / m[None, :, None]
    confirmed = (count - 1) / (n - 1)[None, :, None]
    supported = (guess[:, :, None] == np.arange(4)[None, None, :])
    total, weights = np.zeros(WORLDS), np.zeros(WORLDS)
    for c in range(4):
        w1 = (weight[:, :, c] * supported[:, :, c]).sum(axis=1)
        w0 = (weight[:, :, c] * ~supported[:, :, c]).sum(axis=1)
        x1 = (weight[:, :, c] * supported[:, :, c] * confirmed[:, :, c]).sum(axis=1)
        x0 = (weight[:, :, c] * ~supported[:, :, c] * confirmed[:, :, c]).sum(axis=1)
        ok = (w1 > 0) & (w0 > 0)
        w = np.where(ok, np.minimum(w1, w0), 0.0)
        total += np.where(ok, w * (x1 / np.where(ok, w1, 1) - x0 / np.where(ok, w0, 1)), 0.0)
        weights += w
    gaps = 100 * total / weights
    return gaps.mean(), np.percentile(gaps, 2.5), np.percentile(gaps, 97.5)


def main():
    rng = np.random.default_rng(SEED)
    alpha = dirichlet_fit()
    print("alpha", np.round(alpha, 4))
    with open(os.path.join(FIRST, "null_by_source.csv"), encoding="utf-8") as handle:
        first = {(r["where"], r["world"], r["form"]): r for r in csv.DictReader(handle) if r["source"] == "the model"}
    out, ok_all = [], True
    for run, where, tol in (("second", "test half", 1.5), ("all", "all alloys", 1.0)):
        ids, gap, acc = observed(run)
        for world in ("fitted", "observed shares"):
            for form in "MH":
                mean, low, high = simulate(run, ids, acc, world, form, alpha, rng)
                ref = first[(where, world, form)]
                checks = [abs(gap - float(ref["gap"])) < 0.01, abs(acc - float(ref["accuracy"])) < 0.01,
                          abs(mean - float(ref["null_mean"])) <= tol, abs(low - float(ref["null_low"])) <= tol, abs(high - float(ref["null_high"])) <= tol]
                ok = all(checks)
                ok_all &= ok
                out.append([where, world, form, len(ids), round(acc, 3), round(gap, 3), round(mean, 3), round(low, 3), round(high, 3),
                            ref["null_mean"], ref["null_low"], ref["null_high"], "PASS" if ok else "FAIL"])
                print("PASS" if ok else "FAIL", where, world, form, "alloys", len(ids), "gap %.3f acc %.3f" % (gap, acc),
                      "second %.2f [%.2f, %.2f]" % (mean, low, high), "first %.2f [%.2f, %.2f]" % (float(ref["null_mean"]), float(ref["null_low"]), float(ref["null_high"])), checks)
    with open(os.path.join(OUT, "second_count_null_v2.csv"), "w", encoding="utf-8", newline="") as handle:
        writer = csv.writer(handle)
        writer.writerow(["where", "world", "form", "alloys", "accuracy", "gap", "null_mean", "null_low", "null_high", "first_mean", "first_low", "first_high", "agrees"])
        writer.writerows(out)
    print("all agree" if ok_all else "NOT all agree")


main()
