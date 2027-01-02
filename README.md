# Tanik

**One paper calls your alloy single-phase, the next one finds a second phase. Tanik shows what the papers on this alloy and on the most similar ones name, and which reported phases deserve a second look.**

Maintained by Ilkim Aydar, University of the District of Columbia. A manuscript that describes the method is in preparation.

<!-- project: badges -->
[![Website](https://img.shields.io/badge/Website-open-1f4b7a)](https://ilkimaydar.github.io/Tanik/)
[![Code: MIT](https://img.shields.io/badge/Code-MIT-blue.svg)](LICENSE)
[![verification](https://github.com/ilkimaydar/Tanik/actions/workflows/ci.yml/badge.svg)](https://github.com/ilkimaydar/Tanik/actions/workflows/ci.yml)
[![Quickstart in Colab](https://img.shields.io/badge/Colab-Quickstart-F9AB00)](https://colab.research.google.com/github/ilkimaydar/Tanik/blob/main/Tanik_Quickstart.ipynb)
[![Benchmarks in Colab](https://img.shields.io/badge/Colab-Benchmarks-F9AB00)](https://colab.research.google.com/github/ilkimaydar/Tanik/blob/main/Tanik_Benchmarks.ipynb)
[![Demo](https://img.shields.io/badge/Hugging_Face-Demo-FFD21E)](https://huggingface.co/spaces/ilkimaydar/Tanik-demo)
<!-- end -->

**Tanik** (from Turkish *tanık*, witness) is for people who choose alloys to cast, or who train models on tables of reported phases. Such tables contradict themselves: for AlCoCrFeNi alone, 260 papers name everything from only fcc to a further phase. Usually these alloys are thrown out before a model is trained. We kept them and asked what they can tell. Only reports that two collections recorded alike are judged, by other papers on the same alloy. If a model that knows only the composition, and has never seen the alloy, contradicts a report, another paper confirms this report in 34 of 100 cases; if it supports the report, in 76. Earlier papers count here, too. The size of this gap is uncertain: with another form of one collection it is smaller. Read it with care, because accuracy alone can explain it. We simulated alloys on which none of the reports is wrong, and a source that names the right class about as often as our model still gets a gap of this size. So a contradiction lowers the odds that another paper confirms a report; nothing here shows that the report is false. No person has checked how the reports were sorted into classes.

<p align="center"><img src="results_tanik/figures/papers.png" width="760" alt="Left: phases that 260 papers name for the alloy AlCoCrFeNi, of 100: 14 only fcc, 33 only bcc, 29 fcc and bcc, 24 a further phase. Right: reports in five groups by the share that the model gives to their phases. Another paper confirms 27, 56, 77, 83 and 93 of 100."></p>

1. **Everything about one alloy.** How many papers report it and what they name, what the 25 most similar alloys say, and the class shares of a model that is grown on the spot without this alloy. The table holds 5,983 alloys and 11,480 reports, made from public collections.
2. **Your list in the order of doubt.** Give a table of alloys and reported phases, and get the reports with the least support on top: these you would read again or measure again first.

**Older work.** That papers disagree on the phases of an alloy is known, and such alloys are usually removed, for example by K. Lee and others in 2022 ([doi 10.1038/s41524-022-00704-y](https://doi.org/10.1038/s41524-022-00704-y)). Judging a prediction by repeated measurements is an old idea, too: S. Kirklin and others compared computed formation energies with the scatter between experiments in 2015 ([doi 10.1038/npjcompumats.2015.10](https://doi.org/10.1038/npjcompumats.2015.10)), and J. Park and others took repeated reports on porous crystals as a measure of their reproducibility in 2017 ([doi 10.1021/acs.chemmater.7b04287](https://doi.org/10.1021/acs.chemmater.7b04287)). We put a model beside a second paper on the same alloys, and count how often a third one confirms the reports that the model contradicts.

## Installation and quick start

```bash
# Python 3.10 or newer; needs numpy and scikit-learn
pip install git+https://github.com/ilkimaydar/Tanik
python -m tanik.selftest  # some ten seconds
```

```python
from tanik import ask, repeat_first

# one alloy, in atomic parts, and the phases that a paper reports
print(ask("Al0.5CoCrFeNi", "FCC + BCC"))

# several reports: the least supported first
reports = [("CoCrFeNi", "FCC"), ("AlCoCrFeNi", "FCC"), ("TiZrHfNbTa", "BCC"), ("CoCrFeNiMo0.5", "FCC + sigma")]
for r in repeat_first(reports):
    print(f"{100 * r.share:3.0f} %  {r.alloy}: {r.reported} (the model expects {r.expected})")
```

prints

```text
Al11.1Co22.2Cr22.2Fe22.2Ni22.2
  papers in the table: 56 (59 % fcc and bcc, 21 % a further phase, 18 % only fcc, 2 % only bcc)
  25 most similar alloys: 67 % fcc and bcc, 24 % only fcc, 6 % a further phase, 3 % only bcc
  model that has not seen this alloy: 75 % fcc and bcc, 13 % only fcc, 8 % a further phase, 4 % only bcc
  reported: fcc and bcc; the model gives it 75 %. Of 100 reports with so much support, another paper confirmed 81.
 13 %  Al20.0Co20.0Cr20.0Fe20.0Ni20.0: only fcc (the model expects fcc and bcc)
 68 %  Co22.2Cr22.2Fe22.2Mo11.1Ni22.2: a further phase (the model expects a further phase)
 85 %  Hf20.0Nb20.0Ta20.0Ti20.0Zr20.0: only bcc (the model expects only bcc)
 88 %  Co25.0Cr25.0Fe25.0Ni25.0: only fcc (the model expects only fcc)
```

Four classes are told apart: only fcc (its ordered form L1<sub>2</sub> counts as fcc), only bcc (with B2), fcc and bcc, and a further phase (anything else, beside them or alone: hexagonal, sigma, Laves, carbides, glass).

### With your own table

Two columns are enough. Phases may stand there as papers write them.

```text
alloy,phases
Al0.5CoCrFeNi,FCC + BCC
Fe50Mn30Co10Cr10,FCC + HCP
```

```bash
python -m tanik reports.csv                      # the least supported reports first
python -m tanik AlCoCrFeNi "BCC + B2"            # one alloy
```

In Python, `similar(formula)` gives the 25 nearest alloys with their papers and weights, and `foretell` the class shares of the model for many alloys at once. A formula that leaves an amount open, or percent by weight, is refused.

## What we measured

Four public collections of reports on alloys of three or more elements: 6,145 alloys from 5,082 papers. 745 of them were reported by papers without a common author. Half of these alloys stayed closed until the method was fixed; this half decides.

**Which reports are confirmed?** Only reports that two collections recorded alike are judged, by other papers on the same alloy; the model has seen neither the alloy nor any paper on it, and the gap compares reports of the same class:

| | the model contradicts | the model supports | gap, 95 percent interval |
|---|---|---|---|
| half that decides | 34 of 100 confirmed | 76 of 100 | 43 [23, 62] |
| the same with another form of one collection | 50 | 75 | 18 [-5, 41] |
| all alloys | 39 | 79 | 36 [24, 48] |
| the same with another form of one collection | 45 | 77 | 25 [12, 37] |

One collection exists as raw answers of a language model, which we took, and as a table that its makers derived from them ("another form"). With the table the gap is smaller, and on the half that decides zero is not excluded. A published rule was then level with the model there. On the 74 alloys of this half for which both forms have a report to judge, the two lie closer together, at 25 [3, 47] and 19 [-4, 42] (looked at afterwards).

**How large is such a gap?** We looked at this afterwards, too. A second paper takes the place of the model, and a third one judges. This needs three papers without a common author, so only 490 reports on 140 alloys can be used:

| all alloys, reports that a third paper can judge | contradicted: confirmed | supported: confirmed | gap, 95 percent interval |
|---|---|---|---|
| another paper as the source | 48 of 100 | 75 of 100 | 20 [6, 33] |
| the model, on the same reports | 49 | 72 | 16 [3, 30] |

The model minus the paper is -3 [-21, 15]: a second paper shows no clearly larger gap. Both gaps are smaller than those above. On alloys with many papers the gap is smaller anyway, and here every alloy has at least three.

**Would it have worked in advance?** We looked at this afterwards. If the model learns from papers up to the year of the report and only later papers judge, the gap is 25 [2, 49] on the half that decides and 26 [13, 39] on all alloys; with the other form 9 [-12, 30] and 20 [5, 34]. The settings of the forest were still chosen with papers of all years, only one seed of the model was tried, and on the half that decides the interval barely clears zero.

**Who foretells the next report best?** Right of 100, mean over all 745 alloys:

| boosted trees | support vectors | small network | our forest | another paper | nearest alloys | published rule (Ω, size) |
|---|---|---|---|---|---|---|
| 68.0 | 66.8 | 66.7 | 65.6 | 64.8 | 63.4 | 52.5 |

Our main test asked whether the forest stays at most five points behind another paper. **It stayed open:** on the half that decides, the forest was 2.3 points better than another paper taken as it comes [-3.2, 7.8], but 5.4 points worse than a paper read with more care [-12.1, 1.3]. On all alloys the model is clearly behind such a paper, by 5.8 points. All tables: [`results_tanik/tables/tables.md`](results_tanik/tables/tables.md).

**Is there a further phase, yes or no?** This narrower question was looked at afterwards, on all alloys. Whoever always says no is right in 66 of 100 cases, the published rule on Ω and size in 68, the model in 71, another paper in 72. Beside another paper the model stands level (0 [-4, 3] points), beside one that had been read with more care 3 points lower (-3 [-8, 1]), and zero lies inside both intervals. For the lattice alone it is 5 points ahead of another paper [2, 7] and 1 point behind the more careful one [-4, 2]. Both results depend on how misreadings are taken out, so we do not conclude who knows these parts better. Some of the stored files still hold an older counting of the first question; [`study/results/OLDER_COUNTING.md`](study/results/OLDER_COUNTING.md) names them.

**The model of this package** is the same forest. The experiments also hid every paper on the alloy; the package holds counts and no papers, so it cannot. On our 745 alloys it names the class of the experiments in 88 of 100 cases, and of its five groups of reports 26, 60, 79, 81 and 90 of 100 were confirmed, counted on reports that two collections recorded alike. These are the numbers that `ask` prints.

## Looked at afterwards: every source, and accuracy alone

These analyses were added on 1 January 2027, after both halves had been opened. Their plans were written before their numbers were computed ([sources and checks](study/plans/PLAN_SOURCES_AND_CHECKS.md), [accuracy alone](study/plans/PLAN_ACCURACY_ALONE.md); the second was not blind: gaps of all sources were already known). No model was fitted again; most of them use only the stored rows.

* **Other sources.** On the raw answers, each trained family of models has a gap whose interval lies above zero: 30 to 46 points on the half that decides, 28 to 38 on all alloys. No published rule that we ran, nor the rule with fitted limits, has one on the half that decides (-3 to 15); on all alloys one of them does.
* **Accuracy alone.** We simulated alloys on which every report is an independent draw from the class shares of its alloy, and sources that have a given accuracy and nothing else. No gap of any source lies above the central 95 percent of the simulated ones. Neither way of drawing the shares matches how often two real reports agree (the plan counts this as a fault of fit):

| the model's gap, points | half that decides | all alloys |
|---|---|---|
| observed | 43 | 36 |
| simulated, fitted shares (the way the plan made decisive) | 50 [37, 63] | 49 [41, 57] |
| simulated, observed shares, errors anywhere | 42 [26, 57] | 36 [26, 45] |
| simulated, observed shares, errors on mixed alloys | 40 [26, 54] | 34 [25, 43] |

  With fitted shares no simulated source can be as often right as the model, and on all alloys the observed gap lies below the simulated range.
* **Classes and thresholds.** Dropping any one of the four classes still leaves the interval above zero. The same holds if a report counts as contradicted only when the model gives its class a share below 0.2 to 0.5 (at 0.1 a single entry of the half that decides is flagged).
* **Checks of the inference.** None of 20,000 reshufflings of the model's calls among alloys reaches the observed gap (this shows that the calls carry information about the alloys, not more). Leaving out one of the 20 groups of alloys gives 37 to 48 points on the half that decides, drawing alloys again 21 to 63. The main test would have needed a margin of 12.1 points in place of 5.
* **The two forms of one collection** give the same class on 93 percent of the pairs of a paper and an alloy that both hold. Only 12 such pairs are also held by the collection read by people, too few to say which form is nearer.

Run inside [`study/`](study), after `pip install numpy scipy scikit-learn pandas` (here: Python 3.13, numpy 2.5, scipy 1.18, scikit-learn 1.9, pandas 3.0). On 2 processors the first five programs of the table took under a minute together, download included, and the three of the simulation about a minute and a half. Create the output folder `new/` first (`mkdir -p new`); the stored results are in `results/sources_and_checks/` and `results/accuracy_alone/`.

| program (in `study/added_later/`) | computes | command | needs |
|---|---|---|---|
| `rows_analyses.py` | gap and lead of every source, classes, thresholds, checks of the inference, margin | `python added_later/rows_analyses.py . new` | stored rows |
| `class_intervals.py` | the interval of the gap within each class | `python added_later/class_intervals.py . new` | stored rows |
| `second_count.py` | the gaps once more, by a second program (point values, no intervals); reads the tables in the folder given and writes `second_count.csv` there | `python added_later/second_count.py . results/sources_and_checks` | Python only |
| `reading.py` | agreement of the two forms of collection B and of collection M | `python added_later/reading.py . data new` | `data/` with B, B_table and M, fetched from GitHub by `second_paper/sources.py` (65 MB) |
| `borg/rules_on_borg.py` | which published rule is right most often on collection M, on which the method was tried (55 percent, Omega and size) | `python added_later/borg/rules_on_borg.py data/M.csv data/elements.whl new/rules_on_borg.csv` | `pandas`; M and the wheel of matminer 0.10.1, both fetched by `sources.py` |
| `null_world.py` | the simulation, all sources | `python added_later/null_world.py . new` | stored rows |
| `second_count_null_v2.py` | the model's simulated gaps again, 2,000 worlds, PASS or FAIL | `python added_later/second_count_null_v2.py . results/accuracy_alone new` | stored rows, `null_by_source.csv` |
| `other_count_null.py` | a separate simulation of the same question, 500 worlds | `python added_later/other_count_null.py .` | stored rows |

The files are fetched with `python -c "from second_paper import sources as s; [s.fetch(n) for n in ('M', 'B', 'B_table', 'elements')]"`.

**What cannot be computed from public files here.** The predictions of the study for single alloys are not stored ([what is stored, and what is not](study/README.md#what-is-stored-and-what-is-not)), so no analysis of this section fits a model again: no further seed of the model was tried, and the gap on all reports, not only those that two collections recorded alike, has not been counted. A person has not read the papers behind the contradicted reports.

## Where it does not help

* **Accuracy alone can explain the gap.** The simulations above give gaps of the observed size without a single wrong report. A contradiction lowers the odds of confirmation and is no proof of an error.
* **The sorting into classes was not checked by a person.** The programs that sort the reports into classes were written and checked by an AI system, and no person repeated the check. So we claim the gap for these data only.
* **A contradiction does not say that a paper is wrong.** One contradicted report in three is confirmed. When the model and a paper differ, a third paper sides with the paper in 42 and with the model in 44 of 100 cases. Cooling rate, annealing and powder routes can matter for phases, too, but explain only a part of the conflicts, and the model does not know them: if both samples were made from powder, papers disagree in 51 of 100 cases, if both were cast, in 29. It may be that samples made from powder differ more from one another, or that their phases are more easily missed. Read the paper first.
* **The evidence is thin.** On the half that decides, 45 contradicted reports on 27 alloys carry the result.
* **Much of the table was read by machines.** Two of the four collections were made by language models. We took out their misreadings on average, not alloy by alloy. A count for a single alloy can be off; open the papers before you rely on it.
* **Similar alloys alone may not be enough.** Their vote had almost the same gap with papers of all years. With papers up to the year of the report it had none that can be told from zero.
* **Only the composition counts here**, rounded to a tenth of a percent, and only four classes. Volume shares, lattice constants and temperatures are not in the table.
* **Far from known alloys** the answer is a guess. `ask` says so if no alloy of the table is much like yours.

## Notebooks for Google Colab

[`Tanik_Quickstart.ipynb`](Tanik_Quickstart.ipynb) asks about a few well-known alloys and sorts a small list, in two minutes. [`Tanik_Benchmarks.ipynb`](Tanik_Benchmarks.ipynb) counts 1,438 numbers of our experiments again from the stored rows, one line each, PASS or FAIL; with `MODE = "FULL"` it downloads the collections and repeats the chain from the raw files (about an hour on two processors). No sign-in to any service is needed.

## Repeating the experiments

| part | machine | time |
|---|---|---|
| package, verification, tables, figure | any computer with Python | three minutes |
| the runs of the study | Google Colab without a graphics processor | an hour together |

```bash
git clone https://github.com/ilkimaydar/Tanik && cd Tanik
pip install ".[dev]"
python verify_tanik_theory.py         # the statements behind the numbers, on made-up papers
python verify_tanik_harness.py        # tests, all numbers again from the stored rows, tables, figure
python run_tanik_benchmarks.py --list # the runs with their commands and minutes
```

## What is where

* [`tanik/`](tanik): the package. `core.py` (questions and answers), `alloys.py`, `phases.py`, `predictors.py` (reading of formulas and phases, descriptors, distances, forest; the files of the experiments), `alloys.csv` (papers and classes of each alloy), `elements.json`, `bands.json`, `__main__.py` (command line), `selftest.py`.
* [`study/`](study): programs, plans and results of the experiments; start with [`study/README.md`](study/README.md). [`study/DATA_SOURCES.md`](study/DATA_SOURCES.md) names the collections and their licences.
* [`results_tanik/`](results_tanik): tables, figure, list of the runs. The later results above are in `study/results/`.
* [`tests/`](tests): every part of the package against plain loops.
* [`project.json`](project.json) with name, author, version and addresses; [`sync_metadata.py`](sync_metadata.py) writes them into all other files.

## Questions and faults

Open an issue at https://github.com/ilkimaydar/Tanik/issues with the command, its output and the versions of Python, numpy and scikit-learn, or write to ilkim.aydar@udc.edu. If a count of the table looks wrong for your alloy, tell us the alloy and what you know about it.

## Citation

<!-- project: citation -->
```bibtex
@software{aydar2026tanik,
  author = {Aydar, Ilkim},
  title = {Tanik: what papers name as the phases of an alloy, what similar alloys say, and which reports to check first},
  year = {2026},
  version = {0.1.0},
  url = {https://github.com/ilkimaydar/Tanik},
  note = {a manuscript that describes the method is in preparation}
}
```
<!-- end -->

## Licence

Programs: [MIT](LICENSE). Texts, plans, figure and results: [CC BY 4.0](LICENSE-TEXTS.md). The counts were made from collections by S. Liu, V. Chizhevskiy, R. Machaka and C. K. H. Borg, each with others, all under CC BY 4.0; the tables of the elements come from matminer. See [`THIRD_PARTY.md`](THIRD_PARTY.md), and name these sources if you use the counts.

## How it was made

Claude (Anthropic), a generative artificial intelligence system, wrote and ran the programs under the direction of the authors, who take full responsibility for the content.
