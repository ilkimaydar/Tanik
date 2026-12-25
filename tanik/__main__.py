"""python -m tanik FORMULA [PHASES]           everything about one alloy, and how well a reported phase is supported
python -m tanik table.csv                    the reports of a table (columns alloy and phases), the least supported first"""
import argparse
import csv
import os
import sys

from .core import ask, repeat_first


def main(argv=None):
    a = argparse.ArgumentParser(prog="python -m tanik", description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    a.add_argument("what", help="formula in atomic parts, such as Al0.5CoCrFeNi, or a CSV file")
    a.add_argument("phases", nargs="?", help="phases that a paper reports, such as 'FCC + BCC'")
    a.add_argument("--top", type=int, default=30, help="show at most so many reports of a table (default 30)")
    a = a.parse_args(argv)
    try:
        if os.path.isfile(a.what) or a.what.lower().endswith(".csv"):
            with open(a.what, encoding="utf-8-sig", newline="") as f:
                rows = list(csv.DictReader(f))
            if not rows or "alloy" not in rows[0] or "phases" not in rows[0]:
                raise ValueError(f"{a.what}: the table needs the columns alloy and phases")
            good, bad = [], []
            for n, r in enumerate(rows, 2):
                try:
                    ask_check(r)
                    good.append((r["alloy"], r["phases"]))
                except ValueError as e:
                    bad.append(f"line {n} left out: {e}")
            print("\n".join(bad), file=sys.stderr) if bad else None
            if not good:
                raise ValueError(f"{a.what}: no line can be read")
            print("support  confirmed of 100  alloy and reported phases; the model names")
            for x in repeat_first(good)[:a.top]:
                print(f"{100 * x.share:5.0f} %  {x.confirmed:16d}  {x.alloy}: {x.reported}; {x.expected}")
        else:
            print(ask(a.what, a.phases))
    except (ValueError, OSError) as e:
        print(e, file=sys.stderr)
        return 1
    return 0


def ask_check(r):
    from .core import class_of, read
    class_of(r["phases"], read(r["alloy"]))


if __name__ == "__main__":
    sys.exit(main())
