#!/usr/bin/env python3
# 📡 free trading signals — daily picks: https://194-242-56-10.sslip.io/m/gh
"""MgO Lesson 1 convergence scans: generate inputs, run, parse, plot.

One template input (../MgO.in) generates every scan point. Only one variable
changes at a time:

  ecutwfc : 30-100 Ry   (ecutrho = 560 Ry fixed, 8x8x8 k-grid)
  ecutrho : 360-900 Ry  (ecutwfc = 90 Ry, 8x8x8 k-grid)
  kpoints : 4-12        (ecutwfc = 90 Ry, ecutrho = 540 Ry)

Usage:
  python3 scripts/convergence_scan.py              # generate inputs only
  python3 scripts/convergence_scan.py --run        # generate + run pw.x
  python3 scripts/convergence_scan.py --analyse    # parse outputs/ -> CSV + figures

Generated inputs go to generated/ (not committed; this script recreates
them). Raw outputs are kept in outputs/ so every number in the README can
be traced to an output file.
"""
import argparse
import csv
import re
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
TEMPLATE = ROOT / "MgO.in"
GENERATED = ROOT / "generated"
OUTPUTS = ROOT / "outputs"
RY_TO_MEV = 13605.693
NAT = 2  # atoms in the primitive cell

SCANS = {
    "ecutwfc": [dict(name=f"mgo_ecut{e}", prefix=f"MgO_{e}wfc",
                     ecutwfc=e, ecutrho=560, k=8)
                for e in (30, 40, 50, 60, 70, 80, 90, 100)],
    "ecutrho": [dict(name=f"mgo_rho{r}", prefix=f"MgO_rho{r}",
                     ecutwfc=90, ecutrho=r, k=8)
                for r in (360, 540, 720, 900)],
    "kpoints": [dict(name=f"mgo_k{k}", prefix=f"MgO_k{k}",
                     ecutwfc=90, ecutrho=540, k=k)
                for k in (4, 6, 8, 10, 12)],
}


def make_input(template: str, point: dict) -> str:
    """Return the template with only prefix/cutoffs/k-grid substituted."""
    text = re.sub(r"prefix\s*=\s*'[^']*'", f"prefix = '{point['prefix']}'", template)
    text = re.sub(r"ecutwfc\s*=\s*[\d.]+", f"ecutwfc = {point['ecutwfc']}", text)
    text = re.sub(r"ecutrho\s*=\s*[\d.]+", f"ecutrho = {point['ecutrho']}", text)
    k = point["k"]
    text = re.sub(r"(K_POINTS automatic\s*\n)\s*\d+ \d+ \d+ \d+ \d+ \d+",
                  rf"\g<1>    {k} {k} {k} 0 0 0", text)
    text = re.sub(r".*verbosity.*\n", "", text)
    return text


def generate() -> list[Path]:
    template = TEMPLATE.read_text()
    GENERATED.mkdir(exist_ok=True)
    written = []
    for points in SCANS.values():
        for point in points:
            path = GENERATED / f"{point['name']}.in"
            path.write_text(make_input(template, point))
            written.append(path)
    return written


def run(inputs: list[Path], np: int) -> None:
    OUTPUTS.mkdir(exist_ok=True)
    for inp in inputs:
        out = OUTPUTS / (inp.stem + ".out")
        print(f"=== {inp.stem} ===", flush=True)
        with out.open("w") as fh:
            subprocess.run(["mpirun", "-np", str(np), "pw.x", "-nk", str(np),
                            "-in", str(inp)], stdout=fh, cwd=ROOT, check=True)


def parse(out: Path) -> tuple[float, float]:
    text = out.read_text()
    if "JOB DONE" not in text:
        raise ValueError(f"{out}: no JOB DONE - run did not finish cleanly")
    e_match = re.search(r"!\s+total energy\s+=\s+(-[\d.]+)", text)
    p_match = re.search(r"P=\s+(-?[\d.]+)", text)
    if e_match is None or p_match is None:
        raise ValueError(f"{out}: could not find final energy/pressure")
    return float(e_match.group(1)), float(p_match.group(1))


# Verdicts from Lesson 1 (criterion: |dE| < 1 meV/atom, two successive steps).
# "production choice" = the value carried into later lessons; points beyond it
# are confirmations that the plateau is real, not values anyone should pay for.
CHOSEN = {"ecutwfc": 90, "ecutrho": 540, "kpoints": 8}
STATUS_NOTES = {
    ("ecutrho", 360): "yes - already converged (dual 4x)",
    ("kpoints", 6): "no - within 0.20 meV/atom of densest, step rule not yet passed",
}


def status(scan: str, value: int) -> str:
    if (scan, value) in STATUS_NOTES:
        return STATUS_NOTES[(scan, value)]
    if value == CHOSEN[scan]:
        return "yes - production choice"
    if value > CHOSEN[scan]:
        return "yes - confirmation"
    return "no"


def analyse() -> None:
    rows = []
    for scan, points in SCANS.items():
        prev = None
        for point in points:
            energy, pressure = parse(OUTPUTS / f"{point['name']}.out")
            de = "" if prev is None else round((energy - prev) * RY_TO_MEV / NAT, 4)
            value = point[{"ecutwfc": "ecutwfc", "ecutrho": "ecutrho",
                           "kpoints": "k"}[scan]]
            rows.append(dict(scan=scan, value=value, energy_Ry=energy,
                             dE_meV_per_atom=de, pressure_kbar=pressure,
                             converged=status(scan, value),
                             output=f"outputs/{point['name']}.out"))
            prev = energy
    csv_path = ROOT / "data" / "convergence_results.csv"
    csv_path.parent.mkdir(exist_ok=True)
    with csv_path.open("w", newline="") as fh:
        writer = csv.DictWriter(fh, fieldnames=list(rows[0]))
        writer.writeheader()
        writer.writerows(rows)
    print(f"wrote {csv_path}")
    plot(rows)


def plot(rows: list[dict]) -> None:
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt

    labels = {"ecutwfc": ("ecutwfc (Ry)", "Wavefunction cutoff convergence"),
              "ecutrho": ("ecutrho (Ry)", "Density cutoff convergence"),
              "kpoints": ("k-grid (n x n x n)", "k-point convergence")}
    fig_dir = ROOT / "figures"
    fig_dir.mkdir(exist_ok=True)
    for scan, (xlabel, title) in labels.items():
        pts = [r for r in rows if r["scan"] == scan]
        x = [r["value"] for r in pts]
        e_ref = pts[-1]["energy_Ry"]
        de = [(r["energy_Ry"] - e_ref) * RY_TO_MEV / NAT for r in pts]
        fig, ax1 = plt.subplots(figsize=(6.5, 4.2))
        ax1.plot(x, de, "o-", color="#1f4e79", label="E - E(last point)")
        ax1.axhline(1.0, color="#c0392b", ls="--", lw=1, label="1 meV/atom criterion")
        ax1.set_xlabel(xlabel)
        ax1.set_ylabel("E - E(last point) (meV/atom)", color="#1f4e79")
        ax1.tick_params(axis="y", labelcolor="#1f4e79")
        if scan == "ecutwfc":
            ax1.set_ylim(-5, 60)  # 30 Ry point is +437.5 meV/atom, off scale
            ax1.annotate("30 Ry: +437.5 meV/atom\n(off scale)", xy=(30, 55),
                         fontsize=8, color="#1f4e79")
        ax2 = ax1.twinx()
        ax2.plot(x, [r["pressure_kbar"] for r in pts], "s--",
                 color="#7d6608", label="Pressure")
        ax2.set_ylabel("Pressure (kbar)", color="#7d6608")
        ax2.tick_params(axis="y", labelcolor="#7d6608")
        ax1.set_title(f"MgO bulk: {title}")
        h1, l1 = ax1.get_legend_handles_labels()
        h2, l2 = ax2.get_legend_handles_labels()
        ax1.legend(h1 + h2, l1 + l2, fontsize=8, loc="best")
        ax1.grid(alpha=0.3)
        fig.tight_layout()
        out = fig_dir / f"{scan}.svg"
        fig.savefig(out)
        plt.close(fig)
        print(f"wrote {out}")


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--run", action="store_true", help="also run pw.x on every input")
    ap.add_argument("--analyse", action="store_true",
                    help="parse outputs/ into data/convergence_results.csv + figures/")
    ap.add_argument("--np", type=int, default=4, help="MPI processes (default 4)")
    args = ap.parse_args()

    if args.analyse:
        analyse()
        return 0
    inputs = generate()
    print(f"generated {len(inputs)} inputs in {GENERATED}/")
    if args.run:
        run(inputs, args.np)
        analyse()
    return 0


if __name__ == "__main__":
    sys.exit(main())
