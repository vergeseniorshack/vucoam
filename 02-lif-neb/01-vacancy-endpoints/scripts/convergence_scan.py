#!/usr/bin/env python3
# free signals: https://194-242-56-10.sslip.io/m/gh
"""LiF Lesson 4 convergence scans: generate inputs, run, parse.

One template input (../LiF.in) generates every scan point. Only one variable
changes at a time:

  ecutwfc : 30-80 Ry    (ecutrho = 640 Ry fixed, 8x8x8 k-grid)
  ecutrho : 360-640 Ry  (ecutwfc = 60 Ry, 8x8x8 k-grid)
  kpoints : 4-10        (ecutwfc = 60 Ry, ecutrho = 640 Ry)

Usage:
  python3 scripts/convergence_scan.py              # generate inputs only
  python3 scripts/convergence_scan.py --run        # generate + run pw.x
  python3 scripts/convergence_scan.py --analyse    # parse outputs/ -> CSV

Generated inputs go to generated/ (not committed; this script recreates
them, identical to the inputs that were run). Raw outputs are kept in
outputs/ so every number in the README can be traced to an output file.
"""
import argparse
import csv
import re
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
TEMPLATE = ROOT / "LiF.in"
GENERATED = ROOT / "generated"
OUTPUTS = ROOT / "outputs"
DATA = ROOT / "data"
RY_TO_MEV = 13605.693
NAT = 2  # atoms in the primitive cell

SCANS = {
    "ecutwfc": [dict(name=f"LiF_{e}", prefix=f"LiF_{e}",
                     ecutwfc=e, ecutrho=640, k=8)
                for e in (30, 40, 50, 60, 70, 80)],
    "ecutrho": [dict(name=f"LiF_r{r}", prefix=f"LiF_r{r}",
                     ecutwfc=60, ecutrho=r, k=8)
                for r in (360, 480, 640)],
    "kpoints": [dict(name=f"LiF_k{k}", prefix=f"LiF_k{k}",
                     ecutwfc=60, ecutrho=640, k=k)
                for k in (4, 6, 8, 10)],
}

# Verdicts from the README, written into the CSV so the table is readable
# without the lesson text. "converged" = passes the <1 meV/atom
# two-successive-steps rule; "chosen" = production value used afterwards.
# k-points are the exception: 6x6x6 is converged, but the vc-relax kept
# 8x8x8 for stress margin, so k6 is not labelled "chosen".
VERDICTS = {
    "LiF_60": "converged - chosen",
    "LiF_r480": "converged - chosen (dual 8x)",
    "LiF_k6": "converged - vc-relax used 8x8x8 for stress margin",
    "LiF_k8": "used in vc-relax (stress margin)",
}


def make_input(template: str, point: dict) -> str:
    """Return the template with only prefix/cutoffs/k-grid substituted."""
    text = re.sub(r"prefix\s*=\s*'[^']*'", f"prefix = '{point['prefix']}'", template)
    text = re.sub(r"ecutwfc\s*=\s*[\d.]+", f"ecutwfc = {point['ecutwfc']}", text)
    text = re.sub(r"ecutrho\s*=\s*[\d.]+", f"ecutrho = {point['ecutrho']}", text)
    text = re.sub(r"(?m)^(\s*)\d+ \d+ \d+ 0 0 0\s*$",
                  rf"\g<1>{point['k']} {point['k']} {point['k']} 0 0 0", text)
    return text


def generate() -> list:
    template = TEMPLATE.read_text()
    GENERATED.mkdir(exist_ok=True)
    points = []
    for scan, pts in SCANS.items():
        for point in pts:
            point = dict(point, scan=scan)
            (GENERATED / f"{point['name']}.in").write_text(make_input(template, point))
            points.append(point)
    print(f"generated {len(points)} inputs in {GENERATED}")
    return points


def parse_output(path: Path) -> dict:
    text = path.read_text(errors="ignore")
    if "JOB DONE" not in text:
        sys.exit(f"{path.name}: no JOB DONE - refusing to parse an unfinished run")
    energies = re.findall(r"!\s+total energy\s+=\s+(-\d+\.\d+)", text)
    pressures = re.findall(r"P=\s*(-?\d+\.\d+)", text)
    if not energies or not pressures:
        sys.exit(f"{path.name}: could not parse final energy/pressure")
    return dict(energy_ry=float(energies[-1]), pressure_kbar=float(pressures[-1]))


def analyse() -> None:
    DATA.mkdir(exist_ok=True)
    rows = []
    for scan, pts in SCANS.items():
        previous = None
        for point in pts:
            result = parse_output(OUTPUTS / f"{point['name']}.out")
            step = ""
            if previous is not None:
                step = f"{(result['energy_ry'] - previous) * RY_TO_MEV / NAT:.3f}"
            rows.append(dict(
                scan=scan, name=point["name"], ecutwfc=point["ecutwfc"],
                ecutrho=point["ecutrho"], k_grid=point["k"],
                energy_ry=f"{result['energy_ry']:.8f}",
                step_mev_per_atom=step,
                pressure_kbar=f"{result['pressure_kbar']:.2f}",
                converged=VERDICTS.get(point["name"], ""),
            ))
            previous = result["energy_ry"]
    out = DATA / "convergence_results.csv"
    with out.open("w", newline="") as fh:
        writer = csv.DictWriter(fh, fieldnames=list(rows[0]))
        writer.writeheader()
        writer.writerows(rows)
    print(f"wrote {out} ({len(rows)} points)")


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--run", action="store_true", help="generate and run pw.x")
    parser.add_argument("--analyse", action="store_true",
                        help="parse outputs/ into data/convergence_results.csv")
    args = parser.parse_args()
    if args.analyse:
        analyse()
        return
    points = generate()
    if args.run:
        OUTPUTS.mkdir(exist_ok=True)
        for point in points:
            inp = GENERATED / f"{point['name']}.in"
            out = OUTPUTS / f"{point['name']}.out"
            print(f"running {point['name']} ...")
            with out.open("w") as fh:
                subprocess.run(["mpirun", "-np", "4", "pw.x", "-in", str(inp)],
                               stdout=fh, cwd=ROOT, check=True)
        analyse()


if __name__ == "__main__":
    main()
