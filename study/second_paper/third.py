"""What a third paper says. Descriptions, no test: written after the first half of the alloys was opened and before the second.

sides     one paper and a model name a class each for an alloy; how often is it the same, how often does a third paper then confirm it, and whom does
          the third paper side with where the two differ?
judged    two readers took down the same report; whose version do the other papers on the alloy confirm more often?
weighed   the shares of right readings that follow from `judged` in place of two equally good machine readers"""
import numpy as np

from .agree import NO_REPAIR, Estimate, Reading, neighbours_by_paper, over_alloys, repaired, standard_error, with_reading


def _ratio(top, bottom, near):
    """Sum over alloys divided by another sum over alloys, and its standard error."""
    value = top.sum() / bottom.sum()
    return float(value), standard_error((top - value * bottom) / bottom.sum(), near)


def sides(r, q, pairs, reading, guess, second="AB", target="AB", repair=True):
    """z: class vector of the one paper, y: of the third, g: of the model. z.g, y.g and z.y are right on average, and because the readings of two papers
    have nothing to do with each other, so are products of a term with z and a term with y. Each alloy has the same weight, inside it each report y."""
    i, j = pairs
    def f(h, what):
        z, y = repaired(q, h, second, reading.base), repaired(q, h, target, reading.base)
        m = ~np.isnan(z[i, 0]) & ~np.isnan(y[j, 0]) & ~np.isnan(guess[r.a[j], 0])
        i2, j2 = i[m], j[m]
        g = guess[r.a[j2]]
        zg, yg, zy = (z[i2] * g).sum(1), (y[j2] * g).sum(1), (z[i2] * y[j2]).sum(1)
        n = np.bincount(j2, minlength=len(y))
        t = np.nonzero(n)[0]
        mean = lambda v: over_alloys(r.a[t], np.bincount(j2, v, len(y))[t] / n[t])[1]
        alloy = np.unique(r.a[t])
        used = np.unique(np.concatenate([i2, j2]))
        near = neighbours_by_paper(r.a[used], r.p[used], alloy)
        top, bottom = {"the same class": (mean(zg), np.ones(len(alloy))), "same: third paper confirms it": (mean(zg * yg), mean(zg)),
                       "different: third sides with the paper": (mean(zy - zg * yg), mean(1 - zg)), "different: third sides with the model": (mean((1 - zg) * yg), mean(1 - zg)),
                       "different: paper minus model": (mean(zy - zg * yg - (1 - zg) * yg), mean(1 - zg))}[what]
        return *_ratio(top, bottom, near), dict(alloys=len(alloy), reports=len(t), pairs=len(i2))
    names = ("the same class", "same: third paper confirms it", "different: third sides with the paper", "different: third sides with the model", "different: paper minus model")
    return {w: with_reading(lambda h: f(h, w), reading, repair) for w in names}


def judged(r, q, pairs, x, y, third="AB"):
    """Ratio of the shares of right readings, h_y / h_x, on the reports that both took down: agreement beyond chance of the other papers (as read by
    `third`) with the version of y, divided by the same for x. Errors that both make alike fall out."""
    i, j = pairs
    q = dict(q, P=np.where(np.isnan(q["C"]), q["M"], q["C"]))
    z = repaired(q, NO_REPAIR, third)
    m = ~np.isnan(z[i, 0]) & ~np.isnan(q[x][j, 0]) & ~np.isnan(q[y][j, 0])
    i, j = i[m], j[m]
    n = np.bincount(j, minlength=len(z))
    t = np.nonzero(n)[0]
    b = 1 / z.shape[1]
    part = {v: over_alloys(r.a[t], np.bincount(j, (q[v][j] * z[i]).sum(1), len(z))[t] / n[t] - b)[1] for v in (x, y)}
    alloy, used = np.unique(r.a[t]), np.unique(np.concatenate([i, j]))
    value, se = _ratio(part[y], part[x], neighbours_by_paper(r.a[used], r.p[used], alloy))
    return Estimate.make(value, se, alloys=len(alloy), reports=len(t), first=float(part[x].mean() / (1 - b)), second=float(part[y].mean() / (1 - b)))


def weighed(q, papers, ratio):
    """h_A h_B as seen, h_B / h_A = ratio, both at most 1. Returns the reading and its tilt."""
    both = min(float(Reading(q, papers).rates["A with B"][0]), 0.999)
    tilt = float(np.clip((1 - np.log(max(ratio, 1e-6)) / np.log(both)) / 2, 0, 1))
    return Reading(q, papers, tilt=tilt), tilt
