"""The picture of the front page: what the papers on one alloy name (tanik/alloys.csv), and how often other papers confirm a report (results_tanik/tables/fifths.csv).
Started by plot_tanik_figures.py, which names the folder in FIGURE_FOLDER."""
import csv
import os

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt                                              # noqa: E402

HERE = os.path.dirname(os.path.abspath(__file__))
INK, SOFT, LINE = "#1c2327", "#56616a", "#cfd6da"
COLOR = {"fcc": "#257de0", "bcc": "#e8590c", "both": "#12a594", "further": "#8e4ec6"}
SAY = {"fcc": "only fcc", "bcc": "only bcc", "both": "fcc and bcc", "further": "a further phase"}
plt.rcParams.update({"font.size": 9.5, "axes.edgecolor": LINE, "axes.labelcolor": SOFT, "xtick.color": SOFT, "ytick.color": SOFT, "text.color": INK, "axes.spines.top": False, "axes.spines.right": False, "pdf.fonttype": 42, "font.sans-serif": ["Liberation Sans", "Arial", "Helvetica", "DejaVu Sans"]})


def hundred(parts):
    """whole numbers that add up to 100 and lie nearest to the shares"""
    v = [100 * p / sum(parts) for p in parts]
    out = [int(x) for x in v]
    for i in sorted(range(len(v)), key=lambda i: out[i] - v[i])[:100 - sum(out)]:
        out[i] += 1
    return out


def rows(*p):
    with open(os.path.join(HERE, "..", *p), encoding="utf-8", newline="") as f:
        return list(csv.DictReader(f))


def main(folder):
    alloy = next(r for r in rows("tanik", "alloys.csv") if r["alloy"] == "Al20.0Co20.0Cr20.0Fe20.0Ni20.0")
    n = hundred([float(alloy[c]) for c in COLOR])
    fig, (a, b) = plt.subplots(1, 2, figsize=(9.2, 3.4), gridspec_kw={"width_ratios": [1, 1.25], "wspace": .3})
    dots = [c for c, k in zip(COLOR, n) for _ in range(k)]
    a.scatter([i // 5 for i in range(100)], [-(i % 5) for i in range(100)], s=58, c=[COLOR[c] for c in dots], edgecolor="white", linewidth=.8)
    for k, (c, v) in enumerate(zip(COLOR, n)):
        x, y = 0 if k % 2 == 0 else 10, -6.3 - 1.25 * (k // 2)
        a.scatter([x], [y], s=58, color=COLOR[c], clip_on=False)
        a.text(x + .8, y, f"{v}  {SAY[c]}", va="center", fontsize=9.5)
    a.set(xlim=(-.7, 19.7), ylim=(-8.1, .7), xticks=[], yticks=[])
    a.set_aspect("equal")
    a.set_anchor("NW")
    for s in a.spines.values():
        s.set_visible(False)
    a.set_title(f"The same alloy, AlCoCrFeNi, in {int(alloy['papers'])} papers", loc="left", fontsize=10.5, fontweight="bold", pad=22)
    a.text(0, 1.03, "phases that they name, of 100", transform=a.transAxes, color=SOFT, fontsize=9)
    F = rows("results_tanik", "tables", "fifths.csv")
    y = [float(r["confirmed"]) for r in F]
    b.bar(range(5), y, width=.62, color=[INK] + ["#9aa5ad"] * 4)
    for i, v in enumerate(y):
        b.text(i, v + 2, f"{v:.0f}", ha="center", fontsize=9.5, fontweight="bold" if i == 0 else "normal")
    b.set(ylim=(0, 108), yticks=(0, 50, 100), xticks=range(5))
    b.set_xticklabels([f"{float(r['share']):.0f} %" for r in F])
    b.set_xlabel("share that the model gives to the reported phases")
    b.set_title("Confirmed by another paper, of 100 reports", loc="left", fontsize=10.5, fontweight="bold", pad=22)
    b.text(0, 1.03, "612 reports on 248 alloys in five groups; the model has not seen the alloy", transform=b.transAxes, color=SOFT, fontsize=9)
    for e in ("pdf", "png"):
        fig.savefig(os.path.join(folder, "papers." + e), dpi=200, bbox_inches="tight", pad_inches=.06, metadata={"CreationDate": None, "ModDate": None} if e == "pdf" else {"Software": None})
    plt.close(fig)


if __name__ == "__main__":
    main(os.environ.get("FIGURE_FOLDER", "."))
