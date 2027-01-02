"""plans/PLAN_ACCURACY_ALONE.md: the gap that a source shows if it has its accuracy and nothing else, in a world where no report is wrong or special.
Usage, inside study/: python3 -I -B added_later/null_world.py . OUT_FOLDER (a folder that exists)"""
import collections, csv, os, sys
import numpy as np
from scipy.optimize import minimize
from scipy.special import gammaln

S, OUT = sys.argv[1], sys.argv[2]
CL = "FBDO"
W, SEED = 5000, 20270101
RUN = {"test half": "second", "all alloys": "all"}
rows = lambda n: list(csv.reader(open(os.path.join(S, "results", "rows", n + ".csv"), encoding="utf-8")))
sides = rows("sides")[1:]
judged = rows("judged")[1:]
named = list(csv.DictReader(open(os.path.join(S, "results", "rows", "named.csv"), encoding="utf-8")))
SAY = {r["alloy"]: r for r in named}
SOURCES = [c for c in list(named[0])[3:] if not c.startswith("share ")]


def alloys(run):
    """alloy -> (reports, shares as stored, another paper agrees)"""
    return {r[2]: (int(r[3]), np.array([float(x) for x in r[7:11]]), float(r[4])) for r in sides if r[0] == run and r[1] == "H1 any"}


def simplex(s):
    s = np.clip(s, 0, None)
    return s / s.sum()


# ---------------------------------------------------------------- fit of the class shares of the alloys
ALL = alloys("all")
N_all = np.array([ALL[a][0] for a in ALL], float)
C_all = np.array([ALL[a][0] * simplex(ALL[a][1]) for a in ALL])


def minus_log_likelihood(t):
    al = np.exp(t)
    A = al.sum()
    return -float(np.sum(gammaln(A) - gammaln(A + N_all)) + np.sum(gammaln(al + C_all) - gammaln(al)))


fit = min((minimize(minus_log_likelihood, np.log(np.full(4, x)), method="Nelder-Mead", options=dict(xatol=1e-8, fatol=1e-10, maxiter=20000)) for x in (0.1, 0.5, 2.0)), key=lambda r: r.fun)
ALPHA = np.exp(fit.x)


# ---------------------------------------------------------------- the gap, many worlds at once
def gap(w, h, call):
    """w, h: (worlds, alloys, 4) weight and confirmed sum of the judged reports of each class; call: (worlds, alloys) class that the source names"""
    size1 = np.empty((w.shape[0], 4)); size0 = np.empty_like(size1); hit1 = np.empty_like(size1); hit0 = np.empty_like(size1)
    for c in range(4):
        s = call == c
        size1[:, c] = (w[:, :, c] * s).sum(1); size0[:, c] = (w[:, :, c] * ~s).sum(1)
        hit1[:, c] = (h[:, :, c] * s).sum(1); hit0[:, c] = (h[:, :, c] * ~s).sum(1)
    least = np.minimum(size1, size0)
    least = np.where(least > 1e-12, least, 0.0)
    diff = np.where(least > 0, hit1 / np.maximum(size1, 1e-300) - hit0 / np.maximum(size0, 1e-300), 0.0)
    return 100 * (least * diff).sum(1) / least.sum(1)


def observed(run, who):
    ent = [(r[1], CL.index(r[2]), float(r[3]), float(r[4])) for r in judged if r[0] == run and SAY[r[1]][who] != ""]
    al = sorted({e[0] for e in ent}, key=int)
    ix = {a: i for i, a in enumerate(al)}
    w = np.zeros((1, len(al), 4)); h = np.zeros((1, len(al), 4))
    for a, c, wt, hit in ent:
        w[0, ix[a], c] += wt; h[0, ix[a], c] += hit
    call = np.array([[CL.index(SAY[a][who]) for a in al]])
    A = alloys(run)
    acc = float(np.mean([A[a][1][call[0, i]] for a, i in ix.items()]))
    freq = np.bincount(call[0], minlength=4) / len(al)
    return float(gap(w, h, call)[0]), acc, freq, al


def worlds(run, al, fitted, rng, number=W):
    A = alloys(run)
    n = np.array([A[a][0] for a in al])
    shares = np.array([simplex(A[a][1]) for a in al])
    total_judged = {"second": 261, "all": 612}[run]
    m = np.maximum(1, np.rint(n * total_judged / n.sum())).astype(int)
    if fitted:
        g = rng.gamma(ALPHA + n[:, None] * shares, size=(number, len(al), 4))
        p = g / g.sum(2, keepdims=True)
    else:
        p = np.broadcast_to(shares, (number, len(al), 4)).copy()
    k = rng.multinomial(np.broadcast_to(n, (number, len(al))), p)
    left_n = np.broadcast_to(n, (number, len(al))).copy()
    left_m = np.broadcast_to(m, (number, len(al))).copy()
    j = np.zeros_like(k)
    for c in range(3):
        j[:, :, c] = rng.hypergeometric(k[:, :, c], left_n - k[:, :, c], left_m)
        left_n -= k[:, :, c]; left_m -= j[:, :, c]
    j[:, :, 3] = left_m
    assert (j <= k).all() and (j.sum(2) == m).all()
    w = j / m[:, None]
    h = w * np.clip(k - 1, 0, None) / (n[:, None] - 1)
    return p, k, n, w, h


def placement(form, p, freq, target, rng_u, rng_g):
    """calls of a source with accuracy `target` and nothing else; returns calls, the parameter, and whether the accuracy can be reached"""
    if form == "M":
        top = float(p.max(2).mean()); by_chance = float((p @ freq).mean())
        lam = (target - by_chance) / (top - by_chance)
        reach = 0 <= lam <= 1
        lam = min(max(lam, 0.0), 1.0)
        guess = np.minimum(np.searchsorted(np.cumsum(freq), rng_u[1]), 3)
        return np.where(rng_u[0] < lam, p.argmax(2), guess), lam, reach
    lp = np.log(p + 1e-300)

    def accuracy(beta):                                   # expected accuracy over the first 1,000 worlds
        z = beta * lp[:1000]
        z -= z.max(2, keepdims=True)
        q = np.exp(z); q /= q.sum(2, keepdims=True)
        return float((q * p[:1000]).sum(2).mean())
    lo, hi = 0.0, 200.0
    reach = accuracy(lo) <= target <= accuracy(hi)
    for _ in range(60):
        mid = (lo + hi) / 2
        lo, hi = (mid, hi) if accuracy(mid) < target else (lo, mid)
    return (lo * lp + rng_g).argmax(2), lo, reach


body, check = [], []
for where, run in RUN.items():
    al = observed(run, "the model")[3]
    for fitted, kind in ((True, "fitted"), (False, "observed shares")):
        rng = np.random.default_rng([SEED, int(fitted), int(run == "all")])
        p, k, n, w, h = worlds(run, al, fitted, rng)
        u = rng.random((2, W, len(al)))
        g = rng.gumbel(size=(W, len(al), 4))
        for who in SOURCES:
            gap_seen, acc, freq, own = observed(run, who)
            if own != al:                                    # a source without a call on some alloy: the same alloys are left out of the world
                keep = np.array([a in set(own) for a in al])
            else:
                keep = np.ones(len(al), bool)
            for form in "MH":
                call, par, reach = placement(form, p[:, keep], freq, acc, u[:, :, keep], g[:, keep])
                v = gap(w[:, keep], h[:, keep], call)
                lo, hi = np.percentile(v, [2.5, 97.5])
                right = float((np.take_along_axis(p[:, keep], call[:, :, None], 2)).mean())
                body.append([where, kind, who, form, int(keep.sum()), round(100 * acc, 6), round(gap_seen, 6), round(float(v.mean()), 6), round(float(lo), 6), round(float(hi), 6),
                             "below" if gap_seen < lo else "above" if gap_seen > hi else "inside", round(float((v >= gap_seen).mean()), 6), round(par, 6), "yes" if reach else "no", round(100 * right, 6)])
    # check of fit: two reports on an alloy name the same class
    every = list(alloys(run))
    for fitted, kind in ((True, "fitted"), (False, "observed shares")):
        rng = np.random.default_rng([SEED, 7, int(fitted), int(run == "all")])
        p, k, n, w, h = worlds(run, every, fitted, rng, 500)
        agree = float(((k * (k - 1)).sum(2) / (n * (n - 1))).mean())
        A = alloys(run)
        check.append([where, kind, len(every), round(100 * float(np.mean([A[a][2] for a in every])), 6), round(100 * agree, 6)])

with open(os.path.join(OUT, "null_by_source.csv"), "w", newline="", encoding="utf-8") as f:
    wr = csv.writer(f)
    wr.writerow(["where", "world", "source", "form", "alloys", "accuracy", "gap", "null_mean", "null_low", "null_high", "position", "share_null_at_least_gap", "parameter", "reached", "accuracy_reached"])
    wr.writerows(body)
with open(os.path.join(OUT, "fit_check.csv"), "w", newline="", encoding="utf-8") as f:
    wr = csv.writer(f)
    wr.writerow(["where", "world", "alloys", "two_reports_agree_rows", "two_reports_agree_world"])
    wr.writerows(check)
rank = []
from scipy.stats import spearmanr
distinct = [s for s in SOURCES if s != "forest" and "cast" not in s]
for where in RUN:
    pick = {r[2]: (r[5], r[6]) for r in body if r[0] == where and r[1] == "fitted" and r[3] == "M"}
    rho = spearmanr([pick[s][0] for s in distinct], [pick[s][1] for s in distinct]).statistic
    rank.append([where, len(distinct), round(float(rho), 6)])
with open(os.path.join(OUT, "rank.csv"), "w", newline="", encoding="utf-8") as f:
    wr = csv.writer(f); wr.writerow(["where", "sources", "rank_correlation_accuracy_gap"]); wr.writerows(rank)
print("alpha", [round(float(x), 6) for x in ALPHA], "done")
