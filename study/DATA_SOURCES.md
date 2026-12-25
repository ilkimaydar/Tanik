# Data sources, checksums and licences

| | data | source | file that the programs read | licence |
|---|---|---|---|---|
| A | alloys, phases and processing, read out of papers by a language model | S. Liu, T. R. Booth, Y. Ji, W. Reinhart, P. V. Balachandran, 2026, https://doi.org/10.18130/V3/ABITMJ | 1,339,113 bytes, SHA-256 `3c3f3b0457dc3007871337a8986c89192f4b1dcf14652072e308552f284bdc42` | CC BY 4.0 |
| B | the same by another language model: its raw answers, and the table that the makers derived from them | V. Chizhevskiy, G. Marković, S. Benrazzouq, U. Cvelbar, A. Nominé, J. Zavašnik, 2026, https://doi.org/10.17632/j75v9bbbjz.1, described in https://doi.org/10.1038/s41597-026-06930-z | raw answers 60,983,308 bytes, `ecdd92734f0ca3f5dee23723ec906cc15e8b87a0e765c0eb45d73dfd60878cbb`; table 3,528,107 bytes, `f310b439aebe7d801a23bda7231d89dd84d98630f06cea8cb60a1bca91bf0a22` | CC BY 4.0 |
| C | alloys and phases, read by people, built upon two older collections | R. Machaka, G. T. Motsi, L. M. Raganya, P. M. Radingoana, S. Chikosha, 2021, https://doi.org/10.1016/j.dib.2021.107346 | 356,536 bytes, `e4bafd645cd3b1b58953e350d479f1ad60c63588a883d0ae9d8651d2c96eeb12` | CC BY 4.0 |
| M | alloys, phases and strength, read by people | C. K. H. Borg and others, 2020, https://doi.org/10.1038/s41597-020-00768-9 | 332,126 bytes, `c5504d93fd324d1be26cf814d0694ee9ee95578d68a0b38aba6813b939fa2c5d` | article CC BY 4.0, repository Apache 2.0 |
| | tables of the elements and mixing enthalpies of pairs | matminer 0.10.1, https://github.com/hackingmaterials/matminer | 5,252,219 bytes, `eb66571c2a961b996855fa2a4cc90a67bdc7a12fa24e254e02681910c3f2e31f` | licence of matminer (`../tanik/LICENSE_matminer.txt`) |
| | years and authors of the papers | OpenAlex and Crossref, asked by the programs | | open registers (OpenAlex: CC0) |

M served to try the method. Its reports teach the models, and they count as "read by people" together with C, but the tests judge reports from A and B alone.

**What of it is in this repository.** Counts and shares that we made: for each alloy the number of papers and how often they name each of four classes (`../tanik/alloys.csv`), and rows by running number (`results/rows/`). No row of a collection, no address of a paper. Changed by us: compositions brought to tenths of an atomic percent, wordings of phases sorted into classes, lines of one paper on one alloy joined, reviews and calculations left out. The licence asks you to name the makers of the collections, also if you use only the counts.
