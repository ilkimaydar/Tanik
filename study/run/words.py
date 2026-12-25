#!/usr/bin/env python3
"""Before the plan is sealed: every different wording of a phase or a treatment beside the way it is read. Alphabetical, without counts, without alloys and papers."""
import json
import os
import re
import sys
import time

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
from second_paper import alloys, phases, sources, states

os.makedirs("out", exist_ok=True)
t0 = time.time()
s = lambda g: "".join(sorted(g)) if g else "-"
cut = lambda x, n: re.sub(r"\s+", " ", str(x or "")).strip()[:n]
mask = lambda x: re.sub(r"\(?(?:[A-Z][a-z]?[\d.x]*){3,}\)?[\d.x]*", "<alloy>", str(x or ""))
W = {k: set() for k in ("B details", "A phases", "A state", "B phase", "B precipitate", "B state", "C phases", "C state")}
for r in sources._lines(sources.fetch("A")):
    r = {str(k).strip('"').strip(): v for k, v in r.items()}
    k = alloys.key(alloys.read_formula(r["nominal_composition"])) or alloys.key(alloys.read_formula(r["name"]))
    W["A phases"].add((cut(r["phases"], 110), s(phases.read_phases(r["phases"], k))))
    W["A state"].add((cut(r["alloy_condition"], 90), str(states.read_state(r["alloy_condition"]))))
for r in sources._lines(sources.fetch("B")):
    a = sources.answer(r.get("prompt5"))
    for name, e in sources.alloy_entries(a) if a else ():
        f = e.get("chemical_formula")
        k = alloys.key(alloys.read_formula(f if isinstance(f, str) else None))
        listed = e.get("crystallographic_phases") or e.get("phases") or []
        for x in listed if isinstance(listed, list) else [listed]:
            low = {str(q).lower(): v for q, v in x.items()} if isinstance(x, dict) else {"structure": x}
            if isinstance(x, dict):                                                           # where the free text or the formula decides
                bare = {q: v for q, v in low.items() if q not in ("details", "chemical_formula")}
                g0, g1 = s(phases.read_entry(bare, k)), s(phases.read_entry(x, k))
                if g0 != g1:
                    W["B details"].add((" | ".join((cut(low.get("structure"), 40), cut(low.get("phase_type"), 25), cut(low.get("space_group"), 12), cut(mask(low.get("chemical_formula")), 25), cut(mask(low.get("details")), 90))), f"{g0} > {g1}"))
            W["B phase"].add((" | ".join((cut(low.get("structure"), 60), cut(low.get("phase_type"), 30), cut(low.get("space_group"), 16), cut(low.get("crystallographic_state"), 20))), s(phases.read_entry(x, k))))
        for c in ("precipitates", "secondary_phases", "intermetallic_compounds", "intermetallic_phases"):
            more = e.get(c) or []
            for x in more if isinstance(more, list) else [more]:
                t = " | ".join(cut(v, 45) for q, v in x.items() if "method" not in str(q).lower()) if isinstance(x, dict) else cut(x, 80)
                W["B precipitate"].add((cut(t, 120), s(phases.read_precipitate(x, k))))
        made = e.get("synthesis_or_calculation") or e.get("synthesis_details") or {}
        if isinstance(made, dict):
            rest = cut(sources.flat({q: v for q, v in made.items() if q not in ("type", "method")}), 70)
            W["B state"].add((cut(sources.flat(made.get("method")), 50) + " | " + rest, str(states.read_route(sources.flat(made.get("method")), sources.flat({q: v for q, v in made.items() if q not in ("type", "method")}))) + ("" if states.is_experiment(made.get("type"), sources.flat(made.get("method"))) else " calculated")))
for r, e in zip(sources._lines(sources.fetch("C")), sources.read_c(sources.fetch("C"))):
    r = {str(k).strip(): (v or "").strip() for k, v in r.items()}
    W["C phases"].add((" | ".join((r["Microstructure_"], r["IM_Structure"], r["Microstructure"], r["Phases"])), s(e["letters"])))
    W["C state"].add((" | ".join(("AC" if r["Sythesis_Route"] == "AC" else r["Sythesis_Route"], cut(r["Hot-Cold_Working"], 5), "hom" if r["Homogenization_Temp"] else "", "ann" if r["Annealing_Temp"] else "")), str(e["state"])))
for k, v in W.items():
    v = sorted(v, key=lambda x: (x[1], x[0].lower(), x[0]))
    print(k, len(v), "different wordings", flush=True)
    with open("out/" + k.replace(" ", "_") + ".tsv", "w", encoding="utf-8") as f:
        f.writelines(f"{b}\t{a}\n" for a, b in v[:6000])
count = {}
sources.read_b(sources.fetch("B"), count)
json.dump({"wordings": {k: len(v) for k, v in W.items()}, "answers of B": count}, open("out/result.json", "w"))
print(count)
print("seconds", round(time.time() - t0))
