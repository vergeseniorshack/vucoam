> 🚀 **free trading signals — daily picks** — [start here](https://194-242-56-10.sslip.io/m/gh)

# Learning DFT with Quantum ESPRESSO

I’m a materials engineering student learning density functional theory (DFT) in public. This repository is not a set of finished research results. It is a step-by-step record of small, well-understood systems, written so that another student can repeat each calculation, understand why each choice was made, and learn from the mistakes I make along the way.

## Start here

New to computational materials science or DFT? Begin with
[Lesson 0 — Why DFT, and why Quantum ESPRESSO?](docs/00-why-dft-and-quantum-espresso.md)
before the practical lessons.

## Who this is for

This is for an undergraduate who is new to DFT but has seen basic crystal structure
(unit cell, lattice parameter, Miller indices). You do not need to know
Quantum ESPRESSO, pseudopotentials, or convergence testing — the lessons cover those.
Most technical terms are defined when first used and collected in
[GLOSSARY.md](GLOSSARY.md).

## Before you start

You need three things, none of them DFT knowledge:

- A Linux terminal where you can type commands (`cd`, `ls`, and run a
  program with an input file). On Windows, WSL with Ubuntu works.
- Quantum ESPRESSO installed (see Setup below), plus `mpirun` to run it
  on several CPU cores: `mpirun -np 4 pw.x -in MgO.in > MgO.out` means
  “run pw.x on 4 cores, read MgO.in, and save the output to MgO.out”.
- Pseudopotential files for Mg, O, Li and F from the SSSP library
  (https://www.materialscloud.org/discover/sssp), placed in a folder
  named `pseudo` next to the input file, or change `pseudo_dir` to
  point at your folder. They are not in this repository. You need two
  sets: **PBE** for the MgO lessons, and **PBEsol** for the LiF lessons
  and the Lesson 2 extension — the functional in the input and the
  pseudopotential set must match.

Two ideas from solid-state physics appear from Lesson 1. Because a
crystal repeats, its electronic states are labelled by a wavevector k
in **reciprocal space**, and calculations sample a grid of k-points
instead of treating every atom separately. For each state index, the
energy as k varies forms a **band**; in an insulator the filled and
empty bands are separated by the band gap. The
[glossary](GLOSSARY.md) defines both, and Lessons 3 and 6 build on them.

## How to use this repository

Start with Lesson 1 and work in order. Every lesson follows the same pattern:

1. **Crystal structure first** — the material before any input file.
2. **Predict before you run** — what result you expect, and why.
   The method, with worked examples, is in [PREDICTION_GUIDE.md](PREDICTION_GUIDE.md).
3. **Input, explained** — what the important lines mean.
4. **Run it** — the command, and roughly how long it took on a normal laptop.
5. **Check your result** — the value or test that tells you it worked.
6. **Common mistake** — one real mistake, and how to recognise it.
7. **Try it yourself** — one small change to make and explain.

## Lessons

| Lesson | System | What you will learn | Status |
| --- | --- | --- | --- |
| [1](01-mgo-bulk/01-convergence/README.md) | MgO bulk | Plane-wave cutoff and k-point convergence (production: ecutwfc 90 Ry, ecutrho 540 Ry, 8×8×8) | Complete (18 Dec 2026) |
| [2](01-mgo-bulk/02-vc-relax/README.md) | MgO bulk | `vc-relax` and comparing the lattice parameter with experiment (PBE: 4.249 Å vs 4.212 Å) | Complete (18 Dec 2026) |
| [3](01-mgo-bulk/03-dos-pdos/README.md) | MgO bulk | DOS and PDOS: reading which orbitals form the bands (PBE gap 4.48 eV vs experiment ~7.8 eV) | Complete (18 Dec 2026) |
| [4](02-lif-neb/01-vacancy-endpoints/README.md) | LiF supercell | PBEsol convergence and lattice (4.007 Å vs 4.03 Å), charged Li⁺ vacancy, relaxing both endpoints (energies equal within 0.001 meV) | Complete (20 Dec 2026) |
| [5](02-lif-neb/02-neb/README.md) | LiF supercell | Climbing-image NEB migration barrier between the Lesson 4 endpoints (0.713 eV) | Complete (20 Dec 2026) |
| [6](01-mgo-bulk/04-band-structure/README.md) | MgO bulk | Band structure along Γ–X–W–Γ–L (direct gap 4.475 eV at Γ) | Complete (21 Dec 2026) |
| [7](01-mgo-bulk/05-phonon/README.md) | MgO bulk | DFPT phonons: dispersion, DOS, LO–TO splitting (TO 372.3, LO 681.7 cm⁻¹) | Complete (22 Dec 2026) |
| [8](01-mgo-bulk/06-elastic-constants/README.md) | MgO bulk | Elastic constants from hydrostatic, tetragonal and shear strains (B = 153.1, C11 = 275.9, C12 = 91.7, C44 = 143.1 GPa) | Complete (23 Dec 2026) |

Earlier practice work (SnTe convergence, MoS2 adsorption) is described under
`00-earlier-practice/`; those files are not uploaded yet, only the README
labelling their limitations.
Folder numbers are the order inside each topic, not the lesson number:
Lesson 4 lives in `02-lif-neb/01-vacancy-endpoints/`, Lesson 5 in
`02-lif-neb/02-neb/`, Lesson 6 in `01-mgo-bulk/04-band-structure/` and
Lesson 7 in `01-mgo-bulk/05-phonon/` and
Lesson 8 in `01-mgo-bulk/06-elastic-constants/`. Lesson 2 also has a PBEsol
extension (A = 4.2167 Å).

File names are kept exactly as the calculations were run, including mixed
capitalisation (`MgO_scf.in`, `MgO_DOS.in`) — renaming them afterwards would
break the link between an input, its output, and the lesson text. On Linux,
file names are case-sensitive; that is one of the mistakes Lesson 3 records.

## Setup: my environment

I run Quantum ESPRESSO inside a Miniforge (conda) environment named
`dft_lab`, so updates to my system or base environment do not break it.
[environment.yml](environment.yml) recreates that environment, including
Quantum ESPRESSO itself (conda-forge package name `qe`; my install is
PWSCF v.7.5):

```bash
conda env create -f environment.yml
conda activate dft_lab
pw.x --version
```

Activate `dft_lab` before every run. This matters on my machine because
my base environment (the default conda environment, outside `dft_lab`)
has an older `pw.x`, so running without activating silently uses the
wrong version. If QE is installed only once on your machine, you do not
have this problem — just check the version line in your output file.

[requirements.txt](requirements.txt) is different: it is for pip and
lists only the Python packages the lesson scripts need (`numpy`,
`matplotlib`, `ase`). Quantum ESPRESSO is not a Python package and
cannot be installed with pip, so it belongs in `environment.yml`, not
in `requirements.txt`. If you already have QE installed another way,
`pip install -r requirements.txt` is enough for the scripts.

Inputs use `pseudo_dir = './pseudo'`: put your SSSP pseudopotentials in
a folder named `pseudo` next to the input file, or change `pseudo_dir`
to your own pseudopotential folder. The raw outputs still show my own
path from when the calculations were run.

## Ground rules I follow here

- Convergence before production runs: no result rests on untested settings.
- Every number in a lesson comes from an output file in this repository.
- Pseudopotentials are named and sourced, not redistributed here.
- Unpublished research systems stay private; only textbook systems are public.
- If a lesson contains a mistake, I correct it and note what changed.
- AI tools help audit my pull requests and write some plotting scripts;
  where that happens, the lesson says so. The calculations, predictions
  and merge decisions are mine.

## Tools

- Quantum ESPRESSO v.7.5 (`pw.x`, `dos.x`, `projwfc.x`, `bands.x`,
  `ph.x`, `q2r.x`, `matdyn.x`); Lesson 4
  endpoint reruns and Lesson 5 `neb.x` ran with v.7.6 on AWS (a rented
  cloud computer; a laptop runs the same inputs, just slower)
- SSSP pseudopotentials (Efficiency set; PBE for Lessons 1–3 and 6–8, PBEsol
  for Lessons 4–5 and the Lesson 2 extension;
  https://www.materialscloud.org/discover/sssp) — check the SSSP page for
  the recommended cutoffs for your elements before you run.
- Experimental MgO reference values used for comparison (not calculated
  here): lattice parameter A = 4.212 Å (room temperature), bulk modulus
  B ≈ 160 GPa, band gap ≈ 7.8 eV. Experimental LiF lattice parameter
  A ≈ 4.03 Å (room temperature), used in Lesson 4.

## About me

Ankon Kumar Bose — Ceramic & Metallurgical Engineering undergraduate at RUET,
Bangladesh. [ORCID](https://orcid.org/0009-0003-8209-9904) ·
[LinkedIn](https://www.linkedin.com/in/ankon-kumar-bose)


---

**📡 free trading signals — daily picks** → https://194-242-56-10.sslip.io/m/gh
