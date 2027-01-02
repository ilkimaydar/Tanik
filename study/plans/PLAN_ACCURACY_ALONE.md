# How much of the gap follows from the accuracy of the source alone?

*This is a cleaned copy of the plan written before the runs (1 January 2027). Names of folders and files are those of this repository, and remarks that belong to a manuscript are left out or reworded. Analyses, measures and criteria are unchanged.*

Written 2027-01-01T18:11:55Z, before any number below was computed. Everything here is exploratory: both halves have long been open, and the four tests do not change. All of it is reported whatever it is.

## Known before this plan
Gaps of all 15 sources on the test half and on all alloys, and the share of other papers that name each source's class over all alloys with independent papers (analyses of 1 January, `results/sources_and_checks/`). A check made before by a review session (an AI system) on 20,000 invented alloys: gaps of 0, 13, 30 and 47 points at 25, 37, 55 and 67 percent right. So this analysis is not blind.

## Data
Stored rows of the study (`results/rows/` of this repository, commit 601200020c9b880fdb984383175293ca449741dc): `sides.csv` (for each alloy the number of reports n and their mean class shares after the repair of misreadings), `judged.csv` (judged reports per alloy and class), `named.csv` (the class each source names); `bonds.csv` is not used.

## Accuracy
Accuracy of a source = mean over the judged alloys of the share, among the reports on the alloy, of the class that the source names (the study's "right", restricted to the alloys that carry the gap).

## Null world (no report is wrong or special)
1. Each alloy has true class shares p. A Dirichlet distribution is fitted to the report counts (n times shares, shares cut to the simplex) of all 745 alloys by maximum likelihood of the Dirichlet-multinomial. p of a judged alloy is drawn from its posterior.
2. Its n reports are independent draws from p. The number of judged reports is max(1, round(n x 612/4408)) on all alloys, and the same ratio formed from the test half for the test half; they are taken at random from the n. A judged report is confirmed by the share of the other n-1 reports of its class. Each alloy weighs one. Estimator of the gap: that of the study, with its class weights.
3. A source that has its accuracy and nothing else, in two forms, because errors can fall in different places:
   M (errors anywhere): with probability lambda the class with the largest p, else a class drawn from the source's own frequencies of calls on the judged alloys.
   H (errors on mixed alloys): a class drawn with chance proportional to p to the power beta.
   lambda or beta is set so that the expected accuracy equals the source's accuracy. A form that cannot reach it is reported as such.
4. 5,000 worlds for each set (test half, all alloys), seed 20270101, the same worlds for all sources and forms.
5. Sensitivity: the same with p equal to the observed shares (no fitted distribution, no posterior draw).

## Check of the world
Share of cases in which two reports on an alloy name the same class, in the world and in the rows (the "another paper" column of `sides.csv`, all 745 alloys). A difference above 3 points is reported as a fault of fit.

## What is reported
For each of the 15 sources: accuracy, observed gap, mean and central 95 percent of the null gaps for M and H, and whether the observed gap lies below, inside or above. Across sources: rank correlation of accuracy and gap.

## Criteria, fixed now, for the model
(1) "The gap needs nothing beyond the source's accuracy" is said if the observed gap is not above the 97.5th percentile of the null gaps under M and under H (fitted world), on the test half and on all alloys.
(2) "The gap is larger than the accuracy alone gives" is said only if it lies above the 97.5th percentile under M and H, in the fitted world and with observed shares, on both sets.
(3) Otherwise we say that the answer depends on where the errors are placed, and claim only what holds under both forms.

## Not done
No model is fitted again. No verdict that uses the report itself is built: the stored rows carry no feature of a single report.

## Addendum, written 2027-01-01T19:55:32Z, before the second count was run
A second program, written from this plan alone and not from `added_later/null_world.py`, counts again for the model: the observed gap, the accuracy, and the mean and the central 95 percent of the null gaps under M and H in both worlds, with 2,000 worlds and another seed. It agrees if observed gap and accuracy match to 0.01 and every null mean and limit lies within 1.5 points (test half) and 1.0 points (all alloys) of the first program. The result is reported either way.

What came of it: [`PLAN_SECOND_COUNTS.md`](PLAN_SECOND_COUNTS.md).
