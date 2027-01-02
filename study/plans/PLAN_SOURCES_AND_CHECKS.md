# Every source, the classes, the threshold and checks of the inference (all looked at afterwards)

*This is a cleaned copy of the plan written before the runs (1 January 2027). Names of folders and files are those of this repository, and remarks that belong to a manuscript are left out or reworded. Analyses, measures and criteria are unchanged.*

Written 2027-01-01T14:47:05Z, before any of the numbers below was computed. The four tests, their rules and the sealed programs do not change. Every analysis here was added after both halves had been opened. Everything is reported whatever it is.

## Data
1. Stored rows of the study, `results/rows/` of this repository (commit 601200020c9b880fdb984383175293ca449741dc): one line per alloy and test, alloys as running numbers. `recount_from_alloys.py` gave 1,438 of 1,438 numbers again from them before this plan was written (this checks the study's numbers; it is none of the analyses below).
2. For analysis F only, from GitHub: Vladimirchizh/hea_database (CC BY 4.0), database_of_raw_responses.csv (sha256 ecdd92734f0ca3f5dee23723ec906cc15e8b87a0e765c0eb45d73dfd60878cbb) and database_of_HEAs.csv (sha256 f310b439aebe7d801a23bda7231d89dd84d98630f06cea8cb60a1bca91bf0a22); CitrineInformatics/MPEA_dataset, MPEA_dataset.csv (sha256 c5504d93fd324d1be26cf814d0694ee9ee95578d68a0b38aba6813b939fa2c5d). The readers are the study's own (`second_paper/`), unchanged.

## Not possible here
predictions.csv and forest_by_year.csv of the study are not stored. Making them again needs the Liu and Machaka files (not on GitHub) and the author lists (OpenAlex, Crossref). So no model is fitted again here, no new seed is tried, and the gap on all reports is not counted.

## Analyses, measures, criteria
Estimator, weights and intervals are those of the study (the gap with its class weights, variance with the pairs of alloys that share a paper, uncertainty of h). Raw answers. Test half and all alloys.

A. Every source. Gap (and lead in the three ways) for every predictor in `named.csv`. All trained families were tuned with the same budget (40 settings each) by the study. Criterion: "the gap does not depend on the learner" may be said only if logistic regression, support vectors, boosting, neural network and nearest alloys each have an interval above zero on the test half AND on all alloys; otherwise we name where it holds.
B. Classes. Rates and counts per class; gap without one class at a time; without classes (difference of the two rates); with equal class weights. Criterion: "no single class carries the gap" only if every leave-one-class-out interval lies above zero on both sets.
C. The share as a threshold. Contradicted = the model's share for the reported class below tau in {0.1, 0.2, 0.3, 0.4, 0.5}, beside the rule of the study (not the largest share). Measures: share of reports flagged, confirmation of flagged and unflagged reports, gap. Also the gap for alloys where the model's largest share is above and below its median over the judged alloys. Descriptive.
D. Inference checks. (1) Permutation: the model's named class is shuffled among alloys, 20,000 times, seed 20270101; one-sided p of the observed gap. (2) Each of the 20 hidden groups left out in turn: range of the gap. (3) Alloys drawn with replacement, 5,000 times, same seed. Criterion: the direction counts as stable if p < 0.05 on the test half and no left-out group gives a gap at or below zero.
E. Main test. The smallest margin with which the plan's main test would have been passed (largest of minus the lower ends of its five lines). Arithmetic only.
F. Reading. Agreement in class (four classes) between the raw answers, the published table and Borg (read by people) on the same paper and alloy; also raw against table on all pairs of paper and alloy that both hold, and how many only one holds. Interval: papers drawn with replacement, 5,000 times, seed 20270101. Criterion: "the raw answers read closer to people than the table" only if the difference raw minus table against Borg, on the reports that all three hold, has an interval above zero; below zero counts against the plan's choice; otherwise undecided. Check first: the lines used must equal those of the study's compile step (B 10,120; table 10,353; M 1,402).

## Addendum, written 2027-01-01T15:06:10Z after A to F were computed
A to F are unchanged. Added for the table of the classes: the interval of the gap within each class, by the same estimator on the rows of that class alone (descriptive, no criterion).
