"""Measures the model of the package on the 745 alloys with independent papers: twenty groups as in the study, each foretold by a forest that has not seen the alloys of the group and their near twins.
(The study also hid every paper on these alloys. The package holds counts and no papers, so it cannot; this program says what that changes.)
From the shares and the stored rows (judged.csv: reports that two collections took down alike) come the five bands of bands.json; "vote" holds the same bands for the vote of the 25 most similar alloys.
Usage: make_bands.py PACKAGE_FOLDER ROWS_FOLDER"""
import csv, json, os, sys
import numpy as np
PK, ROWS = os.path.abspath(sys.argv[1]), os.path.abspath(sys.argv[2]); low = PK + "/tanik/bands.json"; first = not os.path.exists(low)
if first: json.dump({"edges": [0, 0, 0, 0], "confirmed": [0] * 5, "far": 1e9}, open(low, "w"))
sys.path.insert(0, PK)
from tanik import core      # noqa: E402
rows = lambda n: list(csv.DictReader(open(f"{ROWS}/{n}.csv", newline="")))      # noqa: E731
main = {r["alloy"] for r in rows("sides") if r["run"] == "all" and r["test"] == "H1 any"}; named = [r for r in rows("named") if r["alloy"] in main]; group = {}      # the 745 alloys of the study's twenty groups
for r in named: group.setdefault(r["group"], []).append(r)
assert len(named) == 745
shares = {}
for g, m in sorted(group.items(), key=lambda x: int(x[0])):
    p = core.foretell([core.read(r["alloy"]) for r in m]); shares.update({r["alloy"]: v for r, v in zip(m, p)}); print("group", g, len(m), flush=True)
C = "FBDO"; mine = {a: C[int(v.argmax())] for a, v in shares.items()}; theirs = {r["alloy"]: r["the model"] for r in named}; same = float(np.mean([mine[a] == theirs[a] for a in mine]))
side = {(r["test"], r["alloy"]): r for r in rows("sides") if r["run"] == "all"}; right = lambda n, t: 100 * float(np.mean([float(side[t, a][n[a]]) for a in n if (t, a) in side]))      # noqa: E731
def bands(shares):
    """five groups of the judged reports in the order of the share that a source gives to their class: borders, confirmed of 100, size"""
    J = sorted((float(shares[r["alloy"]]["FBDO".index(r["class"])]), float(r["weight"]), float(r["confirmed"])) for r in rows("judged") if r["run"] == "all"); s, w, y = (np.array(x) for x in zip(*J)); c = np.cumsum(w) / w.sum()
    edges = [round(float(s[np.searchsorted(c, q)]), 3) for q in (.2, .4, .6, .8)]; b = np.searchsorted(edges, s, side="right"); return edges, [round(100 * float(y[b == k].sum() / w[b == k].sum())) for k in range(5)], [round(float(w[b == k].sum()), 1) for k in range(5)]


edges, conf, size = bands(shares); votes = {r["alloy"]: np.array(list(core.similar(core.read(r["alloy"]))[1].values())) for r in named}; ve, vc, vs = bands(votes)
ok = core.COUNTS.sum(1) > 0; old = np.flatnonzero(ok)[::7]; far = np.sort([core.similar(core.KEYS[i])[0][0].distance for i in old]); out = {"edges": edges, "confirmed": conf, "far": round(float(np.quantile(far, .95)), 2), "weight": size, "vote": {"edges": ve, "confirmed": vc, "weight": vs}, "alloys": len({r["alloy"] for r in rows("judged") if r["run"] == "all"}),
    "same class as the model of the study": round(100 * same, 1), "right": round(right(mine, "H1 any"), 1), "right, model of the study": round(right(theirs, "H1 any"), 1), "another paper": round(100 * float(np.mean([float(side["H1 any", a]["another paper"]) for a in mine])), 1)}
json.dump(out, open(low, "w"), indent=1); print(json.dumps(out))
with open(ROWS + "/package_shares.csv", "w", newline="") as f: q = csv.writer(f, lineterminator="\n"); q.writerow(["alloy", *("share " + x for x in C)]); q.writerows([[a, *(f"{x:.5f}" for x in v)] for a, v in sorted(shares.items())])
