# The experiments behind Tanik: programs, plans, data sources, results

Maintained by Ilkim Aydar, University of the District of Columbia. A manuscript that describes the method is in preparation. Contact: ilkim.aydar@udc.edu

Many alloys were reported by more than one paper. How often do two of them name the same phases? Does a model that knows only the composition foretell the next report as well as another paper does? And if the model contradicts a report, is this a reason to look at it again? Tests, bars and programs were fixed before the reports were compared ([`plans/`](plans)).

## Start here
`python recount_from_alloys.py` counts 970 numbers of [`results/numbers.json`](results/numbers.json) again from the stored rows, one line each, PASS or FAIL. It takes some seconds and needs nothing but Python.

## Folders
| folder | content |
|---|---|
| [`second_paper/`](second_paper) | the programs as they ran: `sources.py` (downloads and readers of the four collections, with size and SHA-256), `alloys.py`, `phases.py`, `states.py` (formulas, phases and processing in words), `papers.py` (years and common authors), `reports.py`, `agree.py` (agreement, repair of misreadings, intervals), `predictors.py` (descriptors, distances, rules, models), `choose.py` (what a predictor may see), `third.py`, `made_up.py` |
| [`run/`](run) | the steps: `compile.py`, `choose_settings.py`, `foretell.py`, `evaluate.py`, then `third.py`, `after.py`, `famous.py` (descriptions), `recount.py`, `recount_more.py` (second programs, plain loops), and tools of the time before the tests: `look.py`, `words.py`, `check.py`, `first_half.py` |
| [`tests/`](tests) | every method against plain loops, every estimate on made-up collections with a known answer, and the whole chain from raw files to the four tests |
| [`plans/`](plans) | the plan, every change with its time and reason, the checksums |
| [`predictions/`](predictions) | settings and inner scores of the models. The predictions themselves are not here: see below |
| [`results/`](results) | `second_half/` (decides), `first_half/`, `all_alloys/`, the two folders `table_of_B*` (the published table of collection B in place of its raw answers), `later/` (the look in time), `rows/` (the stored rows for the second count), `numbers.json` |
| [`added_later/`](added_later) | programs written after the tests: the look in time with its second program, the difference between two sources, and the programs that made the rows and the tables of the package |
| `recount_from_alloys.py`, `tables_from_results.py` | the numbers again from the stored rows; the tables of the front page |

Names in the files: collection **A** is Liu and others, **B** Chizhevskiy and others, **C** Machaka, **M** Borg and others ([`DATA_SOURCES.md`](DATA_SOURCES.md)). Classes: **F** only fcc, **B** only bcc, **D** fcc and bcc, **O** a further phase. **H1** to **H4** are the four tests of the plan. "Lead" is the model minus another paper. "The model" is the family that won the inner validation; it was the forest in all five blocks of alloys. Files whose names begin with `fig` hold the numbers of drawings.

## What is stored, and what is not
* **Rows without names.** `results/rows/` holds one line for each alloy and test, enough to count every test again. The alloys stand there as running numbers, drawn at random. With the composition a line would tell which paper the model contradicts, and a contradiction is no evidence against a paper. For the same reason the list of alloys with one contradicted report, the predictions for single alloys and the compiled table are not here. The programs make them again.
* **No row of a collection**, no address of a paper and no name of an author. Authors were compared in memory; only "these two papers share an author" was kept, and not even that is here.
* **Counts for each alloy** are in [`../tanik/alloys.csv`](../tanik/alloys.csv): papers, and how often they name each class. A paper that names two classes for two states of processing gives half a vote to each.
* **What we found wrong afterwards.** The program that reads formulas (`second_paper/alloys.py`, line 67) looks for the letters "wt", percent by weight, and also finds them in MoNbWTa, where W and T begin two symbols. It refuses such formulas. So 35 of 13,165 pairs of an alloy and a paper are missing, 24 of them on alloys that at least two independent papers report. With this line repaired and the same predictions, the share of confirmed reports differs by 42.60 points between supported and contradicted ones on the half that decides, in place of 42.58, and by 35.51 on all alloys, in place of 35.72; none of the four tests changes its outcome ([`results/reader_fault.json`](results/reader_fault.json)). The programs here are those that ran, with the fault; the package reads these formulas.

## Repeating the runs
Two processors, 4 GB of memory and 100 MB of disk are enough. `compile.py` downloads the collections (67 MB) and asks OpenAlex and Crossref for years and authors; these registers close an address for the day after some thousand questions, so do not start it more often than you must.
```bash
pip install numpy scipy scikit-learn                                          # we used Python 3.13, scikit-learn 1.6.1
python run/compile.py && mv out compiled                                      # 4 minutes: the table of reports
python run/foretell.py compiled predictions/scores.json                       # 40 processor minutes: the predictions
cp out/predictions.csv predictions/
python run/evaluate.py compiled predictions/predictions.csv predictions/chosen.json new/second_half --halves 2      # 1 minute: the four tests
```
What was split and closed for us is open for you: without the key of our run the second half is written with an open one. The registers grow, so a few pairs of papers may get another year or another common author than on 25 December 2026.

**The look in time** needs three starts, because its two programs feed each other: `python added_later/later_papers.py data` writes the vote for each year and stops, `python added_later/forest_by_year.py data` grows a forest for each year (7 minutes), and the first program once more writes the tables. Here scikit-learn 1.9.1 was used, in the main run 1.6.1; that alone moved this gap from 28 to 32 points on the half that decides (`results/later/later.csv`, lines A and A').
