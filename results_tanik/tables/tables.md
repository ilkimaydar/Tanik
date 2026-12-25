# Our tables
Written by `export_tanik_tables.py` from the files in this folder.

**Reports that a source supports or contradicts, and how many of 100 another paper confirms. The gap compares reports of the same class, with 95 percent interval. The first row is the test, the others stand beside it. Collections: A Liu and others 2026, B Chizhevskiy and others 2026 (its raw answers or its published table), both read out of papers by language models; C Machaka 2021 and M Borg and others 2020, read by people** (`repeat.csv`)

| Alloys | Collection B | Source | Alloys judged | Reports | Contradicted | Confirmed if contradicted | Confirmed if supported | Gap |
|---|---|---|---|---|---|---|---|---|
| half that decides | raw answers | the model (random forest) | 107 | 261 | 45 | 33.7 | 75.9 | 42.6 [22.7, 62.5] |
|  | raw answers | vote of the nearest alloys | 107 | 261 | 50 | 38.4 | 76.2 | 36.3 [17.6, 55.1] |
|  | published table | the model (random forest) | 78 | 222 | 32 | 50.0 | 75.5 | 18.2 [-4.9, 41.3] |
|  | published table | vote of the nearest alloys | 78 | 222 | 38 | 55.9 | 75.3 | 14.2 [-6.6, 35.0] |
| all alloys | raw answers | the model (random forest) | 248 | 612 | 125 | 39.5 | 78.6 | 35.7 [23.8, 47.7] |
|  | raw answers | vote of the nearest alloys | 248 | 612 | 128 | 43.9 | 76.9 | 27.9 [15.7, 40.2] |
|  | published table | the model (random forest) | 184 | 509 | 92 | 44.9 | 76.9 | 24.9 [12.5, 37.4] |
|  | published table | vote of the nearest alloys | 184 | 509 | 97 | 48.3 | 75.9 | 18.5 [5.9, 31.0] |

**Reports in the order of the share that the model gives to their class, in fifths: confirmed by another paper, of 100. The last columns are the bands of this package, measured with its own model and with its vote of the 25 most similar alloys** (`fifths.csv`)

| Fifth | Mean share of the model, percent | Confirmed, all alloys | Confirmed, half that decides | Package: share from | to | Package: confirmed | Vote: share from | to | Vote: confirmed |
|---|---|---|---|---|---|---|---|---|---|
| 1 | 23 | 27 | 24 | 0.0 | 36.4 | 26 | 0.0 | 34.2 | 31 |
| 2 | 44 | 56 | 52 | 36.4 | 59.8 | 60 | 34.2 | 54.5 | 59 |
| 3 | 62 | 77 | 88 | 59.8 | 74.7 | 79 | 54.5 | 68.6 | 76 |
| 4 | 75 | 83 | 72 | 74.7 | 85.3 | 81 | 68.6 | 80.0 | 85 |
| 5 | 87 | 93 | 97 | 85.3 | 100.0 | 90 | 80.0 | 100.0 | 86 |

**Only papers of later years judge a report (looked at after the tests, definitions fixed before the count)** (`in_time.csv`)

| Alloys | Collection B | Source | Alloys judged | Reports | Confirmed if contradicted | Confirmed if supported | Gap |
|---|---|---|---|---|---|---|---|
| half that decides | raw answers | the model, learned from papers of all years | 88 | 232 | 42.0 | 70.4 | 27.9 [3.4, 52.4] |
|  | raw answers | the same, fitted again on another machine | 88 | 232 | 39.3 | 71.5 | 31.8 [7.1, 56.5] |
|  | raw answers | the same, judging only the reports of an alloy's first year | 88 | 91 | 41.3 | 71.1 | 29.0 [3.5, 54.5] |
|  | raw answers | vote of the nearest alloys, papers of all years | 88 | 232 | 40.5 | 73.0 | 28.9 [7.3, 50.5] |
|  | raw answers | the model, learned from papers up to the year of the report | 85 | 225 | 44.4 | 71.8 | 25.3 [2.0, 48.7] |
|  | raw answers | vote of the nearest alloys, papers up to the year of the report | 85 | 225 | 64.6 | 67.0 | -3.3 [-26.3, 19.6] |
|  | published table | the model, learned from papers of all years | 72 | 209 | 44.0 | 72.7 | 20.4 [-3.4, 44.2] |
|  | published table | the same, fitted again on another machine | 72 | 209 | 40.6 | 74.1 | 26.0 [1.1, 50.9] |
|  | published table | the same, judging only the reports of an alloy's first year | 72 | 75 | 44.0 | 73.2 | 20.7 [-3.7, 45.0] |
|  | published table | vote of the nearest alloys, papers of all years | 72 | 209 | 47.9 | 73.6 | 20.7 [-2.2, 43.5] |
|  | published table | the model, learned from papers up to the year of the report | 68 | 201 | 57.8 | 70.5 | 9.4 [-11.6, 30.4] |
|  | published table | vote of the nearest alloys, papers up to the year of the report | 68 | 201 | 64.2 | 69.6 | 4.0 [-18.2, 26.3] |
| all alloys | raw answers | the model, learned from papers of all years | 212 | 556 | 43.5 | 74.6 | 25.6 [12.0, 39.3] |
|  | raw answers | the same, fitted again on another machine | 212 | 556 | 41.9 | 75.6 | 28.5 [15.2, 41.9] |
|  | raw answers | the same, judging only the reports of an alloy's first year | 212 | 224 | 43.4 | 75.6 | 26.7 [13.4, 40.0] |
|  | raw answers | vote of the nearest alloys, papers of all years | 212 | 556 | 45.5 | 74.6 | 22.5 [8.4, 36.5] |
|  | raw answers | the model, learned from papers up to the year of the report | 206 | 545 | 43.2 | 76.2 | 25.7 [12.6, 38.8] |
|  | raw answers | vote of the nearest alloys, papers up to the year of the report | 206 | 545 | 56.8 | 73.9 | 10.6 [-0.8, 22.0] |
|  | published table | the model, learned from papers of all years | 162 | 474 | 41.5 | 74.9 | 24.4 [10.4, 38.4] |
|  | published table | the same, fitted again on another machine | 162 | 474 | 40.4 | 75.5 | 26.3 [12.3, 40.3] |
|  | published table | the same, judging only the reports of an alloy's first year | 162 | 172 | 42.0 | 76.1 | 24.6 [10.9, 38.4] |
|  | published table | vote of the nearest alloys, papers of all years | 162 | 474 | 42.8 | 75.1 | 23.6 [10.1, 37.0] |
|  | published table | the model, learned from papers up to the year of the report | 154 | 462 | 43.3 | 73.4 | 19.6 [4.9, 34.4] |
|  | published table | vote of the nearest alloys, papers up to the year of the report | 154 | 462 | 54.1 | 72.7 | 11.1 [-0.2, 22.5] |

**The gap of the model minus the gap of the vote of the nearest alloys, both from papers up to the year of the report** (`in_time_difference.csv`)

| Alloys | Collection B | Alloys judged | Reports | Difference |
|---|---|---|---|---|
| half that decides | raw answers | 85 | 225 | 28.7 [4.1, 53.2] |
| half that decides | published table | 68 | 201 | 5.4 [-19.4, 30.2] |
| all alloys | raw answers | 206 | 545 | 15.1 [1.9, 28.3] |
| all alloys | published table | 154 | 462 | 8.5 [-5.8, 22.8] |

**The gap of the model minus the gap of a simpler source (looked at after the tests)** (`differences.csv`)

| Alloys | Collection B | Simpler source | Alloys judged | Reports | Difference |
|---|---|---|---|---|---|
| half that decides | raw answers | vote of the nearest alloys | 107 | 261 | 6.2 [-10.2, 22.7] |
|  | raw answers | the published rule with the largest gap | 107 | 261 | 27.4 [-0.4, 55.1] |
|  | published table | vote of the nearest alloys | 78 | 222 | 4.0 [-8.0, 16.0] |
|  | published table | the published rule with the largest gap | 78 | 222 | -0.5 [-27.5, 26.6] |
| all alloys | raw answers | vote of the nearest alloys | 248 | 612 | 7.8 [-3.2, 18.8] |
|  | raw answers | the published rule with the largest gap | 248 | 612 | 23.6 [6.9, 40.3] |
|  | published table | vote of the nearest alloys | 184 | 509 | 6.5 [-1.8, 14.8] |
|  | published table | the published rule with the largest gap | 184 | 509 | 9.2 [-8.7, 27.1] |

**Who names the class of a report? Right of 100, mean over the alloys with independent papers (745 in all, 349 in the half that decides)** (`right.csv`)

| Source | All alloys: right | All alloys: minus another paper | Half that decides: right | Half that decides: minus another paper |
|---|---|---|---|---|
| boosted trees | 68.0 ± 4.1 | +3.1 [-0.2, +6.5] | 66.9 | +3.5 [-1.9, +8.9] |
| support vectors | 66.8 ± 4.1 | +2.0 [-1.7, +5.7] | 66.2 | +2.8 [-2.6, +8.2] |
| small neural network | 66.7 ± 3.9 | +1.9 [-1.7, +5.5] | 64.8 | +1.4 [-4.3, +7.0] |
| the model (random forest) | 65.6 ± 4.3 | +0.8 [-2.8, +4.4] | 65.7 | +2.3 [-3.2, +7.8] |
| logistic regression | 65.1 ± 4.2 | +0.3 [-3.4, +4.0] | 64.1 | +0.7 [-4.9, +6.3] |
| another paper on the same alloy | 64.8 ± 5.3 | – | 63.5 | – |
| vote of the nearest alloys | 63.4 ± 4.2 | -1.4 [-5.6, +2.7] | 63.3 | -0.2 [-6.3, +6.0] |
| rule with its limits fitted anew | 53.9 ± 4.6 | -10.9 [-15.9, -5.9] | 51.6 | -11.8 [-18.8, -4.9] |
| rule: Omega and size mismatch | 52.5 ± 5.8 | -12.4 [-18.2, -6.6] | 49.9 | -13.6 [-21.3, -5.8] |
| rule: packing angles | 51.5 ± 4.8 | -13.3 [-18.5, -8.2] | 50.8 | -12.7 [-19.9, -5.5] |
| rule: mixing enthalpy and size mismatch | 50.8 ± 5.5 | -14.0 [-19.7, -8.3] | 48.2 | -15.3 [-23.2, -7.4] |
| number of valence electrons alone | 46.9 ± 6.2 | -17.9 [-24.4, -11.4] | 44.8 | -18.7 [-27.1, -10.2] |
| rule: window of 2011 | 46.4 ± 5.2 | -18.5 [-24.6, -12.3] | 44.4 | -19.1 [-27.1, -11.1] |
| rule: entropy over squared mismatch | 44.6 ± 4.5 | -20.2 [-26.3, -14.1] | 44.4 | -19.1 [-26.9, -11.3] |
| the commonest class of the table | 33.8 ± 4.8 | -31.0 [-38.4, -23.6] | 36.6 | -26.9 [-35.6, -18.2] |

**The model minus another paper, by the kind of the other paper, in points** (`lead.csv`)

| The other paper is | Half that decides | Alloys | Other half | All alloys | Alloys |
|---|---|---|---|---|---|
| any other paper | +2.3 [-3.2, +7.8] | 349 | -0.4 [-5.1, +4.3] | +0.8 [-2.8, +4.4] | 745 |
| a paper that people or the more careful collection read | -5.4 [-12.1, +1.3] | 245 | -6.0 [-12.0, +0.0] | -5.8 [-10.2, -1.3] | 530 |
| a paper that people read | +3.3 [-4.8, +11.4] | 130 | -11.9 [-20.8, -3.1] | -4.7 [-10.9, +1.5] | 276 |
| any, if all misreadings were made in collection B | -0.6 [-7.3, +6.2] | 349 | -2.7 [-8.2, +2.7] | -1.9 [-6.3, +2.5] | 745 |
| any, if all misreadings were made in collection A | +3.9 [-0.9, +8.8] | 349 | +1.2 [-3.0, +5.5] | +2.4 [-0.8, +5.6] | 745 |
| any, both alloys cast, and the model is told so | +3.0 [-4.2, +10.1] | 194 | +0.7 [-5.4, +6.7] | +1.8 [-3.3, +6.9] | 392 |

**The four tests of the plan, decided on the second half of the alloys** (`tests.csv`)

| Question | Measured, in points | Yes if the interval lies | No if it lies | Result | Alloys | Answer |
|---|---|---|---|---|---|---|
| Does the model foretell the next report at most five points worse than another paper does? | model minus paper | above -5 | below -5 | +2.3 [-3.2, +7.8] | 349 | stayed open |
| Between cast alloys: does another paper foretell clearly better than the model? | model minus paper | below 0 | from -5 on, and not below 0 | +3.0 [-4.2, +10.1] | 194 | no |
| Are reports that the model contradicts confirmed less often than others of the same class? | supported minus contradicted | above 0 | below 10, and not above 0 | +42.6 [+22.7, +62.5] | 107 | yes |
| Do two papers agree more often if both alloys were processed alike? | same minus other processing | above 0 | below 0 | +4.3 [-4.7, +13.3] | 132 | stayed open |

**Two independent papers on one alloy name different classes in so many of 100 cases (repaired: misreadings of the collections taken out on average)** (`disagreement.csv`)

| Pairs of papers | Alloys | Four classes, as read | Four classes, repaired | Lattice alone | A further phase or none |
|---|---|---|---|---|---|
| all repeated alloys | 745 | 44.3 | 35.2 ± 5.6 | 24.7 ± 5.1 | 24.1 ± 4.8 |
| both read by collection A | 182 | 30.0 | 16.6 ± 8.4 | 8.4 ± 5.3 | 10.0 ± 8.4 |
| both read by collection B | 594 | 47.5 | 39.4 ± 6.2 | 27.0 ± 5.7 | 28.7 ± 5.2 |
| one read by A, one by B | 453 | 39.5 | 28.9 ± 6.7 | 19.4 ± 5.5 | 16.8 ± 6.1 |
| both read by people (C, M) | 70 | 34.1 | 24.3 ± 16.3 | 13.5 ± 10.4 | 13.9 ± 15.7 |
| both cast | 392 | 39.4 | 28.9 ± 8.8 | 21.8 ± 7.2 | 17.4 ± 7.0 |
| both annealed or worked | 135 | 37.2 | 26.0 ± 9.6 | 10.7 ± 7.1 | 24.4 ± 9.5 |
| both powder routes | 146 | 56.5 | 51.0 ± 10.4 | 35.3 ± 9.9 | 36.1 ± 10.3 |
| two papers | 310 | 46.8 | 38.4 ± 7.9 | 27.8 ± 6.9 | 25.6 ± 7.4 |
| three to five papers | 272 | 41.3 | 31.3 ± 6.5 | 21.5 ± 5.7 | 23.9 ± 6.3 |
| six to twenty papers | 120 | 43.9 | 34.7 ± 8.8 | 23.1 ± 6.8 | 21.6 ± 7.0 |
| more than twenty papers | 43 | 46.5 | 38.1 ± 11.6 | 26.5 ± 11.7 | 21.7 ± 8.4 |
| equal parts | 285 | 46.5 | 38.0 ± 8.8 | 28.2 ± 8.3 | 31.0 ± 7.6 |
| other parts | 460 | 43.0 | 33.4 ± 6.5 | 22.5 ± 5.7 | 19.9 ± 5.6 |
| papers with an author in common (left out everywhere else) | 568 | 30.1 | 16.7 ± 5.9 | 9.0 ± 4.0 | 14.2 ± 5.3 |
| reports after 2019 | 625 | 46.1 | 37.5 ± 5.8 | 27.5 ± 5.5 | 26.0 ± 5.0 |
| reports up to 2019 | 98 | 33.4 | 21.0 ± 14.6 | 13.8 ± 10.9 | 12.4 ± 11.8 |

**The same by the processing of the two alloys** (`processing.csv`)

| One paper | The other | Alloys | Differ, of 100 |
|---|---|---|---|
| cast | cast | 392 | 28.9 ± 8.8 |
| annealed or worked | annealed or worked | 135 | 26.0 ± 9.6 |
| powder route, additive manufacturing | powder route, additive manufacturing | 146 | 51.0 ± 10.4 |
| cast | annealed or worked | 265 | 29.1 ± 8.3 |
| cast | powder route, additive manufacturing | 258 | 45.2 ± 7.5 |
| annealed or worked | powder route, additive manufacturing | 145 | 47.5 ± 9.6 |

**What more papers buy: the commonest class of so many other papers names the class of the next report (of 100, as read)** (`several.csv`)

| Other papers | Alloys | Their commonest class is right | One of them alone, on the same alloys |
|---|---|---|---|
| 1 | 745 | 60.1 | 60.0 |
| 2 | 435 | 62.3 | 61.9 |
| 3 | 279 | 63.0 | 58.8 |
| 5 | 162 | 67.3 | 59.0 |
| 10 | 88 | 68.5 | 56.8 |
| 20 | 43 | 69.8 | 57.5 |

**One paper and the model name a class each: what does a third paper say? (of 100)** (`third.csv`)

| The one paper is | Paper and model name the same | Same: the third confirms it | Different: the third sides with the paper | Different: with the model | Alloys |
|---|---|---|---|---|---|
| any paper | 65.5 | 76.9 | 42.0 | 44.2 | 745 |
| a paper that people or the more careful collection read | 73.3 | 77.3 | 55.3 | 33.7 | 530 |
| a paper that people read | 75.7 | 67.9 | 53.1 | 33.8 | 276 |
| any paper, both alloys cast | 72.8 | 82.5 | 40.6 | 47.2 | 392 |

**Right of 100 by the number of papers on the alloy** (`papers.csv`)

| Papers on the alloy | Alloys | The model | Nearest alloys | Rule on Omega and size |
|---|---|---|---|---|
| one | 4,579 | 72.2 ± 2.5 | 66.5 | 54.1 |
| two | 552 | 69.2 ± 4.1 | 64.4 | 52.4 |
| three to five | 323 | 65.4 ± 4.7 | 63.3 | 52.9 |
| six or more | 167 | 64.3 ± 9.6 | 65.9 | 54.5 |

**Which source tells the reports that other papers confirm? All alloys** (`gap_by_source.csv`)

| Source | Gap | Confirmed if supported | Confirmed if contradicted | Contradicted reports, of 100 |
|---|---|---|---|---|
| the model (random forest) | 35.7 ± 12.0 | 78.6 | 39.5 | 29 |
| logistic regression | 33.2 ± 12.7 | 79.0 | 40.9 | 31 |
| support vectors | 31.5 ± 11.6 | 78.2 | 41.9 | 30 |
| boosted trees | 38.0 ± 12.4 | 78.8 | 33.8 | 26 |
| small neural network | 34.0 ± 12.2 | 78.0 | 38.3 | 27 |
| vote of the nearest alloys | 27.9 ± 12.3 | 76.9 | 43.9 | 29 |
| rule with its limits fitted anew | 3.0 ± 12.9 | 75.3 | 58.0 | 46 |
| rule: Omega and size mismatch | 12.1 ± 14.7 | 76.6 | 57.2 | 48 |
| rule: mixing enthalpy and size mismatch | 11.0 ± 11.5 | 78.3 | 57.9 | 54 |
| rule: entropy over squared mismatch | 17.2 ± 10.2 | 76.7 | 59.2 | 54 |
| rule: packing angles | 12.0 ± 13.4 | 74.9 | 58.5 | 46 |
| rule: window of 2011 | 6.1 ± 12.4 | 74.0 | 61.6 | 54 |
| number of valence electrons alone | 12.8 ± 15.7 | 77.3 | 57.6 | 51 |

**The gap of the model if readers, papers and alloys are chosen otherwise (looked at after the tests)** (`gap_otherwise.csv`)

| Alloys | Variant | Gap | Confirmed if supported | Confirmed if contradicted | Alloys judged | Reports |
|---|---|---|---|---|---|---|
| half that decides | as in the main table | 42.6 [22.7, 62.5] | 75.9 | 33.7 | 107 | 261 |
|  | judged by papers that people or collection A read | 55.4 [8.7, 102.2] | 96.3 | 37.7 | 52 | 204 |
|  | judged by papers that people read | 69.6 [40.5, 98.7] | 92.4 | 20.0 | 33 | 170 |
|  | no repair of misreadings | 36.6 [19.5, 53.7] | 68.8 | 32.5 | 107 | 261 |
|  | all misreadings made in collection B | 47.4 [24.5, 70.2] | 81.3 | 35.0 | 107 | 261 |
|  | all misreadings made in collection A | 38.8 [21.2, 56.4] | 71.8 | 32.6 | 107 | 261 |
|  | both alloys cast, and the model is told so | 38.7 [6.9, 70.5] | 73.2 | 36.4 | 57 | 95 |
|  | without papers of the table on which we tried the method | 37.2 [15.0, 59.3] | 77.8 | 39.7 | 96 | 227 |
|  | papers after 2019 alone | 38.5 [14.1, 62.9] | 77.9 | 40.2 | 83 | 193 |
|  | alloys with two to five papers | 47.6 [23.4, 71.9] | 73.2 | 29.7 | 68 | 76 |
|  | alloys with six or more papers | 22.0 [-8.6, 52.7] | 80.0 | 48.6 | 39 | 185 |
|  | equal parts | 36.3 [-0.8, 73.5] | 77.6 | 32.9 | 36 | 156 |
|  | other parts | 45.0 [23.0, 67.1] | 75.0 | 34.0 | 71 | 105 |
| all alloys | as in the main table | 35.7 [23.8, 47.7] | 78.6 | 39.5 | 248 | 612 |
|  | judged by papers that people or collection A read | 38.4 [20.6, 56.2] | 89.0 | 48.2 | 132 | 492 |
|  | judged by papers that people read | 46.7 [24.0, 69.3] | 89.1 | 29.5 | 79 | 391 |
|  | no repair of misreadings | 31.4 [20.9, 41.8] | 72.1 | 37.7 | 248 | 612 |
|  | all misreadings made in collection B | 38.7 [25.4, 52.0] | 83.1 | 40.9 | 248 | 612 |
|  | all misreadings made in collection A | 33.3 [22.4, 44.2] | 75.0 | 38.3 | 248 | 612 |
|  | both alloys cast, and the model is told so | 40.2 [15.5, 64.9] | 77.2 | 36.4 | 115 | 200 |
|  | without papers of the table on which we tried the method | 39.2 [26.4, 52.0] | 81.8 | 39.7 | 206 | 523 |
|  | papers after 2019 alone | 34.5 [20.7, 48.2] | 79.8 | 42.9 | 178 | 445 |
|  | alloys with two to five papers | 42.0 [25.8, 58.3] | 80.5 | 34.8 | 145 | 164 |
|  | alloys with six or more papers | 23.4 [9.1, 37.6] | 76.3 | 47.8 | 103 | 448 |
|  | equal parts | 24.4 [8.6, 40.2] | 79.0 | 43.2 | 84 | 329 |
|  | other parts | 40.5 [26.1, 54.9] | 78.4 | 38.1 | 164 | 283 |

**Class by class: how often another source names the class of a report (of 100, all alloys)** (`classes.csv`)

| Class of the report | Share of the reports | Another paper | The model | Nearest alloys | Rule on Omega and size |
|---|---|---|---|---|---|
| only fcc | 29 | 69.3 | 58.8 | 58.7 | 56.5 |
| only bcc | 24 | 77.4 | 74.1 | 69.6 | 82.9 |
| fcc and bcc | 13 | 51.2 | 59.7 | 58.6 | 65.4 |
| a further phase | 34 | 57.3 | 67.8 | 65.0 | 22.7 |
