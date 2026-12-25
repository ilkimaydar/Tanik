#!/usr/bin/env python3
"""Step 1. Reads the four collections and writes the table of reports.

out/reports_1.csv   lines of the first half of the alloys (split by checksum of the composition)
out/reports_2.bin   lines of the second half, closed until the second opening
out/table_1.csv, out/table_2.bin   the same with the table of collection B in place of its raw answers (a check)
out/sample_1.csv    100 lines of A and 100 of B from the first half, drawn by checksum, with the wording of the source beside the reading
out/papers.csv, out/common.csv   year, review, authors known; pairs of papers with an author in common (neither names nor ids)
out/result.json     counts; no count of phases
--made-up SEED      dress rehearsal: all phases are replaced by made-up ones before anything is counted or written"""
import argparse
import collections
import csv
import hashlib
import json
import os
import sys
import time
import zlib

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
import numpy as np

from second_paper import alloys, made_up, papers, reports, sources

a = argparse.ArgumentParser()
a.add_argument("--made-up", type=int)
a.add_argument("--facts", default="facts")
a.add_argument("--known", help="folder of an earlier run of this step: years and common authors are taken over, only papers in pairs that it did not compare are asked, at Crossref")
a.add_argument("--seal", default="SEAL.txt")
a.add_argument("--sample-from", type=int, default=0, help="which lines of the drawn order go into the sample: this one and the next 99")
a = a.parse_args()
os.makedirs("out", exist_ok=True)
t0, R = time.time(), {"made_up": a.made_up}
say = lambda *x: print(*x, f"[{time.time() - t0:.0f} s]", flush=True)

count, reading, entries = {}, {}, []
for name in "MABC":
    path = sources.fetch(name)
    raw = sources.read_b(path, reading) if name == "B" else sources.READERS[name](path)
    entries += reports.clean(raw, count)
    say(name, {k[1]: v for k, v in count.items() if k[0] == name})
R["lines"] = {f"{k[0]}: {k[1]}": v for k, v in sorted(count.items())}
R["answers_of_B"] = reading
if a.made_up is not None:
    entries = made_up.relabel(entries, a.made_up)
    say("ALL PHASES ARE MADE UP (dress rehearsal)")

count_t = {}
entries_t = [e for e in entries if e["reader"] != "B"] + reports.clean(sources.read_b_table(sources.fetch("B_table")), count_t)
R["lines_of_the_table_of_B"] = {k[1]: v for k, v in count_t.items()}
if a.made_up is not None:
    entries_t = made_up.relabel(entries_t, a.made_up)
table, common = {}, set()
a.facts = a.known or a.facts
if os.path.exists(a.facts + "/papers.csv"):
    with open(a.facts + "/papers.csv", newline="") as f:
        table = {x[0]: (int(x[1]) or None, x[2] == "1", x[3] == "1") for x in list(csv.reader(f))[1:]}
    with open(a.facts + "/common.csv", newline="") as f:
        common = {tuple(x) for x in list(csv.reader(f))[1:]}
secret = open(a.seal).read().strip() if os.path.exists(a.seal) else "rehearsal"
by = collections.defaultdict(set)
for e in entries + entries_t:
    by[e["alloy"]].add(e["paper"])
want = {e["paper"] for e in entries + entries_t}
new = want - set(table)
if a.known:                                                                                   # which papers stood on one alloy before is taken from both halves; nothing of them is shown
    old = collections.defaultdict(set)
    for stem in ("reports", "table"):
        with open(f"{a.known}/{stem}_1.csv", encoding="utf-8", newline="") as f, open(f"{a.known}/{stem}_2.bin", "rb") as g:
            for x in reports.read_lines(f.read()) + reports.read_lines(zlib.decompress(reports.scramble(g.read(), secret)).decode()):
                old[x[0]].add(x[1])
    pairs = papers.pairs_of(by.values()) - papers.pairs_of(old.values())
    ask = new | {p for c in pairs for p in c}
    facts = papers.look_up(ask, registers=("crossref",))
    t2, _ = papers.summary(facts, ask, {})
    table.update({p: v for p, v in t2.items() if p not in table})
    pairs = {c for c in pairs if table[c[0]][2] and table[c[1]][2]}
    common |= papers.compare(pairs, facts)
    R["asked_again"] = dict(pairs=len(pairs), papers=len(ask), found=sum(p in facts and bool(facts[p][2]) for p in ask), new_papers=len(new))
    say("pairs that were not compared before:", R["asked_again"])
    del facts, old, pairs
elif new:                                                                                       # a paper that is new is compared with all papers on its alloys
    ask = new | set().union(*[m for m in by.values() if m & new])
    facts = papers.look_up(ask) if not os.environ.get("SECOND_PAPER_FACTS") else {d: (v[0], {d}, {d}, v[1]) for d, v in json.load(open(os.environ["SECOND_PAPER_FACTS"]))["papers"].items()}
    t2, c2 = papers.summary(facts, ask, {k: m & ask for k, m in by.items() if m & new})
    table.update({p: v for p, v in t2.items() if p in new or p not in table})
    common |= c2
    say("papers looked up:", len(ask), "found:", sum(p in facts for p in ask))
    del facts
if os.environ.get("SECOND_PAPER_FACTS"):
    common |= {tuple(sorted(x)) for x in json.load(open(os.environ["SECOND_PAPER_FACTS"]))["common"]}
with open("out/papers.csv", "w", newline="") as f:
    w = csv.writer(f)
    w.writerow(["paper", "year", "review", "authors_known"])
    w.writerows([p, table[p][0] or 0, int(table[p][1]), int(table[p][2])] for p in sorted(want))
with open("out/common.csv", "w", newline="") as f:
    w = csv.writer(f)
    w.writerow(["paper", "other_paper"])
    w.writerows(sorted(c for c in common if c[0] in want and c[1] in want))

half = {alloys.name(k): alloys.first_half(k) for k in by}
def write(lines, stem):
    reports.write_lines(f"out/{stem}_1.csv", [x for x in lines if half[x[0]]])
    reports.write_lines("out/second.csv", [x for x in lines if not half[x[0]]])
    with open("out/second.csv", encoding="utf-8", newline="") as f:
        closed = reports.scramble(zlib.compress(f.read().encode(), 9), secret)
    with open(f"out/{stem}_2.bin", "wb") as f:
        f.write(closed)
    os.remove("out/second.csv")
lines = reports.table(entries)
write(lines, "reports")
write(reports.table(entries_t), "table")
if a.made_up is None:
    with open("out/sample_1.csv", "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f)
        w.writerow(["reader", "alloy", "paper", "read as", "state", "wording of the phases", "wording of the state", "wording of the composition"])
        for c in "AB":
            pick = [e for e in entries if e["reader"] == c and half[alloys.name(e["alloy"])] and e.get("raw")]
            pick.sort(key=lambda e: hashlib.sha256(repr((e["paper"], e["alloy"], e["raw"])).encode()).hexdigest())
            w.writerows([c, alloys.name(e["alloy"]), e["paper"], "".join(sorted(e["letters"])), e["state"] or "", *e["raw"]] for e in pick[a.sample_from:a.sample_from + 100])

r = reports.Reports(lines, table, common)
q = r.share("further")
have = {c: ~np.isnan(q[c][:, 0]) for c in reports.READERS}
ab, people = have["A"] | have["B"], have["C"] | have["M"]
first = np.array([half[k] for k in r.alloys])
def describe(use):
    i, j = r.pairs(use=use)
    n = np.bincount(np.unique(j), minlength=len(r.a)) if len(j) else np.zeros(len(r.a))
    per = np.bincount(r.a, n)
    return dict(units=int(use.sum()), papers=len(set(r.p[use])), alloys=len(set(r.a[use])), alloys_with_independent_papers=int((per > 0).sum()), reports_on_them=int(per.sum()), alloys_with_three_or_more=int((per >= 3).sum()), papers_reporting_them=len(set(r.p[j])), pairs=len(i))
R["sets"] = {"A or B": describe(ab), "A": describe(have["A"]), "B": describe(have["B"]), "C": describe(have["C"]), "M": describe(have["M"]), "A or B, first half": describe(ab & first[r.a]), "A or B, second half": describe(ab & ~first[r.a])}
def second(x, y):
    i, j = r.pairs()
    m = x[i] & y[j]
    return dict(alloys=len(set(r.a[j[m]])), reports=len(set(j[m])))
R["ways"] = {"any (A or B)": second(ab, ab), "well read (A or C)": second(have["A"] | have["C"], ab), "read by people (C or M)": second(people, ab)}
sure = people | (have["A"] & have["B"])
R["ways"]["reports that people or two readers read, against A or B"] = second(ab, sure)
R["read_twice"] = {x + y: int((have[x] & have[y]).sum()) for n, x in enumerate("ABCM") for y in "ABCM"[n + 1:]} | {"A and people": int((have["A"] & people).sum()), "all with A or B and people": int((ab & people).sum())}
casts = r.share("further", "cast")
cab = ~np.isnan(casts["A"][:, 0]) | ~np.isnan(casts["B"][:, 0])
R["cast"] = describe(cab)
R["states"] = dict(collections.Counter(x[3] or "not said" for x in lines))
R["papers"] = dict(all=len(want), year_known=sum(bool(table[p][0]) for p in want), reviews=sum(table[p][1] for p in want), authors_known=sum(table[p][2] for p in want), after_2019=sum((table[p][0] or 0) > 2019 for p in want), pairs_with_common_author=len(common))
R["seconds"] = round(time.time() - t0, 1)
json.dump(R, open("out/result.json", "w"), indent=0)
say(json.dumps(R["sets"]), json.dumps(R["ways"]), json.dumps(R["read_twice"]), json.dumps(R["cast"]), json.dumps(R["papers"]))
