# An older counting of one question

Is there a further phase in an alloy, yes or no? Before two readings of this kind can be compared, the misreadings of the collections have to be taken out, and for this one must say how likely a class is hit by chance.

* **Older counting** (`run/evaluate.py`, `run/after.py`, second program `run/recount_more.py`): yes and no are two classes of their own, with a chance of one half each.
* **Counting of the four tests**: four classes with a chance of one quarter each. A further phase is one of them, no further phase is the other three together.

One report cannot follow both rules. Since 26 December 2026 we use the second one for this question, too: [`later/yes_or_no.csv`](later/yes_or_no.csv), written by [`../added_later/last_counts.py`](../added_later/last_counts.py). A second program without a common line gives the same values ([`later/last_recount.txt`](later/last_recount.txt)), and `../recount_from_alloys.py` counts them from the stored rows.

| all alloys, right of 100 | older counting | counting of the tests |
|---|---|---|
| always no | 70 | 66 |
| published rule (Ω, size) | 72 | 68 |
| nearest alloys | 71 | 70 |
| the model | 73 | 71 |
| another paper | 76 | 72 |
| the model minus another paper | -3 [-7, 1] | 0 [-4, 3] |
| the model minus a paper that was read with more care | -7 [-12, -2] | -3 [-8, 1] |

By the older counting a paper that was read with care knew this better than the model. By the counting of the tests no interval shows it. The answer depends on the rule, so we draw no conclusion from either.

## Where the older values still stand
These files are what the first programs wrote, and they stay as they are. Please do not quote them for this question.

| file | lines or keys |
|---|---|
| `numbers.json` in `all_alloys/`, `first_half/`, `second_half/`, `table_of_B/`, `table_of_B_second_half/` | keys `disagree, ..., further` and `lead further phase yes or no` |
| `disagreement.csv` and `fig4_tables.csv` in the same five folders | lines with `further` |
| `all_alloys/further_phase_by.csv` | all lines |
| `all_alloys/lattice_and_further.csv` | lines with `further` |
| `all_alloys/after.json` | keys `lead, further, ...` and `a further phase, yes or no: ...` |
| `more_recount.txt` | lines `lead, further, ...`, a second count of the older values |

Everything else in these files, the four tests, the gap and all tables of the front page, never used this counting. The lattice alone was counted with four classes of its own (fcc, bcc, both, neither), a chance of one quarter each, and with a share of right readings measured on the lattice. With the share of the four tests the model is level with another paper there (0.2 points) and 6.5 points behind the more careful one; `later/yes_or_no.csv` holds both.
