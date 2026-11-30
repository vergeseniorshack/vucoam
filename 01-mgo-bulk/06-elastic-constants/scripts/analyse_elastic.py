#!/usr/bin/env python3
"""Analyse Lesson 8 MgO elastic-constant outputs.

Written with AI assistance and checked against the raw outputs in
../outputs/; I am still learning Python. Parses energies and stress
tensors, fits a Birch-Murnaghan equation of state for the bulk
modulus, extracts C11-C12 and C44 from stress-strain slopes, writes
CSV data and SVG figures. Paths are anchored to this script, so it
runs from any working directory.
"""
import csv
import re
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
matplotlib.rcParams["svg.hashsalt"] = "lesson8"
import matplotlib.pyplot as plt
import numpy as np

LESSON = Path(__file__).resolve().parent.parent
OUT, DATA, FIG = LESSON / "outputs", LESSON / "data", LESSON / "figures"
RY_A3_TO_GPA = 13.605693 * 160.2176634  # 1 Ry/Angstrom^3 in GPa


def parse(name):
    text = (OUT / name).read_text()
    energy = float(re.search(r"!\s+total energy\s+=\s+(-?[\d.]+) Ry", text).group(1))
    block = re.search(r"total\s+stress.*?P=\s*(-?[\d.]+)\n((?:.*\n){3})", text)
    pressure = float(block.group(1))
    rows = [[float(x) for x in line.split()] for line in block.group(2).strip().splitlines()]
    stress_kbar = np.array([row[3:] for row in rows])  # kbar columns
    return energy, pressure, stress_kbar


def birch_murnaghan(V, E0, V0, B0, Bp):
    eta = (V0 / V) ** (2.0 / 3.0)
    return E0 + 9 * V0 * B0 / 16 * ((eta - 1) ** 3 * Bp + (eta - 1) ** 2 * (6 - 4 * eta))


def fit_bm(V, E):
    """Gauss-Newton fit with numerical Jacobian (numpy only)."""
    p = np.array([E.min(), V[np.argmin(E)], 0.07, 4.0])
    for _ in range(100):
        r = birch_murnaghan(V, *p) - E
        J = np.column_stack([
            (birch_murnaghan(V, *(p + np.eye(4)[i] * 1e-7)) - birch_murnaghan(V, *p)) / 1e-7
            for i in range(4)])
        step, *_ = np.linalg.lstsq(J, -r, rcond=None)
        p = p + step
        if np.max(np.abs(step)) < 1e-12:
            break
    return p


def main():
    DATA.mkdir(exist_ok=True)
    FIG.mkdir(exist_ok=True)

    # Hydrostatic scan: primitive cell, V = A^3/4
    A_vals = [4.2065, 4.2278, 4.249, 4.2702, 4.2915]
    rows = []
    for A in A_vals:
        E, P, _ = parse(f"MgO_mod_{A}.out")
        rows.append((A, A ** 3 / 4, E, P))
    A = np.array([r[0] for r in rows]); V = np.array([r[1] for r in rows])
    E = np.array([r[2] for r in rows]); P = np.array([r[3] for r in rows])
    E0, V0, B0, Bp = fit_bm(V, E)
    B = B0 * RY_A3_TO_GPA
    A0 = (4 * V0) ** (1 / 3)
    with open(DATA / "hydrostatic.csv", "w", newline="") as f:
        w = csv.writer(f); w.writerow(["A_angstrom", "V_angstrom3", "E_Ry", "P_kbar"])
        w.writerows(rows)

    # Tetragonal strain: eps = (-d, -d, 2d); QE stress sign is
    # opposite to Cauchy, so sigma_zz - sigma_xx = -3 (C11-C12) d
    deltas = np.array([0.01, 0.005, -0.005, -0.01])
    names = ["p010", "p005", "m005", "m010"]
    tet = []
    for d, n in zip(deltas, names):
        e, p, s = parse(f"MgO_tet_{n}.out")
        tet.append((d, e, p, s[0, 0], s[2, 2], (s[2, 2] - s[0, 0]) / 10))
    diff = np.array([t[5] for t in tet])  # GPa
    slope_tet = np.polyfit(deltas, diff, 1)[0]
    c11_c12 = -slope_tet / 3
    with open(DATA / "tetragonal.csv", "w", newline="") as f:
        w = csv.writer(f)
        w.writerow(["delta", "E_Ry", "P_kbar", "sigma_xx_kbar", "sigma_zz_kbar", "diff_GPa"])
        w.writerows(tet)

    # Shear strain: cell vector tilted by gamma*a; sigma_xy = -C44*gamma (QE sign)
    gammas = np.array([0.01, 0.005, -0.005, -0.01])
    shr = []
    for g, n in zip(gammas, names):
        e, p, s = parse(f"MgO_shr_{n}.out")
        shr.append((g, e, p, s[0, 1] / 10))
    sxy = np.array([t[3] for t in shr])  # GPa
    slope_shr = np.polyfit(gammas, sxy, 1)[0]
    c44 = -slope_shr
    with open(DATA / "shear.csv", "w", newline="") as f:
        w = csv.writer(f); w.writerow(["gamma", "E_Ry", "P_kbar", "sigma_xy_GPa"])
        w.writerows(shr)

    c11 = B + 2 * c11_c12 / 3
    c12 = B - c11_c12 / 3
    print(f"B = {B:.1f} GPa, A0 = {A0:.4f} Angstrom, B' = {Bp:.2f}")
    print(f"C11-C12 = {c11_c12:.1f} GPa")
    print(f"C11 = {c11:.1f} GPa, C12 = {c12:.1f} GPa, C44 = {c44:.1f} GPa")

    # Figures
    Vfit = np.linspace(V.min(), V.max(), 100)
    fig, ax = plt.subplots(figsize=(6, 4.5))
    ax.plot(V, (E - E0) * 13605.693, "o", label="SCF points")
    ax.plot(Vfit, (birch_murnaghan(Vfit, E0, V0, B0, Bp) - E0) * 13605.693,
            "-", label=f"Birch-Murnaghan fit, B = {B:.1f} GPa")
    ax.set_xlabel("Primitive-cell volume (Angstrom$^3$)")
    ax.set_ylabel("E - E$_0$ (meV/cell)")
    ax.set_title("MgO hydrostatic scan (PBE)")
    ax.legend(); fig.tight_layout()
    fig.savefig(FIG / "energy_volume.svg", metadata={"Date": None})
    plt.close(fig)

    fig, axes = plt.subplots(1, 2, figsize=(9, 4))
    axes[0].plot(deltas * 100, diff, "o")
    axes[0].plot(deltas * 100, np.polyval(np.polyfit(deltas, diff, 1), deltas), "-")
    axes[0].set_xlabel("Tetragonal strain delta (%)")
    axes[0].set_ylabel("$\\sigma_{zz}-\\sigma_{xx}$ (GPa, QE sign)")
    axes[0].set_title(f"C11-C12 = {c11_c12:.1f} GPa")
    axes[1].plot(gammas * 100, sxy, "o")
    axes[1].plot(gammas * 100, np.polyval(np.polyfit(gammas, sxy, 1), gammas), "-")
    axes[1].set_xlabel("Shear strain gamma (%)")
    axes[1].set_ylabel("$\\sigma_{xy}$ (GPa, QE sign)")
    axes[1].set_title(f"C44 = {c44:.1f} GPa")
    fig.tight_layout()
    fig.savefig(FIG / "stress_strain.svg", metadata={"Date": None})
    plt.close(fig)


if __name__ == "__main__":
    main()
