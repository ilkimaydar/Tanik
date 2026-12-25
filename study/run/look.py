#!/usr/bin/env python3
"""Before the plan is sealed: can the readers read? Prints the structure of the collections and the words that the readers cannot read, in alphabetical
order and without counts. No phase is printed beside an alloy or a paper, and no phase is counted."""
import collections
import json
import os
import re
import sys
import time

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
from second_paper import alloys, phases, reports, sources, states

os.makedirs("out", exist_ok=True)
R, t0 = {}, time.time()
shape = lambda x: re.sub(r"[a-z]", "a", re.sub(r"[A-Z]", "A", re.sub(r"\d", "9", str(x))))[:70]
short = lambda v, n=1500: sorted({str(x).strip()[:70] for x in v if str(x).strip()})[:n]


def save():
    json.dump(R, open("out/result.json", "w"), ensure_ascii=False, indent=0)


for name in ("M", "A", "C"):
    path, count = sources.fetch(name), {}
    e = reports.clean(sources.READERS[name](path), count)
    R[name] = dict(left_out={f"{k[1]}": v for k, v in count.items()}, lines=len(e), units=len({(x["alloy"], x["paper"]) for x in e}), papers=len({x["paper"] for x in e}), alloys=len({x["alloy"] for x in e}), state_not_said=round(sum(x["state"] is None for x in e) / len(e), 3))
    print(name, json.dumps(R[name]), flush=True)
rows = [{str(k).strip('"').strip(): v for k, v in r.items()} for r in sources._lines("data/A.csv" if os.path.exists("data/A.csv") else sources.fetch("A"))]
R["A_unread_phases"] = short(r["phases"] for r in rows if phases.read_phases(r["phases"]) is None)
R["A_unread_formula"] = short((r["nominal_composition"] or r["name"] for r in rows if alloys.read_formula(r["nominal_composition"]) is None and alloys.read_formula(r["name"]) is None), 400)
R["A_unread_state"] = short((r["alloy_condition"] for r in rows if states.read_state(r["alloy_condition"]) is None), 600)
R["A_film_or_powder"] = short((r["alloy_condition"] for r in rows if states.read_state(r["alloy_condition"]) in ("film", "powder")), 250)
R["A_cast"] = short((r["alloy_condition"] for r in rows if states.read_state(r["alloy_condition"]) == "cast"), 250)
save()

rows = sources._lines(sources.fetch("B"))
R["B"] = dict(rows=len(rows), shapes={c: [shape(r.get(c)) for r in rows[:4000:571]] for c in ("article", "pdf_url", "reference", "source", "URL")},
              doi_from={c: sum(bool(sources.doi(r.get(c))) for r in rows) for c in ("reference", "URL", "article", "pdf_url")},
              same_doi=sum(sources.doi(r.get("reference")) == sources.doi(r.get("URL")) for r in rows if sources.doi(r.get("reference")) and sources.doi(r.get("URL"))), no_doi=[shape(r.get("article")) for r in rows if sources.paper_of_b(r).startswith("b:")][:12])
print("B", json.dumps(R["B"]), flush=True)
count, keys, unread, words = {}, collections.Counter(), collections.defaultdict(set), collections.defaultdict(set)
lines = []
for r in rows:
    p = sources.paper_of_b(r)
    lines += [sources._entry("B", p, *x) for x in sources.read_b_answer(r.get("prompt5"), count)]
    a = sources.answer(r.get("prompt5"))
    for name, e in sources.alloy_entries(a) if a else ():
        keys.update(k for k in e if not alloys.read_formula(str(k)))
        f = e.get("chemical_formula")
        if alloys.key(alloys.read_formula(f if isinstance(f, str) else None)) is None:
            unread["formula"].add(str(f)[:70])
        listed = e.get("crystallographic_phases") or e.get("phases") or []
        for x in listed if isinstance(listed, list) else [listed]:
            if isinstance(x, dict):
                low = {str(k).lower(): v for k, v in x.items()}
                keys.update("phase." + k for k in low)
                for c in ("phase_type", "crystallographic_state", "space_group"):
                    words[c].add(str(low.get(c, ""))[:50])
                if phases.read_entry(x) is None:
                    unread["structure of a phase that was not read"].add(str(low.get("structure", ""))[:60])
                else:
                    words["structure of a phase that was read"].add(str(low.get("structure", ""))[:60])
            else:
                unread["phase given as text, not read"].update([str(x)[:60]] if phases.read_phases(x) is None else [])
        more = e.get("precipitates") or []
        for x in more if isinstance(more, list) else [more]:
            keys.update("precipitate." + str(k).lower() for k in x) if isinstance(x, dict) else None
        made = e.get("synthesis_or_calculation") or e.get("synthesis_details") or {}
        if isinstance(made, dict):
            words["type"].add(str(made.get("type", ""))[:40])
            t = sources.flat({k: v for k, v in made.items() if k != "type"})
            (words if states.read_state(t) else unread)["method " + str(states.read_state(t))].add(str(sources.flat(made.get("method")))[:60])
R["B"].update(reading=count, keys=[k for k, n in keys.most_common(140)])
e = reports.clean(lines, c2 := {})
R["B"].update(left_out={f"{k[1]}": v for k, v in c2.items()}, lines=len(e), units=len({(x["alloy"], x["paper"]) for x in e}), papers=len({x["paper"] for x in e}), alloys=len({x["alloy"] for x in e}), state_not_said=round(sum(x["state"] is None for x in e) / max(len(e), 1), 3))
R["B_words"] = {k: short(v, 700) for k, v in words.items()}
R["B_unread"] = {k: short(v, 900) for k, v in unread.items()}
print("B", json.dumps({k: v for k, v in R["B"].items() if k not in ("shapes",)}), round(time.time() - t0), "s", flush=True)
save()
c3 = {}
e2 = reports.clean(sources.read_b_table(sources.fetch("B_table")), c3)
R["B_table"] = dict(left_out={f"{k[1]}": v for k, v in c3.items()}, units=len({(x["alloy"], x["paper"]) for x in e2}), papers=len({x["paper"] for x in e2}))
print("B table", json.dumps(R["B_table"]), flush=True)

# how the makers of B scored the phase entries: passages of their open article, and its fourth figure
try:
    text = sources.ask("https://www.ebi.ac.uk/europepmc/webservices/rest/PMC13086839/fullTextXML").decode("utf-8", "replace")
    text = re.sub(r"\s+", " ", re.sub(r"<[^>]+>", " ", text))
    i = text.find("Validation process")
    w = text[i:i + 5200].split(" ") if i >= 0 else []
    R["article"] = [" ".join(w[n:n + 110]) for n in range(0, len(w), 110)]
    R["article_more"] = [" ".join(text[max(0, m.start() - 200):m.end() + 300].split(" ")[:110]) for m in list(re.finditer(r"0\.5|graded|89\.8|78\.7|78\.3|scor(?:e|ing)", text))[:14]]
except Exception as x:
    R["article"] = [f"not read: {x}"]
for f in ("41597_2026_6930_Fig4_HTML.jpg", "41597_2026_6930_Fig3_HTML.jpg"):
    try:
        open("out/" + f, "wb").write(sources.ask("https://pmc-oa-opendata.s3.amazonaws.com/PMC13086839.1/" + f))
    except Exception as x:
        R.setdefault("figures", []).append(f"{f}: {x}"[:200])
R["seconds"] = round(time.time() - t0, 1)
save()
print("seconds", R["seconds"], [f for f in os.listdir("out")])
