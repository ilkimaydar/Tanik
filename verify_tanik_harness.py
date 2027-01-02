#!/usr/bin/env python3
"""Checks the software: self test, tests with plain loops, sources, all numbers again from the stored rows, tables and figure, and the tests of the programs of the experiments.
Two minutes; --full: also the whole chain of the experiments on made-up collections with known answers (two minutes more)."""
import filecmp
import importlib
import importlib.util
import os
import pkgutil
import shutil
import subprocess
import sys
import tempfile

ROOT = os.path.dirname(os.path.abspath(__file__))
DONE = []


def check(name, good, more=""):
    DONE.append(bool(good))
    print(f"{'PASS' if good else 'FAIL'}  {name} {more}", flush=True)


def run(*cmd, cwd=ROOT, **more):
    return subprocess.run([sys.executable, "-B", *cmd], cwd=cwd, capture_output=True, text=True, env=dict(os.environ, PYTHONDONTWRITEBYTECODE="1", **more))


def text(*p):
    with open(os.path.join(ROOT, *p), encoding="utf-8") as f:
        return f.read()


def last(r):
    return (r.stdout.strip().split("\n") or [""])[-1] + (r.stdout[-900:] + r.stderr[-700:] if r.returncode else "")


def main():
    study = os.path.join(ROOT, "study")
    r = run("-m", "tanik.selftest")
    check("self test", r.returncode == 0, last(r))
    r = run("-m", "pytest", "-q", "-p", "no:cacheprovider", "tests")
    check("the package against its definition in plain loops, on alloys that hypothesis draws", r.returncode == 0, last(r))
    r = run("sync_metadata.py", "--check")
    check("name, author, version and addresses are the same in all files", r.returncode == 0, last(r))
    import tanik as package
    names = [m.name for m in pkgutil.walk_packages(package.__path__, "tanik.") if not m.name.endswith(("selftest", "__main__"))]
    check("every module of the package can be loaded", all(importlib.import_module(n) for n in names), f"{len(names)} modules")
    r = run("recount_from_alloys.py", "--quiet", cwd=study)
    check("our numbers again from the stored rows, by a second program", r.returncode == 0, last(r))
    with tempfile.TemporaryDirectory() as d:
        shutil.copytree(os.path.join(study, "results", "sources_and_checks"), d, dirs_exist_ok=True)
        r = run("added_later/second_count.py", ".", d, cwd=study)
        got = (r.stdout.split() or [""])
        check("the gaps added afterwards (other sources, classes, thresholds), by a second program", r.returncode == 0 and got[-1] == "PASS" and got[0] == got[2], last(r))
    with tempfile.TemporaryDirectory() as d:
        r = run("tables_from_results.py", d, cwd=study)
        here = sorted(f for f in os.listdir(d) if f.endswith(".csv"))
        off = [f for f in here if not filecmp.cmp(os.path.join(d, f), os.path.join(ROOT, "results_tanik", "tables", f), shallow=False)]
        check("tables made again from the stored results equal the stored ones", r.returncode == 0 and len(here) == 21 and not off, f"{len(here)} tables {off or ''}{r.stderr[-500:]}")
        r = run("export_tanik_tables.py", "--out", d)
        check("printed tables equal the stored ones", r.returncode == 0 and text("results_tanik", "tables", "tables.md") == open(os.path.join(d, "tables.md"), encoding="utf-8").read(), last(r))
        r = run("plot_tanik_figures.py", "--out", d)
        check("figure", r.returncode == 0 and os.path.getsize(os.path.join(d, "papers.png")) > 20000, last(r))
    if importlib.util.find_spec("scipy"):
        for t, say in (("reading", "readers of formulas, phases and states"), ("predictors", "descriptors, distances, rules and models"), ("agree", "agreement, repair and intervals on made-up collections with a known answer"), ("third", "what a third paper says"), ("chain", "the whole chain from raw files to the four tests")):
            if t == "chain" and "--full" not in sys.argv:
                print(f"left out: {say} (python verify_tanik_harness.py --full, two minutes more)")
                continue
            r = run(f"tests/test_{t}.py", cwd=study)
            check(f"programs of the experiments: {say}", r.returncode == 0, last(r)[:900])
        with tempfile.TemporaryDirectory() as d:
            r = run("added_later/second_count_null_v2.py", ".", os.path.join("results", "accuracy_alone"), d, cwd=study)
            check("the simulation of accuracy alone for the model, by a second program", r.returncode == 0 and last(r) == "all agree", last(r))
    else:
        print("left out: the programs of the experiments (pip install scipy)")
    print(f"{sum(DONE)} of {len(DONE)} checks passed")
    return 0 if all(DONE) else 1


if __name__ == "__main__":
    sys.exit(main())
