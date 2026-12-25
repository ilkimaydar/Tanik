"""Writes made-up files in the formats of the four collections, with a known answer."""
import csv
import hashlib
import json
import os
import sys

import numpy as np

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
from second_paper import alloys, made_up

WORDS = {0: ["FCC", "fcc", "FCC + L12", "face-centered cubic"], 1: ["BCC", "BCC + B2", "bcc", "B2"], 2: ["FCC + BCC", "BCC + FCC", "FCC + B2"], 3: ["FCC + sigma", "BCC + Laves", "HCP", "BCC + C14 Laves", "FCC + Cr23C6"]}


def truth(seed, n_alloys, n_papers, famous):
    """Alloys whose class follows from the composition with some scatter, so that models can learn it."""
    names, a, p = made_up.pattern(seed, n_alloys, n_papers, famous)
    r = np.random.default_rng(seed + 1)
    keys = [tuple((e, int(round(float(n) * 10))) for e, n in alloys.re.findall(r"([A-Z][a-z]?)([\d.]+)", k)) for k in names]
    score = []
    for k in keys:
        x = {e: n / 1000 for e, n in k}
        score.append([sum(x.get(e, 0) for e in ("Ni", "Co", "Cu", "Mn")), sum(x.get(e, 0) for e in ("Al", "V", "Nb", "Ta", "W", "Mo")), .35, sum(x.get(e, 0) for e in ("Ti", "Zr", "Hf")) + .05])
    s = np.array(score) * 9
    shares = np.exp(s - s.max(1, keepdims=True))
    shares /= shares.sum(1, keepdims=True)
    y = (shares[a].cumsum(1) < r.random(len(a))[:, None]).sum(1).clip(0, 3)
    return names, keys, a, p, shares, y


def write(folder, seed=5, n_alloys=260, n_papers=300, famous=5, h=(0.93, 0.85, 0.97)):
    os.makedirs(folder, exist_ok=True)
    names, keys, a, p, shares, y = truth(seed, n_alloys, n_papers, famous)
    r = np.random.default_rng(seed + 2)
    who = r.random(p.max() + 1)
    A, B = who[p] < .45, who[p] >= .45
    B |= A & (r.random(len(a)) < .3)
    people = A & (r.random(len(a)) < .4)
    C, M = people & (r.random(len(a)) < .5), people
    doi = [f"10.9999/x.{i}" for i in range(p.max() + 1)]
    word = lambda c: str(r.choice(WORDS[int(c)]))
    state = (a * 7 + p) % 3
    formula = ["".join(f"{e}{n / 10:g}" for e, n in k) for k in keys]
    files = {}

    def save(name, head, rows):
        path = os.path.join(folder, name + ".csv")
        with open(path, "w", newline="", encoding="utf-8") as f:
            w = csv.writer(f)
            w.writerow(head)
            w.writerows(rows)
        files[name] = ("made-up", os.path.getsize(path), hashlib.sha256(open(path, "rb").read()).hexdigest())

    ga, gb, gc, gm = (made_up.misread(r, y, x) for x in (h[0], h[1], h[2], h[2]))
    save("A", ["name", "nominal_composition", "measured_composition", "lattice_constant", "phases", "alloy_condition", "doi", "confidence_scores", "Paperid", "0"],
         [[names[a[u]], formula[a[u]], "", "", word(ga[u]), ["as-cast", "annealed at 1000°C for 24h", "SPS at 900°C"][state[u]], doi[p[u]], "", p[u], ""] for u in np.nonzero(A)[0]])
    by = {}
    for u in np.nonzero(B)[0]:
        by.setdefault(p[u], []).append(u)
    rows = []
    for q, units in sorted(by.items()):
        x = {}
        for u in units:
            ph = []
            for part in word(gb[u]).split(" + "):
                ph.append(dict(phase_type="solid solution" if part.upper()[:3] in ("FCC", "BCC", "FAC") else "intermetallic compound", chemical_formula="", crystallographic_state="crystalline", structure=part, space_group="", detection_method="XRD", details=""))
            x[names[a[u]]] = dict(chemical_formula=formula[a[u]], crystallographic_phases=ph, precipitates=[], synthesis_or_calculation=dict(type="experimental", method=["arc melting", "arc melting", "spark plasma sintering"][state[u]], parameters=[{}, {"annealing": "1000 C for 24 h"}, {}][state[u]]), special_conditions="None")
        rows.append([len(rows), f"parsed_output-{doi[q].replace('/', '-')}.pdf.md", "", "", "", "", "", "```json\n" + json.dumps(x) + "\n```", "", doi[q], "made-up", "", ""])
    save("B", ["", "article", "pdf_url", "prompt1", "prompt2", "prompt3", "prompt4", "prompt5", "context_missread_bug", "reference", "source", "URL", "compound"], rows)
    save("B_table", ["id", "Paper", "Name", "Alloy", "Nb of phase", "Phase", "Experimental or theoretical", "Experimental details", "Theoretical details", "Special conditions", "Type of solution"],
         [[0, doi[p[u]], "", formula[a[u]], 1, word(gb[u]), "experimental", "arc melting", "", "", ""] for u in np.nonzero(B)[0]])
    short = {0: ("fcc", ""), 1: ("bcc", ""), 2: ("fcc+bcc", ""), 3: ("bcc+IM", "sigma")}
    save("C", ["Alloy ID", "Alloy", "Sythesis_Route", "Hot-Cold_Working", "Homogenization_Temp", "Annealing_Temp", "Microstructure_", "IM_Structure", "Microstructure", "Phases", "References"],
         [[u, formula[a[u]], "PM" if state[u] == 2 else "AC", "", "", "1000" if state[u] == 1 else "", *short[int(gc[u])], "", "", doi[p[u]]] for u in np.nonzero(C)[0]])
    old = {0: "FCC", 1: "BCC", 2: "FCC+BCC", 3: "BCC+Sec."}
    save("M", ["FORMULA", "PROPERTY: Microstructure", "PROPERTY: Processing method", "REFERENCE: doi", "REFERENCE: year"],
         [[formula[a[u]], old[int(gm[u])], ["CAST", "ANNEAL", "POWDER"][state[u]], doi[p[u]], 2010] for u in np.nonzero(M)[0]])
    with open(os.path.join(folder, "files.json"), "w") as f:
        json.dump(files, f)
    facts = {d: [2000 + i % 25, False, True] for i, d in enumerate(doi)}
    with open(os.path.join(folder, "facts.json"), "w") as f:
        json.dump(dict(papers=facts, common=[[doi[i], doi[i + 1]] for i in range(0, len(doi) - 1, 17)]), f)
    return dict(names=names, a=a, p=p, y=y, shares=shares, doi=doi)


if __name__ == "__main__":
    write(sys.argv[1])
