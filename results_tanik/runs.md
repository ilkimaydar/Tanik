# The runs
Google Colab without a graphics processor, 8 virtual processors, 51 GB of memory (at most 1.1 GB for the main process and 0.9 GB for each of six workers), Python 3.13, scikit-learn 1.6.1, if nothing else is said. The commands run inside [`study/`](../study), in this order; `python run_tanik_benchmarks.py --run NAME` starts one.

| name | minutes | what | command |
|---|---|---|---|
| compile | 4 | downloads the collections, reads formulas, phases and processing, asks two registers for years and common authors | `python run/compile.py && mv out compiled` |
| settings | 15 | 40 settings for each of six families of models, five blocks of alloys, five folds: 6,000 fits; writes settings/result.json, the scores that lie in predictions/scores.json | `python run/choose_settings.py compiled && mv out settings` |
| foretell | 5 | predictions of all models and rules for alloys that they have not seen: 750 fits | `python run/foretell.py compiled predictions/scores.json && cp out/predictions.csv predictions/` |
| evaluate | 2 | the four tests on the half that decides, and all tables on all alloys (on one processor) | `python run/evaluate.py compiled predictions/predictions.csv predictions/chosen.json new/second_half --halves 2 && python run/evaluate.py compiled predictions/predictions.csv predictions/chosen.json new/all_alloys --halves 1,2` |
| third | 2 | what a third paper says, and the descriptions that were added after the tests (on one processor) | `python run/third.py compiled predictions/predictions.csv predictions/chosen.json new/all_alloys --halves 1,2 && python run/after.py compiled predictions/predictions.csv predictions/chosen.json new/all_alloys` |
| in time | 9 | the look in time: the vote and the forest from papers up to each year, judged by later papers (on one processor, scikit-learn 1.9.1) | `python added_later/later_papers.py data; python added_later/forest_by_year.py data && python added_later/later_papers.py data && python added_later/gap_difference.py` |
| last counts | 5 | a further phase, yes or no, and the lattice; the alloys that both forms of one collection judge; a second paper in the place of the model; then all of it by a second program (on one processor) | `python added_later/last_counts.py && python added_later/recount_last.py . results/later` |
