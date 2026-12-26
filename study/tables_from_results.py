"""Writes the tables of results_tanik/tables (CSV) from the stored results of the experiments; nothing is typed by hand.
Usage: python tables_from_results.py FOLDER"""
import csv
import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from recount_from_alloys import count                                        # noqa: E402

RUNS = ("second", "first", "all")
CLASS = {"F": "only fcc", "B": "only bcc", "D": "fcc and bcc", "O": "a further phase"}
WHO = {"the model": "the model (random forest)", "logistic regression": "logistic regression", "support vectors": "support vectors", "forest": None, "boosting": "boosted trees", "neural network": "small neural network", "nearest alloys": "vote of the nearest alloys",
       "refitted rule": "rule with its limits fitted anew", "Omega and size": "rule: Omega and size mismatch", "enthalpy and size": "rule: mixing enthalpy and size mismatch", "entropy over size": "rule: entropy over squared mismatch", "packing": "rule: packing angles",
       "first window": "rule: window of 2011", "electrons alone": "number of valence electrons alone", "commonest class": "the commonest class of the table", "always O": None, "another paper": "another paper on the same alloy"}
HALF = {"second half": "half that decides", "all alloys": "all alloys"}
WHERE = {"test half, raw answers": ("half that decides", "raw answers"), "test half, published table": ("half that decides", "published table"), "all alloys, raw answers": ("all alloys", "raw answers"), "all alloys, published table": ("all alloys", "published table")}


def rows(*name):
    with open(os.path.join(HERE, "results", *name), encoding="utf-8", newline="") as f:
        head, *body = csv.reader(f)
    head = [h if h not in head[:i] else h + " 2" for i, h in enumerate(head)]      # "half width" stands twice in some tables: the second one gets another name
    return [dict(zip(head, r)) for r in body]


def put(folder, name, head, out):
    with open(os.path.join(folder, name + ".csv"), "w", encoding="utf-8", newline="") as f:
        w = csv.writer(f, lineterminator="\n")
        w.writerow(head)
        w.writerows(out)


def r1(x):
    return "" if x in ("", None, "nan") else round(float(x), 1) + 0.0


def main(folder):
    os.makedirs(folder, exist_ok=True)
    G = ("gap", "low", "high")
    put(folder, "repeat", ["alloys_of", "reading", "source", "alloys", "reports", "contradicted", "rate_contradicted", "rate_supported", *G],
        [[*WHERE[r["where"]], WHO[r["line"]], int(r["alloys"]), int(r["reports"]), int(r["contradicted"]), *(r1(r[k]) for k in ("rate_contradicted", "rate_supported", *G))] for r in rows("later", "behind_the_gap.csv") if r["line"] in WHO])
    second, whole = ({r["fifth"]: r for r in rows(f, "fig6_fifths.csv")} for f in ("second_half", "all_alloys"))
    with open(os.path.join(HERE, "..", "tanik", "bands.json"), encoding="utf-8") as f:
        B = json.load(f)
    edge, vote = ([0, *(r1(100 * x) for x in b["edges"]), 100] for b in (B, B["vote"]))
    put(folder, "fifths", ["fifth", "share", "confirmed", "confirmed_deciding", "package_from", "package_to", "package_confirmed", "vote_from", "vote_to", "vote_confirmed"],
        [[k, *(round(100 * float(x), 2) for x in (whole[k]["mean share of the model"], whole[k]["confirmed by another paper"], second[k]["confirmed by another paper"])), edge[int(k) - 1], edge[int(k)], B["confirmed"][int(k) - 1], vote[int(k) - 1], vote[int(k)], B["vote"]["confirmed"][int(k) - 1]] for k in sorted(whole)])
    say = {"A later papers, the model": "the model, learned from papers of all years", "A' later papers, the model fitted here": "the same, fitted again on another machine", "B first report, the model": "the same, judging only the reports of an alloy's first year", "D later papers, vote from all papers": "vote of the nearest alloys, papers of all years",
           "E later papers, the model up to the year": "the model, learned from papers up to the year of the report", "C later papers, vote up to the year": "vote of the nearest alloys, papers up to the year of the report"}
    L = {(r["where"], r["line"]): r for r in rows("later", "later.csv")}
    out = [[*WHERE[w], say[k], int(L[w, k]["alloys"]), int(L[w, k]["reports"]), *(r1(L[w, k][x]) for x in ("rate_contradicted", "rate_supported", *G))] for w in WHERE for k in say]
    put(folder, "in_time", ["alloys_of", "reading", "source", "alloys", "reports", "rate_contradicted", "rate_supported", *G], out)
    put(folder, "in_time_difference", ["alloys_of", "reading", "alloys", "reports", "difference", "low", "high"], [[*WHERE[r["where"]], int(r["alloys"]), int(r["reports"]), *(r1(r[k]) for k in ("difference", "low", "high"))] for r in rows("later", "forest_minus_vote.csv")])
    put(folder, "differences", ["alloys_of", "reading", "rival", "alloys", "reports", "difference", "low", "high"],
        [[*WHERE[r["where"]], {"nearest alloys": WHO["nearest alloys"], "best published rule": "the published rule with the largest gap"}[r["rival"]], int(r["alloys"]), int(r["reports"]), *(r1(r[k]) for k in ("difference", "low", "high"))] for r in rows("later", "gap_difference.csv")])
    here = {r["predictor"]: r for r in rows("second_half", "predictors.csv")}
    out = []
    for r in rows("all_alloys", "predictors.csv"):                            # the forest is the model: it won in all five blocks
        if WHO[r["predictor"]]:
            other = here["another paper" if r["predictor"] == "another paper" else r["predictor"]]
            out.append([WHO[r["predictor"]], r1(r["right"]), r1(r["half width"]), *(r1(r[k]) if r["predictor"] != "another paper" else "" for k in ("minus another paper", "low", "high")), r1(other["right"]), *(r1(other[k]) if r["predictor"] != "another paper" else "" for k in ("minus another paper", "low", "high"))])
    put(folder, "right", ["source", "right", "half", "minus", "low", "high", "right2", "minus2", "low2", "high2"], sorted(out, key=lambda x: -x[1]))
    N = count()                                                               # the numbers of the tests with all their digits, from the stored rows
    out = []
    for key, word in (("H1 any", "any other paper"), ("H1 well read", "a paper that people or the more careful collection read"), ("H1 read by people", "a paper that people read"), ("H1 any, A without error", "any, if all misreadings were made in collection B"), ("H1 any, B without error", "any, if all misreadings were made in collection A"), ("H2", "any, both alloys cast, and the model is told so")):
        out.append([word, *(x for h in RUNS for x in (*(r1(N[f"{h}: {key}: {k}"]) for k in ("value", "low", "high")), int(N[f"{h}: {key}: alloys"])))])
    put(folder, "lead", ["other", *(f"{k}_{h}" for h in RUNS for k in ("value", "low", "high", "alloys"))], out)
    T = (("H1", "H1 any", "Does the model foretell the next report at most five points worse than another paper does?", "model minus paper", "above -5", "below -5"),
         ("H2", "H2", "Between cast alloys: does another paper foretell clearly better than the model?", "model minus paper", "below 0", "from -5 on, and not below 0"),
         ("H3", "H3", "Are reports that the model contradicts confirmed less often than others of the same class?", "supported minus contradicted", "above 0", "below 10, and not above 0"),
         ("H4", "H4", "Do two papers agree more often if both alloys were processed alike?", "same minus other processing", "above 0", "below 0"))
    put(folder, "tests", ["question", "measured", "yes_if", "no_if", "value", "low", "high", "alloys", "outcome"], [[q, m, a, b, *(r1(N[f"second: {k}: {x}"]) for x in ("value", "low", "high")), int(N[f"second: {k}: alloys"]), {"held": "yes", "refuted": "no", "open": "stayed open"}[N[f"second: {h} outcome"]]] for h, k, q, m, a, b in T])
    D = {(r["pairs"], r["classes"]): r for r in rows("all_alloys", "disagreement.csv")}
    word = {"both read by A": "both read by collection A", "both read by B": "both read by collection B", "one read by A, one by B": "one read by A, one by B", "both read by people": "both read by people (C, M)", "papers with an author in common": "papers with an author in common (left out everywhere else)"}
    put(folder, "disagreement", ["pairs", "alloys", "as_read", "repaired", "half", "lattice", "lattice_half"], [[word.get(p, p), int(D[p, "four"]["alloys"]), r1(D[p, "four"]["seen"]), *(r1(D[p, c][k]) for c in ("four", "lattice") for k in ("repaired", "half width 2"))] for p, c in D if c == "four"])
    beside = {"another paper": "any other paper", "a reliably read paper": "a paper that people or the more careful collection read", "a paper read by people": "a paper that people read"}
    way = {"lattice, 1/4 each, h of its own": "share of right readings measured on the lattice", "lattice, 1/4 each, h of the main line": "share of right readings of the four tests", "lattice, chance reading of the four classes, h of the main line": "the same, and a misread report follows the four classes of the tests"}
    say = {"the model": WHO["the model"], "nearest alloys": WHO["nearest alloys"], "best published rule": WHO["Omega and size"], "always none": "always no", "another paper": "a second paper", "another paper as recorded": "a second paper, as it was recorded",
           "the model minus another paper": "the model minus a second paper", "the model minus another paper as recorded": "the model minus a second paper, as it was recorded"}
    parts = rows("later", "yes_or_no.csv")                                    # added last: the counting of the four tests, also for the parts of a class
    put(folder, "further", ["alloys_of", "source", "beside", "alloys", "right", "other", "lead", "low", "high"], [[WHERE[r["where"]][0], say[r["source"]], beside[r["beside"]], int(r["alloys"]), *(r1(r[k]) for k in ("right", "other_paper", "lead", "low", "high"))] for r in parts if r["question"] == "further phase"])
    put(folder, "lattice", ["alloys_of", "way", "beside", "alloys", "right", "other", "lead"], [[WHERE[r["where"]][0], way[r["question"]], beside[r["beside"]], int(r["alloys"]), *(r1(r[k]) for k in ("right", "other_paper", "lead"))] for r in parts if r["question"] in way])
    put(folder, "another_paper", ["alloys_of", "reading", "source", "alloys", "reports", "contradicted", "rate_contradicted", "rate_supported", *G], [[*WHERE[r["where"]], say[r["source"]], int(r["alloys"]), int(r["reports"]), *(r1(r[k]) for k in ("share_contradicted", "rate_contradicted", "rate_supported", *G))] for r in rows("later", "another_paper.csv")])
    put(folder, "both_forms", ["alloys_of", "reading", "part", "alloys", "reports", "contradicted", "rate_contradicted", "rate_supported", *G], [[*WHERE[r["where"]], r["part"], int(r["alloys"]), int(r["reports"]), int(r["contradicted"]), *(r1(r[k]) for k in ("rate_contradicted", "rate_supported", *G))] for r in rows("later", "both_forms.csv")])
    put(folder, "alloy_kinds", ["kind", "alloys"], [[r["kind"].replace("Liu or Chizhevskiy", "collection A or B").replace("Machaka or Borg", "collection C or M"), int(r["alloys"])] for r in rows("later", "alloy_kinds.csv")])
    state = {"cast": "cast", "heat": "annealed or worked", "powder": "powder route, additive manufacturing"}
    put(folder, "processing", ["one", "other", "alloys", "differ", "half"], [[state[r["state in one paper"]], state[r["state in the other"]], int(r["alloys"]), r1(r["disagree repaired"]), r1(r["half width 2"])] for r in rows("all_alloys", "pairs_of_states.csv")])
    put(folder, "several", ["others", "alloys", "commonest", "one"], [[int(r["other papers"]), int(r["alloys"]), r1(r["commonest class of them right"]), r1(r["one of them right"])] for r in rows("all_alloys", "several_papers.csv")])
    third = {"any paper": "any paper", "well-read paper": "a paper that people or the more careful collection read", "paper read by people": "a paper that people read", "both cast, model told the state": "any paper, both alloys cast"}
    put(folder, "third", ["paper", "same", "confirmed", "with_paper", "with_model", "alloys"], [[third[r["the one paper"]], *(r1(r[k]) for k in ("the same class", "same: third paper confirms it", "different: third sides with the paper", "different: third sides with the model")), int(r["alloys"])] for r in rows("all_alloys", "whom_to_believe.csv") if r["the one paper"] in third])
    F = {(r["papers on the alloy"], r["predictor"]): r for r in rows("all_alloys", "famous_and_rare.csv")}
    put(folder, "papers", ["papers", "alloys", "model", "half", "near", "rule"], [[n, int(F[n, "the model"]["alloys"]), r1(F[n, "the model"]["right"]), r1(F[n, "the model"]["half width"]), r1(F[n, "nearest alloys"]["right"]), r1(F[n, "Omega and size"]["right"])] for n in dict.fromkeys(k[0] for k in F)])
    put(folder, "gap_by_source", ["source", "gap", "half", "rate_supported", "rate_contradicted", "contradicted"], [[WHO[r["predictor"]], r1(r["difference inside a class"]), r1(r["half width"]), *(r1(r[k]) for k in ("confirmed if the predictor confirms", "confirmed if it contradicts", "contradicted reports"))] for r in rows("all_alloys", "reports_to_repeat.csv") if WHO[r["predictor"]]])
    v = {"main result": "as in the main table", "confirmed by a well-read paper (A or people)": "judged by papers that people or collection A read", "confirmed by a paper read by people": "judged by papers that people read", "A without error": "all misreadings made in collection B", "B without error": "all misreadings made in collection A", "both cast, model told the state": "both alloys cast, and the model is told so", "without papers of the development table": "without papers of the table on which we tried the method", "only papers after 2019": "papers after 2019 alone"}
    put(folder, "gap_otherwise", ["alloys_of", "variant", "gap", "low", "high", "rate_supported", "rate_contradicted", "alloys", "reports"], [[HALF[r["alloys"]], v.get(r["variant"], r["variant"]), *(r1(r[k]) for k in ("difference inside a class", "low", "high", "confirmed if the model confirms", "confirmed if it contradicts")), int(r["number of alloys"]), int(r["reports"])] for r in rows("all_alloys", "what_moves_H3.csv")])
    C = {(r["named by"], r["class of the report"]): r for r in rows("all_alloys", "by_class.csv")}
    put(folder, "classes", ["class", "share", "paper", "model", "near", "rule"], [[CLASS[c], r1(C["the model", c]["share of the reports"]), *(r1(C[w, c]["named alike"]) for w in ("another paper", "the model", "nearest alloys", "Omega and size"))] for c in CLASS])


if __name__ == "__main__":
    main(sys.argv[1])
