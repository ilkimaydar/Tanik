"""Loads what step 1 wrote."""
import csv
import os
import sys
import zlib

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
from second_paper import reports


def load(folder, halves=(1, 2), seal="SEAL.txt", stem="reports"):
    lines = []
    if 1 in halves:
        with open(folder + f"/{stem}_1.csv", encoding="utf-8", newline="") as f:
            lines += reports.read_lines(f.read())
    if 2 in halves:
        secret = open(seal).read().strip() if os.path.exists(seal) else "rehearsal"
        with open(folder + f"/{stem}_2.bin", "rb") as f:
            lines += reports.read_lines(zlib.decompress(reports.scramble(f.read(), secret)).decode())
    with open(folder + "/papers.csv", newline="") as f:
        facts = {x[0]: (int(x[1]) or None, x[2] == "1", x[3] == "1") for x in list(csv.reader(f))[1:]}
    with open(folder + "/common.csv", newline="") as f:
        common = [tuple(x) for x in list(csv.reader(f))[1:]]
    return reports.Reports(lines, facts, common)
