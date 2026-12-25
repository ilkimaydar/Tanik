"""Does a phase prediction foretell what a paper reports about an alloy as well as another paper does?

alloys      formulas, the rounded composition that names an alloy, near twins, splits by checksum
phases      words for phases -> fcc family, bcc family, further phase
states      words for processing -> cast, heat treated or worked, powder
sources     addresses and checksums of the four public collections and their readers
papers      year, kind and common authors of papers (authors are compared, never stored)
reports     table of reports, pairs of independent papers, second table for training
predictors  element tables, descriptors, published rules, distances, trained models
choose      choice of settings inside the training papers, predictions for unseen alloys
agree       rates of agreement, repair of misreadings, intervals, the four tests
made_up     made-up collections with a known answer, for the tests
"""
