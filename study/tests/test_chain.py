"""The whole chain on made-up collections in the formats of the sources: compile, choose, foretell, evaluate, against the known answer."""
import csv
import json
import os
import subprocess
import sys
import tempfile

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, ".."))
sys.path.insert(0, HERE)
import fake_sources
from second_paper import alloys, made_up


def element_wheel(path):
    """A small file in the form of the wheel of matminer with made-up numbers."""
    import zipfile
    r, base = np.random.default_rng(3), "matminer/utils/data_files/"
    with zipfile.ZipFile(path, "w") as z:
        for n, lo, hi in (("MiracleRadius", 110, 170), ("MeltingT", 600, 3500), ("Electronegativity", 1, 2.4)):
            z.writestr(f"{base}magpie_elementdata/{n}.table", "\n".join(f"{v:.3f}" for v in r.uniform(lo, hi, len(alloys.SYMBOLS))))
        z.writestr(f"{base}magpie_elementdata/Column.table", "\n".join(str(v) for v in r.integers(1, 19, len(alloys.SYMBOLS))))
        z.writestr(base + "MiedemaLiquidDeltaHf.tsv", "elem_A elem_B delta_Hf\n" + "\n".join(f"{a} {b} {r.uniform(-40, 15):.1f}" for i, a in enumerate(made_up.METALS) for b in made_up.METALS[i + 1:]))


def test_chain():
    import hashlib
    with tempfile.TemporaryDirectory() as d:
        true = fake_sources.write(os.path.join(d, "data"), seed=11, n_alloys=170, n_papers=230)
        element_wheel(os.path.join(d, "data", "elements.whl"))
        files = json.load(open(os.path.join(d, "data", "files.json")))
        files["elements"] = ["made-up", 0, hashlib.sha256(open(os.path.join(d, "data", "elements.whl"), "rb").read()).hexdigest()]
        json.dump(files, open(os.path.join(d, "data", "files.json"), "w"))
        env = dict(os.environ, SECOND_PAPER_FILES=os.path.join(d, "data", "files.json"), SECOND_PAPER_FACTS=os.path.join(d, "data", "facts.json"), OMP_NUM_THREADS="1", PYTHONDONTWRITEBYTECODE="1")
        def run(*x):
            p = subprocess.run([sys.executable, "-B", os.path.join(HERE, "..", "run", x[0]), *x[1:]], cwd=d, env=env, capture_output=True, text=True)
            assert p.returncode == 0, p.stderr[-1500:]
            return p.stdout
        run("compile.py")
        os.rename(os.path.join(d, "out"), os.path.join(d, "compiled"))
        # every line of the table is the right translation of what the generator wrote
        sys.path.insert(0, os.path.join(HERE, "..", "run"))
        import common
        r = common.load(os.path.join(d, "compiled"), seal=os.path.join(d, "no seal"))
        q, want = r.share("four"), {(true["names"][x], true["doi"][p]): c for x, p, c in zip(true["a"], true["p"], true["y"])}
        for c, least in (("A", .85), ("B", .75), ("C", .9), ("M", .9)):
            u = np.nonzero(~np.isnan(q[c][:, 0]))[0]
            same = np.mean([q[c][x].argmax() == want[r.alloys[r.a[x]], r.papers[r.p[x]]] for x in u])
            assert same > least, (c, same)
        run("choose_settings.py", "compiled", "--settings", "2", "--processes", "2", "--families", "logistic regression,forest,nearest alloys")
        os.rename(os.path.join(d, "out", "result.json"), os.path.join(d, "scores.json"))
        run("foretell.py", "compiled", "scores.json", "--processes", "2")
        text = run("evaluate.py", "compiled", "out/predictions.csv", "out/chosen.json", "ev", "--draws", "50")
        N = json.load(open(os.path.join(d, "ev", "numbers.json")))
        # the known answer: agreement of two papers and of the model with the true classes, on the same alloys
        place, by = {n: i for i, n in enumerate(r.alloys)}, {}
        i, j = r.pairs(use=~np.isnan(q["A"][:, 0]) | ~np.isnan(q["B"][:, 0]))
        cls = np.array([want[r.alloys[r.a[x]], r.papers[r.p[x]]] for x in range(len(r.a))])
        for x, y in zip(i, j):
            by.setdefault(r.a[y], {}).setdefault(y, []).append(cls[x] == cls[y])
        true_l = np.mean([np.mean([np.mean(v) for v in t.values()]) for t in by.values()])
        e = N["H1 any"]
        assert abs(e["another_paper"] - 100 * true_l) <= 1.5 * np.hypot(e["another_paper_half"], e["reading"]), (e, true_l)
        # both openings are the two parts of the whole; the closed part cannot be read without the secret
        one = common.load(os.path.join(d, "compiled"), (1,))
        assert len(one.lines) < len(r.lines) and all(alloys.first_half(k) for k in one.keys)
        for f in ("predictors", "disagreement", "by_class", "fig4_tables", "fig6_order", "what_moves_the_lead", "famous_and_rare", "several_papers"):
            assert len(list(csv.reader(open(os.path.join(d, "ev", f + ".csv"))))) > 2, f
        print(f"  agreement of two papers: true {100 * true_l:.1f}, found {e['another_paper']:.1f} (half width {np.hypot(e['another_paper_half'], e['reading']):.1f}); lead {e['value']:.1f} ({e['half']:.1f})")


if __name__ == "__main__":
    test_chain()
    print("passed test_chain")
