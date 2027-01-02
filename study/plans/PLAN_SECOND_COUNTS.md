# Second counts of the simulation

*This is a cleaned copy of the plan written before the runs (1 January 2027). Names of folders and files are those of this repository, and remarks that belong to a manuscript are left out or reworded. Analyses, measures and criteria are unchanged.*

Written 2027-01-01T21:52:56Z, before either program below had run.

Programs: (a) a separate simulation written in a review session (`added_later/other_count_null.py`; 500 worlds, model only for the drawn worlds, expected gaps without worlds for 13 sources); (b) the second program of `PLAN_ACCURACY_ALONE.md` (`added_later/second_count_null_v2.py`, see the addendum; 2,000 worlds, model). Both read the stored rows of the study. No model is fitted, no criterion changes.

Agreement, as fixed in the addendum of `PLAN_ACCURACY_ALONE.md`: observed gap and accuracy match to 0.01; every null mean and limit of the model lies within 1.5 points (test half) and 1.0 points (all alloys) of `results/accuracy_alone/null_by_source.csv`. Program (a) draws only 500 worlds, so its limits carry more random error than (b); the same tolerances are applied and any value outside them is reported. The result is reported either way.

## Addendum, written 2027-01-01T22:01:39Z, after the first run
The first form of program (b) failed the check of the observed gap (43.25 against 42.58 on the test half, 36.20 against 35.72 on all alloys): it multiplied the column `confirmed` of `judged.csv` by the weight, although the column already holds the weighted sum (`recount_from_alloys.py`). Its simulated means and limits do not use that column and passed. The line is repaired in `second_count_null_v2.py`; the simulation, the seed and the tolerances are unchanged. The first form and its output are not copied here.
