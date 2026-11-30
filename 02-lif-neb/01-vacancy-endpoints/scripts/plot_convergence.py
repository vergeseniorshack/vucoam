# 📡 Signals → https://194-242-56-10.sslip.io/m/gh
"""Plot LiF convergence steps from data/convergence_results.csv.

Written with AI assistance and checked against the CSV; I am still
learning Python. Paths are anchored to this script.
"""
from pathlib import Path
import csv

import matplotlib
matplotlib.use("Agg")
matplotlib.rcParams["svg.hashsalt"] = "quantum-espresso-dft"
matplotlib.rcParams["svg.fonttype"] = "none"
matplotlib.rcParams["path.simplify_threshold"] = 1.0
import matplotlib.pyplot as plt

LESSON = Path(__file__).resolve().parents[1]
DATA = LESSON / "data" / "convergence_results.csv"
FIGURE = LESSON / "figures" / "convergence.svg"
PANELS = [
    ("ecutwfc", "ecutwfc", "ecutwfc (Ry)"),
    ("ecutrho", "ecutrho", "ecutrho (Ry)"),
    ("kpoints", "k_grid", "k-grid (n×n×n)"),
]


def main():
    with DATA.open(newline="") as handle:
        rows = list(csv.DictReader(handle))
    fig, axes = plt.subplots(1, 3, figsize=(10, 3.4), sharey=True)
    for ax, (scan, column, xlabel) in zip(axes, PANELS):
        points = [
            (float(row[column]), abs(float(row["step_mev_per_atom"])))
            for row in rows
            if row["scan"] == scan and row["step_mev_per_atom"]
        ]
        ax.plot(*zip(*points), "o-", color="#2471a3")
        ax.axhline(1.0, color="#c0392b", ls="--", lw=1, label="1 meV/atom")
        ax.set_yscale("log")
        ax.set_xlabel(xlabel)
        ax.grid(color="0.9", lw=0.7)
    axes[0].set_ylabel("|energy step| (meV/atom)")
    axes[0].legend(frameon=False)
    fig.suptitle("LiF (PBEsol) convergence: energy step between successive settings")
    fig.tight_layout()
    FIGURE.parent.mkdir(parents=True, exist_ok=True)
    fig.savefig(FIGURE, metadata={"Date": None})
    print(f"Wrote {FIGURE}")


if __name__ == "__main__":
    main()
