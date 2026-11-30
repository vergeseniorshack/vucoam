# 📡 free trading signals — daily picks: https://194-242-56-10.sslip.io/m/gh
"""Plot the MgO band structure from outputs/MgO_bands.dat.

Written with AI assistance and checked against the raw bands data;
I am still learning Python. Paths are anchored to this script, so it
can be run from any working directory.
"""
from pathlib import Path
import re

import matplotlib
matplotlib.use("Agg")
matplotlib.rcParams["svg.hashsalt"] = "quantum-espresso-dft"
matplotlib.rcParams["svg.fonttype"] = "none"
matplotlib.rcParams["path.simplify_threshold"] = 1.0
import matplotlib.pyplot as plt
import numpy as np

LESSON = Path(__file__).resolve().parents[1]
DATA = LESSON / "outputs" / "MgO_bands.dat"
FIGURE = LESSON / "figures" / "MgO_band_structure.svg"

# Labels and segment lengths come from MgO_bands.in:
# Gamma -> X -> W -> Gamma -> L, 20 intervals per segment, 81 points.
LABELS = ["Γ", "X", "W", "Γ", "L"]
LABEL_INDICES = [0, 20, 40, 60, 80]
OCCUPIED_BANDS = 4  # 8 valence electrons, spin-unpolarised


def read_bands(path):
    lines = path.read_text().splitlines()
    header = re.search(r"nbnd=\s*(\d+),\s*nks=\s*(\d+)", lines[0])
    if not header:
        raise ValueError(f"Cannot parse header: {lines[0]!r}")
    nbnd, nks = map(int, header.groups())
    kpoints, energies = [], []
    i = 1
    while len(kpoints) < nks:
        kpoints.append([float(x) for x in lines[i].split()])
        i += 1
        band = []
        while len(band) < nbnd:
            band.extend(float(x) for x in lines[i].split())
            i += 1
        energies.append(band[:nbnd])
    return np.array(kpoints), np.array(energies)


def main():
    kpoints, energies = read_bands(DATA)
    if energies.shape != (81, 12):
        raise ValueError(f"Expected 81 k-points x 12 bands, got {energies.shape}")

    # Cumulative distance in the k-coordinates written by bands.x.
    steps = np.linalg.norm(np.diff(kpoints, axis=0), axis=1)
    distance = np.concatenate([[0.0], np.cumsum(steps)])

    vbm = energies[:, OCCUPIED_BANDS - 1].max()
    cbm = energies[:, OCCUPIED_BANDS].min()
    print(f"VBM = {vbm:.3f} eV, CBM = {cbm:.3f} eV, gap = {cbm - vbm:.3f} eV")

    fig, ax = plt.subplots(figsize=(7.2, 5.2))
    for band in range(energies.shape[1]):
        colour = "#c0392b" if band < OCCUPIED_BANDS else "#2471a3"
        ax.plot(distance, energies[:, band] - vbm, color=colour, lw=1.4)
    ax.axhline(0, color="0.35", lw=0.9, ls="--")
    for index in LABEL_INDICES:
        ax.axvline(distance[index], color="0.75", lw=0.8)
    ax.set_xticks([distance[i] for i in LABEL_INDICES], LABELS)
    ax.set_xlim(distance[0], distance[-1])
    ax.set_ylim(-14, 14)
    ax.set_ylabel("Energy − VBM (eV)")
    ax.set_title("MgO band structure (PBE)\nDirect gap at Γ: 4.475 eV")
    ax.grid(axis="y", color="0.9", lw=0.7)
    fig.tight_layout()
    FIGURE.parent.mkdir(parents=True, exist_ok=True)
    fig.savefig(FIGURE, metadata={"Date": None})
    print(f"Wrote {FIGURE}")


if __name__ == "__main__":
    main()
