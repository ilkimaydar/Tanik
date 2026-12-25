#!/usr/bin/env python3
"""A second program for the numbers of third.py and after.py, written from the definitions alone: plain loops and dictionaries, no line of the package.

usage: recount_more.py COMPILED PREDICTIONS CHOSEN RESULTS      RESULTS holds numbers.json, third.json, after.json (all alloys) and second_half/"""
import collections
import csv
import json
import sys

COMPILED, PREDICTIONS, CHOSEN, RESULTS = sys.argv[1:5]
FIRST, SECOND = COMPILED + "/reports_1.csv", COMPILED + "/reports_2_opened.csv"
failed = 0


def read(path):
    with open(path, newline="", encoding="utf-8") as f:
        return list(csv.reader(f))[1:]


def load_json(path):
    with open(path, encoding="utf-8") as f:
        return json.load(f)


PAPERS = {name: (review == "1", known == "1") for name, year, review, known in read(COMPILED + "/papers.csv")}
COMMON = {frozenset(pair) for pair in read(COMPILED + "/common.csv")}
WINNER = load_json(CHOSEN)["winner"]
NAMED = {"four": {}, "lattice": {}}                                                            # class that the model names for an alloy
for kind, name, alloy, part, *shares in read(PREDICTIONS):
    if kind in NAMED and name == WINNER[str(int(part.split()[1]) % 5)]:
        shares = [float(x or 0) for x in shares]
        NAMED[kind][alloy] = shares.index(max(shares))


def four(letters):
    return 3 if "x" in letters else 2 if "f" in letters and "b" in letters else 0 if "f" in letters else 1


def lattice(letters):
    return 2 if "f" in letters and "b" in letters else 0 if "f" in letters else 1 if "b" in letters else 3


def further(letters):
    return int("x" in letters)


class Collection:
    """share[alloy, paper, reader] = shares of the classes in the different lines of a report; papers[alloy] = all papers that report the alloy."""

    def __init__(self, files, klass, size):
        self.size, seen = size, collections.defaultdict(set)
        for path in files:
            for alloy, paper, reader, state, letters in read(path):
                seen[alloy, paper, reader].add((state, klass(letters)))
        self.share, self.papers = {}, collections.defaultdict(set)
        for key, lines in seen.items():
            self.share[key] = [sum(c == k for _, c in lines) / len(lines) for k in range(size)]
            self.papers[key[0]].add(key[1])

    def agreement(self, first, second):
        """Beyond chance, on the reports that both took down; each is a string of readers of which the one named earlier counts."""
        both = size = 0.0
        for alloy, papers in self.papers.items():
            for p in papers:
                x = next((self.share[alloy, p, r] for r in first if (alloy, p, r) in self.share), None)
                y = next((self.share[alloy, p, r] for r in second if (alloy, p, r) in self.share), None)
                if x and y:
                    x, y = [v - 1 / self.size for v in x], [v - 1 / self.size for v in y]
                    both += sum(a * b for a, b in zip(x, y))
                    size += (sum(a * a for a in x) + sum(b * b for b in y)) / 2
        return both / size

    def repaired(self, alloy, paper, readers, h):
        rows = [[1 / self.size + (v - 1 / self.size) / h[r] for v in self.share[alloy, paper, r]] for r in readers if (alloy, paper, r) in self.share]
        return [sum(column) / len(rows) for column in zip(*rows)] if rows else None

    def usable(self, alloy):
        return [p for p in sorted(self.papers[alloy]) if not PAPERS[p][0] and PAPERS[p][1]]


def dot(x, y):
    return sum(a * b for a, b in zip(x, y))


def mean(values):
    return sum(values) / len(values)


def compare(label, found, stored, limit=0.05, note=""):
    global failed
    good = abs(found - stored) <= limit
    failed += not good
    print(f"{label:78s} {found:9.3f} {stored:9.3f} {'PASS' if good else 'FAIL'} {note}".rstrip())


def third_paper(files, folder):
    """One paper i and the model name a class each; whom does a third paper j side with? And whose version of a report do other papers confirm?"""
    table, stored = Collection(files, four, 4), load_json(folder + "/third.json")
    both = table.agreement("A", "B")
    for label, h in (("any paper", dict.fromkeys("AB", both ** .5)), ("any paper, A without error", {"A": 1.0, "B": both}), ("any paper, as read", {"A": 1.0, "B": 1.0})):
        per_alloy = []
        for alloy in table.papers:
            z = {p: table.repaired(alloy, p, "AB", h) for p in table.usable(alloy)}
            z, g, per_report = {p: v for p, v in z.items() if v}, NAMED["four"][alloy], []
            for j in z:
                rows = [(z[i][g], z[i][g] * z[j][g], dot(z[i], z[j]) - z[i][g] * z[j][g], (1 - z[i][g]) * z[j][g]) for i in z if i != j and frozenset((i, j)) not in COMMON]
                if rows:
                    per_report.append([mean(c) for c in zip(*rows)])
            if per_report:
                per_alloy.append([mean(c) for c in zip(*per_report)])
        same, same_confirmed, with_paper, with_model = (mean(c) for c in zip(*per_alloy))
        for what, value in (("the same class", same), ("same: third paper confirms it", same_confirmed / same), ("different: third sides with the paper", with_paper / (1 - same)),
                            ("different: third sides with the model", with_model / (1 - same)), ("different: paper minus model", (with_paper - with_model) / (1 - same))):
            compare(f"{label}: {what}", 100 * value, stored[f"third paper, {label}: {what}"]["value"])
    for readers, name in (("AB", "any"), ("B", "B"), ("A", "A")):
        per_alloy = []
        for alloy in table.papers:
            papers, per_report = table.usable(alloy), []
            for j in papers:
                if (alloy, j, "A") in table.share and (alloy, j, "B") in table.share:
                    other = [table.repaired(alloy, i, readers, {"A": 1.0, "B": 1.0}) for i in papers if i != j and frozenset((i, j)) not in COMMON]
                    other = [z for z in other if z]
                    if other:
                        per_report.append([mean([dot(table.share[alloy, j, r], z) for z in other]) - 1 / 4 for r in "AB"])
            if per_report:
                per_alloy.append([mean(c) for c in zip(*per_report)])
        a, b = (sum(c) for c in zip(*per_alloy))
        compare(f"right readings, B over A, other papers read by {name}", b / a, stored[f"right readings, B over A, other papers read by {name}"]["value"], 0.002, f"{len(per_alloy)} alloys")


def lattice_and_further(files, stored):
    """The model minus another paper, for the lattice alone and for a further phase, yes or no."""
    for scheme, klass, size, named in (("lattice", lattice, 4, NAMED["lattice"]), ("further", further, 2, {a: int(c == 3) for a, c in NAMED["four"].items()})):
        table = Collection(files, klass, size)
        both, people = min(table.agreement("A", "B"), 1), table.agreement("A", "CM")
        for ends, tilt in (("equal readers", .5), ("A without error", 0.0), ("B without error", 1.0)):
            h = {"A": both ** tilt, "B": both ** (1 - tilt)}
            h["C"] = h["M"] = min(max(people / h["A"], .05), 1)
            for way, second in (("any", "AB"), ("well read", "AC"), ("read by people", "CM")):
                per_alloy = []
                for alloy in table.papers:
                    papers, per_report = table.usable(alloy), []
                    other = {p: table.repaired(alloy, p, second, h) for p in papers}
                    report = {p: table.repaired(alloy, p, "AB", h) for p in papers}
                    for j in papers:
                        agree = [dot(other[i], report[j]) for i in papers if i != j and other[i] and report[j] and frozenset((i, j)) not in COMMON]
                        if agree:
                            per_report.append(report[j][named[alloy]] - mean(agree))
                    if per_report:
                        per_alloy.append(mean(per_report))
                key = f"lead, {scheme}, {way}, {ends}, all alloys"
                compare(key, 100 * mean(per_alloy), stored[key]["value"], note=f"{len(per_alloy)} alloys")


def single_reports(files, stored):
    """Alloys that one paper reports with one class, and how many of these the model contradicts."""
    classes = collections.defaultdict(lambda: collections.defaultdict(set))
    for path in files:
        for alloy, paper, reader, state, letters in read(path):
            if reader in "AB" and not PAPERS[paper][0]:
                classes[alloy][paper].add(four(letters))
    single = {alloy: next(iter(papers.values())) for alloy, papers in classes.items() if len(papers) == 1}
    single = {alloy: next(iter(c)) for alloy, c in single.items() if len(c) == 1}
    compare("alloys with one paper and one class", len(single), stored["alloys with one paper and one class"], 0)
    compare("of them contradicted by the model", sum(c != NAMED["four"][alloy] for alloy, c in single.items()), stored["of them contradicted by the model"], 0)


print("What a third paper says, all alloys" + " " * 48 + "recount    stored")
third_paper([FIRST, SECOND], RESULTS)
print("The same, second half of the alloys")
third_paper([SECOND], RESULTS + "/second_half")
print("Looked at after both openings, all alloys")
later = load_json(RESULTS + "/after.json")
lattice_and_further([FIRST, SECOND], later)
single_reports([FIRST, SECOND], later)
print("failed", failed)
sys.exit(failed > 0)
