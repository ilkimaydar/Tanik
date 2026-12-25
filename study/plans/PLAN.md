# Plan of the four tests
Version 2, 25 December 2026. When it was written, no label of the sealed collections had been seen.
**Question.** Does a phase prediction from the composition foretell what a paper reports about an alloy as well as another, independent paper on the same alloy does, and which report should be repeated?
**What is said in every outcome.** Two papers on the same alloy name different phases in [x] of 100 cases; the lattice repeats in [y], the further phase in [z]; other papers confirm [a] of 100 reports that a model contradicts and [b] of those that it confirms. The lead of the model stands beside it, whatever the verdict.

## 1. The descriptive backbone (estimates with intervals, no verdict; each alloy has the same weight)
- **D1** How often two independent papers disagree on an alloy: four classes, lattice alone, further phase yes or no; as read and repaired; by reader, state, number of papers, equal or other parts, authors in common or not.
- **D2** What repeats: for each class of a report the share of other papers, and of predictions, that name it.
- **D3** Which reports another paper confirms; how many unconfirmed ones lie in the fifth that the model doubts most.
- **D4** What more papers buy: the commonest class of 1, 2, 3, 5, 10, 20 other papers against the next report.
- **D5** How many alloys the usual cleaning deletes for having more than one class; famous against rare alloys.

## 2. Definitions
- **Alloy:** nominal composition to 0.1 atomic percent, at least three elements, at most a third of the atoms nonmetals. **Report:** what one paper says about one alloy; its different (state, phases) lines share one vote. **Independent:** no common author (ids of OpenAlex, compared in memory, never stored); reviews and papers without known authors are left out.
- **Four classes:** only fcc family (FCC, A1, L1_2); only bcc family (BCC, A2, B2); both; anything with a further phase. **State:** cast; heat treated or worked; powder route (with additive manufacturing); films and unknown stand apart.
- **Lead:** both sides foretell the same reports from A or B. L(a) is how often another paper on alloy a names the class of the report, P(a) how often the predictor names it. The lead is the mean over alloys of P(a) - L(a), in points. The other paper is taken in three ways: any report (A or B), a well-read one (A or people), one read by people.
- **Hidden from a predictor:** the alloy, its near twins (at most 1 percent of the atoms exchanged) and every paper that reports it. **The model** is the family and setting that win the inner validation inside the training papers; nobody chooses it by hand.
- **A paper is a draw,** a model may name the commonest class, so a perfect model beats another paper. Therefore the commonest class of all other papers is printed beside it, and the range from L to 1/K + sqrt((K-1)/K (L - 1/K)) (Cover and Hart 1967). The lower mark, in no test, is the one class that is right most often on the same alloys.

## 3. Hypotheses, three outcomes each, fixed now (95 percent intervals)
| Claim | Held, then it says | Refuted | Open | Development |
|---|---|---|---|---|
| **H1, main.** The model, which knows only the composition, foretells the class of a report at most 5 points worse than another paper does (A and B together, any report) | above -5: "On alloys like these one published report tells hardly more about the next one than a prediction from the composition does." | below -5: "A prediction foretells the next report clearly worse than another paper does, by [D] points." | else: "Prediction and other paper lie [D] points apart; whether the model stays within five points is open." | -0.2 ± 9.7; forest -2.7 ± 8.8 |
| **H2, same state.** When both papers report the cast alloy, the other paper foretells better than the model, which is told the state | below 0: "Between cast alloys another paper beats the model by [D] points." | begins above -5 and does not lie below 0: "Also between cast alloys another paper is not clearly better." | else: "Between cast alloys the comparison is open." | -6.4 ± 12.1 |
| **H3, what to repeat.** A report that the model contradicts is confirmed by another paper less often than a report of the same class that the model confirms (reports read by people, or by A and B alike) | above 0: "Contradicted reports are confirmed in [a], confirmed ones in [b] of 100 cases: repeat the contradicted ones first." | not above 0 and ends below 10: "The model does not tell which report to repeat." | else: "The difference of [D] points is uncertain." | 41 (19 to 55) |
| **H4, missing column.** On alloys with both kinds of pairs, a second paper with the same state agrees more often than one with another state | above 0: "The missing column costs [D] points of agreement." | below 0: "Equal treatment does not bring papers together." | holds 0: "The price of the missing column cannot be told from zero." | 9.6 ± 15.4 |

A verdict on H1 counts only if the two stricter ways lie on the same side of -5. H2 to H4 are tested with Holm's correction; what does not survive it is open. **Why 5 points:** one report in twenty; it stood in the program of the power run before its result. H1 is then held in 72, 55 and 45 of 100 cases (three ways) if the model is exactly as good, and refuted in 73, 54 and 45 if it is ten points worse (run 217). If the trial value is true, "open" is likely; therefore Section 1 stands on its own.

## 4. Data (counts from a rehearsal with made-up phases, run 225)
| Collection, licence | Read by | Used |
|---|---|---|
| Development, M: Borg et al. 2020, CC BY 4.0 (article) | people | 1,402 lines, 555 alloys, 239 papers |
| Sealed A: Liu et al. 2026, 10.18130/V3/ABITMJ, CC BY 4.0 | language model; phase: precision 97, recall 89 percent on 37 compositions of the seven papers on which its prompt was tuned | 4,256 lines, 2,511 alloys, 1,995 papers |
| Sealed B: Chizhevskiy et al. 2026, 10.17632/j75v9bbbjz.1, raw answers, CC BY 4.0 | another language model; marks of its makers on 50 papers: 0.90 for the raw answers, 0.78 for the table, on a scale of 0 and 1 or of 0, 0.5 and 1 (the article does not say which) | 11,182 lines, 3,694 alloys, 3,939 papers |
| Sealed C: Machaka 2021, CC BY | people; built upon Gorsse, Couzinié (2018) and Ye (2016); 253 of its 603 reports also stand in M | 1,349 lines, 426 alloys, 237 papers |

A and B together: 5,424 alloys in 5,063 papers; **753 alloys with independent papers** (6,886 reports), 385 with two cast reports, 361 for H3. Read twice: 871 reports by A and B, 265 by A and people. Element tables: matminer 0.10.1. **Looked at before the seal:** the wordings of phases and treatments in alphabetical order, without counts, alloys or papers (run 221, 223, 224). Left out: 56 answers of B that only repeat the worked example of the question, calculations, guesses ("likely FCC"), phases without a structure.

## 5. Misreadings
With share h a reader names the class of the paper, otherwise a class by chance. Then z = b + (q - b)/h with b = 1/K is right on average, and agreement z·z' and right predictions z·g need no further repair. h of A follows from the reports that A and people read, h of B from those that A and B read. C and M share their parents, so their agreement says nothing about reading; h of people is set to 0.97, and the result is printed for 0.93 and 1.00. **Check:** where A and people differ, the model should side with people about twice as often as with A if the errors of A are by chance (made-up runs: 50 to 55 against 27 of 100); if it sides with A as often, the machine writes what it expects, and that is said.

## 6. Predictors, all printed
Six families with 40 random settings each (tables to learn from, weights and inputs are settings): logistic regression, support vectors, forest, boosting, a small neural network, nearest alloys under four distances (atoms exchanged, Euclid, element mover's distance, descriptors). Five published rules (Omega and size; enthalpy and size; entropy over size; packing; the window of 2011), each followed by the electron count; "the rule" is Omega and size, the best on the development table; the electron count alone; the rule with refitted limits; the commonest class. TabPFN is not run: a table of this size needs a graphics processor. The rule is right here because the electron count tells fcc from bcc, not because it finds single phases, so every result is also printed class by class.

## 7. Statistics
Unit: the alloy. Interval: mean plus or minus two standard errors; the variance adds the products of all pairs of alloys that share a paper, and the uncertainty of h. H3: the same with the influence of each alloy. On made-up collections with a known answer the intervals held it in 95 (H1), 97 (H3) and 98 (H4) of 100 cases. Check: papers drawn with replacement. **Origin of the test:** the agreement of a new source with an old one against the agreement of the old one with itself, the limit fixed before: interchangeability in medical imaging, the alternative annotator test in language processing (Calderon et al. 2025). We add misreadings and papers that report several alloys.

## 8. Seal and openings
Hash of this file and of all programs (not of the figure scripts, which compute nothing). Then: (1) the table is compiled; the lines of the first half of the alloys (by checksum, 394 repeated ones) are written openly, those of the second half (359) in a closed file. (2) Settings are chosen and predictions computed for all alloys; only scores of the inner validation are printed. (3) **First opening,** first half. Check list (run/check.py): 200 drawn lines beside the wording of the source, at least 95 of 100 read rightly in each collection; every class of every reader between 2 and 75 percent; h of A above 0.75, of B above 0.6; counts within 3 percent of run 225; a second program (run/recount.py) finds the same numbers to 0.05 points. (4) If nothing has to be changed, the second half is opened and both halves together decide. If a repair changes a number, it goes into CHANGES.md, both halves are computed anew, and **the second half alone decides.**

## 9. Runs (Colab, processors only, each below 45 minutes, parts printed; in this order)
Run 1, compile: 4 minutes, 1.5 GB, one process. Run 2, choose settings: 6 families, 40 settings, 5 blocks, 5 folds, 6,000 fits, 25 minutes, 5 processes, 7 GB. Run 3, foretell: about 750 fits, 12 minutes, 7 GB. Then here: evaluation of the first half, check list, both halves, recount, 15 minutes, 2 GB.
**Secondary, one table "what moves the lead":** the three ways; A alone, B alone, one paper read by each; no repair; h of people 0.93 and 1.00; misreadings that fall on the usual classes; the table of B in place of its raw answers; halves; without papers of M; without papers that report more than 20 alloys (copied lists); papers after 2019 or before; papers with a common author; equal and other parts; for the rule only reports younger than the rule (25 of 64 development alloys were known by 2012).

## 10. Threats
Repeated alloys are the famous ones: the claim holds for alloys like them. Later papers may copy earlier ones: this works against H1. Misreadings may follow habit, not chance: three ways, two readers, the check of Section 5. The question was found on the development table, so only the sealed collections count.

## 11. Eight changes after a review inside the project
| Change | Taken over | Where |
|---|---|---|
| 1 H1 in points, limit 5 | yes | Section 3 |
| 2 The same state as second question | yes; "refuted" also when the whole interval lies above 0 | H2 |
| 3 A paper is a draw; all other papers as first mark | yes | Section 2, D4 |
| 4 Which report to repeat | yes | H3, D3 |
| 5 Closest works, origin of the test | yes | Section 7 |
| 6 What is known about the readers | yes; the article of B was looked up | Sections 4, 5 |
| 7 Fewer hypotheses, Holm | yes | Section 3 |
| 8 Words; reports younger than the rule; copied lists | yes | Section 9 |

Dropped: near twins as further repeats (their papers would stay visible to the model), two of three published estimates of the best possible rate.
