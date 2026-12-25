#!/usr/bin/env python3
"""Between the two openings: the wording of all reports of collections A and B on the first half of the alloys, to repair the readers. Nothing of the second half is written or counted."""
import csv
import json
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
from second_paper import alloys, sources

KEEP = {"chemical_formula", "formula", "alloy", "composition", "synthesis_or_calculation", "synthesis_details", "experimental_details", "theoretical_details", "post_processing", "post-processing", "thermo-mechanical_post-processing",
        "crystallographic_phases", "phases", "precipitates", "secondary_phases", "intermetallic_compounds", "intermetallic_phases", "special_conditions"}
os.makedirs("out", exist_ok=True)
n = 0
with open("out/first_half_B.jsonl", "w", encoding="utf-8") as f:
    for r in sources._lines(sources.fetch("B")):
        x = sources.answer(r.get("prompt5"))
        for name, e in sources.alloy_entries(x) if x is not None else ():
            k = alloys.composition(name, e.get("chemical_formula") or e.get("formula") or e.get("alloy"), e.get("composition"))[0]
            if k is not None and alloys.first_half(k):
                f.write(json.dumps([sources.paper_of_b(r), alloys.name(k), {name: {q: v for q, v in e.items() if q in KEEP}}], ensure_ascii=False, default=lambda v: sorted(map(str, v))) + "\n")
                n += 1
m = 0
with open("out/first_half_A.csv", "w", newline="", encoding="utf-8") as f:
    w = csv.writer(f)
    for r in sources._lines(sources.fetch("A")):
        r = {str(k).strip('"').strip(): v for k, v in r.items()}
        k = alloys.key(alloys.read_formula(r["nominal_composition"])) or alloys.key(alloys.read_formula(r["name"]))
        if k is not None and alloys.first_half(k):
            w.writerow([sources.doi(r["doi"]) or f"a:{r['Paperid']}", alloys.name(k), r["phases"], r["alloy_condition"]])
            m += 1
print(n, "entries of B,", m, "lines of A")
json.dump(dict(entries_B=n, lines_A=m), open("out/result.json", "w"))
