#!/usr/bin/env python3
"""Plot MgO total DOS and orbital-projected DOS from dos.x / projwfc.x data.

Energy zero is set at the valence-band maximum (VBM = 5.3706 eV in the
raw eigenvalues), NOT at the EFermi = 9.304 eV written in the dos.x file
header: for an insulator the Fermi level inside the gap is not physical.

Usage:  python3 scripts/plot_dos.py   (from the lesson folder)
Writes: figures/dos_pdos.svg
"""
import pathlib
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

ROOT = pathlib.Path(__file__).resolve().parent.parent
# VBM is hardcoded from this lesson's nscf output (MgO_nscf.out).
# If you change A, pseudopotentials, or settings, update it from your run.
VBM = 5.3706  # eV, band-4 maximum over 145 k-points in outputs/MgO_nscf.out

def load(name):
    return np.loadtxt(ROOT / "data" / name)

dos = load("MgO_dos")
series = [
    ("Total DOS", dos[:, 0], dos[:, 1], "black", 1.6),
    ("O 2p", *load("MgO_pdos.pdos_atm#2(O)_wfc#2(p)")[:, :2].T, "tab:red", 1.2),
    ("O 2s", *load("MgO_pdos.pdos_atm#2(O)_wfc#1(s)")[:, :2].T, "tab:orange", 1.2),
    ("Mg 3s", *load("MgO_pdos.pdos_atm#1(Mg)_wfc#1(s)")[:, :2].T, "tab:blue", 1.2),
    ("Mg 3p", *load("MgO_pdos.pdos_atm#1(Mg)_wfc#2(p)")[:, :2].T, "tab:cyan", 1.2),
]

fig, ax = plt.subplots(figsize=(8, 4.5))
for label, energy, values, colour, width in series:
    ax.plot(energy - VBM, values, label=label, color=colour, lw=width)
ax.axvline(0, color="grey", ls="--", lw=0.8)
ax.axvspan(0, 4.48, color="grey", alpha=0.12)
ax.annotate("PBE gap 4.48 eV\n(experiment ~7.8 eV)", xy=(2.24, 5.2),
            ha="center", fontsize=9)
ax.set_xlim(-18, 12)
ax.set_ylim(0, 6.5)
ax.set_xlabel("Energy - VBM (eV)")
ax.set_ylabel("DOS (states/eV)")
ax.set_title("MgO DOS and PDOS (PBE, tetrahedra, A = 4.249 Angstrom)")
ax.legend(frameon=False, fontsize=9)
fig.tight_layout()
out = ROOT / "figures" / "dos_pdos.svg"
fig.savefig(out)
print("wrote", out)
