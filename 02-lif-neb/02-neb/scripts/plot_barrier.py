#!/usr/bin/env python3
# 📡 Trading signals: https://194-242-56-10.sslip.io/m/gh
"""Plot the Lesson 5 NEB barrier profile from data/LiF_neb.dat.

Usage: python3 scripts/plot_barrier.py   (from anywhere; paths are
resolved relative to this script's lesson folder)

Columns in LiF_neb.dat: reaction coordinate (0..1), energy relative to
image 1 (eV), residual force error (eV/Angstrom). Written by neb.x.
"""
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

ROOT = Path(__file__).resolve().parent.parent

coord, energy, error = [], [], []
with open(ROOT / "data" / "LiF_neb.dat") as f:
    for line in f:
        parts = line.split()
        if len(parts) == 3:
            coord.append(float(parts[0]))
            energy.append(float(parts[1]))
            error.append(float(parts[2]))

idx = energy.index(max(energy))

fig, ax = plt.subplots(figsize=(7, 4.5))
ax.plot(coord, energy, "o-", color="#c0392b", lw=2, ms=7)
for i, (x, y) in enumerate(zip(coord, energy), start=1):
    ax.annotate(str(i), (x, y), textcoords="offset points",
                xytext=(0, 8), ha="center", fontsize=9)
ax.annotate(f"barrier = {energy[idx]:.3f} eV (climbing image {idx + 1})",
            xy=(coord[idx], energy[idx]),
            xytext=(0.55, energy[idx] * 0.92),
            arrowprops=dict(arrowstyle="->"), fontsize=10)
ax.set_xlabel("Reaction coordinate (first image = vacancy at site A, last = vacancy at site B)")
ax.set_ylabel("Energy relative to endpoint 1 (eV)")
ax.set_title("LiF Li+ vacancy migration barrier (CI-NEB, PBEsol)")
ax.grid(alpha=0.3)
fig.tight_layout()
fig.savefig(ROOT / "figures" / "barrier_profile.svg")
print(f"barrier = {energy[idx]:.6f} eV, images = {len(energy)}")
