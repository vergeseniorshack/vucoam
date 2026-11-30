# Lesson 1: MgO bulk — cutoff and k-point convergence

> New to a technical word here? See the [glossary](../../GLOSSARY.md).

> Status: Complete (18 December 2026)
> Production settings chosen: `ecutwfc = 90 Ry`, `ecutrho = 540 Ry` (dual 6×),
> k-grid `8×8×8`. Every number below comes from an output file in this folder.

## 1. Crystal structure first

MgO crystallises in the rocksalt structure (space group Fm-3m, No. 225).
Every Mg is surrounded by six O neighbours in an octahedron, and every O is
surrounded by six Mg. The conventional cubic cell contains 8 atoms
(4 Mg + 4 O), but the primitive cell contains only 2 atoms (1 Mg + 1 O) —
that is the cell used here, because a smaller cell means a faster calculation
for exactly the same crystal.

With `ibrav = 2` (FCC primitive cell) and experimental lattice parameter
A = 4.212 Å, Mg sits at crystal coordinates (0, 0, 0) and O at (0.5, 0.5, 0.5).
Check the nearest-neighbour distance yourself: a periodic image of O lies at
A(0, 0.5, 0), so the Mg–O distance is A/2 = 2.106 Å. The lattice parameter is
held fixed in this lesson; Lesson 2 (vc-relax) will relax it and compare with
experiment.

## 2. Predict before you run

Predictions recorded before running (honest versions, including the gaps):

- Energy decreases as the cutoff and k-grid increase: a larger basis
  and denser sampling can only lower the variational total energy.
  *Why:* raising `ecutwfc` only adds plane waves (|k+G|² ≤ ecutwfc in Rydberg atomic units, QE's units —
  equivalently ħ²|k+G|²/2m ≤ E_cut) to the
  basis, so by the variational principle the energy can only fall, then
  plateau. Denser k-sampling approximates the Brillouin-zone integral better,
  so energy usually falls too — but k-point convergence is not variational,
  and small non-monotonic wiggles are allowed.
- Which element sets the harder cutoff? The one whose pseudopotential
  has the sharper features — here oxygen, as the scan shows.
  *Answer:* oxygen. Compact O 2p states are spread out in reciprocal space and
  need high-G plane waves. Pseudopotential headers: O wfc_cutoff ≈ 46.6 Ry,
  Mg ≈ 13.0 Ry.

Pass criterion: successive total-energy change **< 1 meV/atom**, confirmed by
the next step also passing. For this 2-atom cell that is < 2 meV/cell
= 1.47×10⁻⁴ Ry. ΔE (meV/atom) = (E − E_previous) × 13605.7 / 2.
Pressure is tracked alongside energy in every scan: energy convergence and
stress convergence are different questions, and vc-relax trusts the stress.

## 3. Input, explained

Folder layout — one template input, one script, everything else generated
or organised:

```text
01-convergence/
  README.md                  this lesson
  MgO.in                     the ONE template input (edit pseudo_dir)
  scripts/convergence_scan.py  generates inputs, runs, parses, plots
  data/convergence_results.csv every scan point, parsed from outputs/
  figures/                   convergence graphs (SVG)
  outputs/                   raw pw.x outputs (evidence for every number)
  generated/                 scan inputs, recreated by the script (not committed)
```

Template input `MgO.in`:

```text
&CONTROL
    verbosity = 'high'
    outdir = './MgO/'
    pseudo_dir = './pseudo'
    prefix = 'MgO_30wfc'
    tprnfor = .true.
    tstress = .true.
    calculation = 'scf'
/
&SYSTEM
    ibrav = 2
    A = 4.212
    nat = 2
    ntyp = 2
    ecutwfc = 30
    ecutrho = 560
    occupations = 'fixed'
/
&ELECTRONS
    conv_thr = 1.0d-8
    mixing_beta = 0.7
/
ATOMIC_SPECIES
    Mg 24.305 Mg.pbe-n-kjpaw_psl.0.3.0.UPF
    O 15.999 O.pbe-n-kjpaw_psl.0.1.UPF
K_POINTS automatic
    8 8 8 0 0 0
ATOMIC_POSITIONS crystal
    Mg 0.0 0.0 0.0
    O 0.5 0.5 0.5
```

Line-by-line essentials:

- `calculation = 'scf'` — single-point energy at fixed geometry; the workhorse
  of convergence tests. `etot_conv_thr`/`forc_conv_thr` do nothing here.
- `pseudo_dir` — change this to your own SSSP PBE Efficiency folder.
  Pseudopotentials are named, not redistributed in this repo.
- `tprnfor` / `tstress` — print forces and stress. Forces should be zero by
  symmetry (a free sanity check); stress need not be zero at the experimental
  lattice parameter.
- `ibrav = 2`, `A = 4.212` — FCC primitive cell, experimental lattice
  parameter in Ångström.
- `occupations = 'fixed'` — correct for insulating MgO; no smearing.
  With no `nbnd`, only occupied bands are kept (8 valence electrons,
  4 Kohn–Sham states), so no band gap can be read from these outputs.
- `conv_thr = 1.0d-8` — tight enough that SCF noise cannot pollute
  meV-scale energy differences.

Scan design — **one variable at a time**:

1. `ecutwfc` = 30–100 Ry, k-grid fixed 8×8×8, `ecutrho` fixed at 560 Ry
   (high enough not to contaminate the scan).
2. `ecutrho` = 360, 540, 720, 900 Ry (duals 4×, 6×, 8×, 10×) at
   `ecutwfc = 90 Ry`, 8×8×8.
3. k-grid 4×4×4 → 12×12×12 at `ecutwfc = 90 Ry`, `ecutrho = 540 Ry`.

## 4. Run it

PWSCF v.7.5, 4 MPI processes on a laptop (i7-8565U, 16 GB). One SCF run
takes roughly 5-15 s. Instead of hand-copying inputs, one Python script
generates every scan point from the template, changing only one variable
at a time:

```bash
python3 scripts/convergence_scan.py            # generate 17 inputs in generated/
python3 scripts/convergence_scan.py --run      # generate + run pw.x + analyse
python3 scripts/convergence_scan.py --analyse  # parse outputs/ -> CSV + figures
```

The script substitutes only `prefix`, `ecutwfc`, `ecutrho` and the
`K_POINTS` line, and removes `verbosity`. Verify it yourself: generate the
inputs and `diff` any two — only the intended lines may change. A generator
with a wrong substitution makes seventeen wrong files as fast as seventeen
right ones. (The original scans were run with an equivalent bash
`for` loop + `sed`; the script reproduces those inputs exactly.)

## 5. Check your result

### 5.1 ecutwfc scan (ecutrho = 560 Ry, 8×8×8)

| ecutwfc (Ry) | E (Ry) | ΔE (meV/atom) | P (kbar) | wall time |
|---|---|---|---|---|
| 30 | −75.47391149 | — | −337.81 | 5.5 s |
| 40 | −75.53441291 | −411.6 | +12.09 | 11.4 s |
| 50 | −75.53678336 | −16.1 | +42.34 | 7.1 s |
| 60 | −75.53719199 | −2.8 | +39.48 | 12.2 s |
| 70 | −75.53787109 | −4.6 | +40.22 | 10.1 s |
| 80 | −75.53816284 | −2.0 | +41.84 | 5.8 s |
| 90 | −75.53820409 | −0.28 | +42.39 | 11.2 s |
| 100 | −75.53821999 | −0.11 | +41.99 | 15.7 s |

Energy fell monotonically, as the variational argument requires. The huge
30→40 Ry step is oxygen's basis becoming adequate. Steps then shrank
non-smoothly (2.8, then 4.6 meV/atom) because FFT grids and plane-wave
shells change in discrete jumps — hence the two-successive-steps rule.
Criterion first met at 80→90 Ry, confirmed at 90→100 Ry.
**Production: ecutwfc = 90 Ry** — far above the 46.6 Ry header suggestion.
Suggested cutoffs are starting points, not convergence.

Pressure lesson: P = −338 kbar at 30 Ry is unphysical Pulay stress
(the artificial pressure that appears when the plane-wave basis is too
small to describe the crystal) from the
incomplete basis. P still swings by ~3 kbar between 50 and 60 Ry
(42.34 → 39.48 kbar) and only settles within ~0.4 kbar of +42 kbar at
90–100 Ry — stress converges more slowly than energy. Positive
pressure at the experimental lattice means the cell wants to expand — PBE's
equilibrium lattice parameter is larger than 4.212 Å. Lesson 2 measures by
how much.

![ecutwfc convergence](figures/ecutwfc.svg)

Sanity checks: forces exactly 0 by symmetry; 29 irreducible k-points
(the symmetry-unique k-points QE actually computes; the rest are
copies by symmetry) from
the 8×8×8 grid; SCF accuracy ~5×10⁻¹⁰ Ry.

### 5.2 ecutrho scan (ecutwfc = 90 Ry, 8×8×8)

| ecutrho (Ry) | dual | E (Ry) | P (kbar) | wall time |
|---|---|---|---|---|
| 360 | 4× | −75.53819754 | 42.37 | 6.3 s |
| 540 | 6× | −75.53820321 | 42.37 | 7.0 s |
| 720 | 8× | −75.53820280 | 42.40 | 13.8 s |
| 900 | 10× | −75.53820174 | 42.40 | 13.9 s |

Total spread across the four points above: 0.039 meV/atom (0.045 including
the 560 Ry anchor from the ecutwfc scan) — already converged at dual 4×.
Note `ecutrho` is 4–10× *larger* than `ecutwfc`; what converged immediately
is the dual ratio, because 4× already represents the smooth |ψ|² density
and higher duals only refine the PAW augmentation charges and the
real-space XC grid. The tiny upticks at 720/900 Ry are normal: `ecutrho`
is not strictly variational. **Production: ecutrho = 540 Ry (dual 6×)** — one step of
safety margin at half the cost of 8×.

![ecutrho convergence](figures/ecutrho.svg)

### 5.3 k-point scan (ecutwfc = 90 Ry, ecutrho = 540 Ry)

| k-grid | E (Ry) | ΔE (meV/atom) | P (kbar) | wall time |
|---|---|---|---|---|
| 4×4×4 | −75.53726950 | — | 43.14 | 4.4 s |
| 6×6×6 | −75.53817566 | −6.16 | 42.39 | 5.9 s |
| 8×8×8 | −75.53820321 | −0.19 | 42.37 | 13.1 s |
| 10×10×10 | −75.53820444 | −0.008 | 42.79 | 9.9 s |
| 12×12×12 | −75.53820452 | −0.0005 | 42.89 | 18.3 s |

Monotonic, no wiggle: an insulator with smooth bands converges fast in
k-space. Two ways to judge a point, kept consistent in the CSV: the
*successive step* (E_n − E_{n−1}, the two-step rule above) and the
*backward error* vs the densest run (E_n − E_last, what the plots show).
By backward error 6×6×6 is already within 0.20 meV/atom of 12×12×12 —
just as ecutwfc = 80 Ry is within 0.39 meV/atom of 100 Ry — but neither
passes the two-successive-steps rule at that point (4→6 is −6.16;
70→80 is −2.0 meV/atom). **Production: 8×8×8**, the first grid that
passes the step rule with a safety margin for vc-relax stress.

![k-point convergence](figures/kpoints.svg)

**Lesson 1 verdict:** ecutwfc = 90 Ry, ecutrho = 540 Ry, 8×8×8,
E = −75.53820321 Ry, P = +42.37 kbar at A = 4.212 Å.

## 6. Common mistakes (actually made here)

- Changing two things at once. If `ecutwfc` and `ecutrho` always move
  together (e.g. ecutrho = 8×ecutwfc), you cannot tell which one the energy
  was sensitive to. Isolate variables; test `ecutrho` separately.
- Filename case: QE tried to open `Mgo.in`; the file was `MgO.in`. Linux is
  case-sensitive — `ls *.in` before scripting.
- A stray `/` after `ATOMIC_SPECIES`: namelists end with `/`, cards do not.
- Using `${e}` outside its `for` loop: the variable is empty there, so the
  shell looked for a file literally named `mgo_ecut.out`.
- Trusting the pseudopotential header cutoff as "converged" (46.6 Ry vs the
  90 Ry actually needed), and declaring convergence from one small step.

## 7. Try it yourself

1. Repeat one cutoff point with a much coarser k-grid (e.g. 2×2×2). How
   large is the energy error, and why is a coarse grid especially risky for
   a small primitive cell?
2. Repeat the 90 Ry point with SSSP PBE *Precision* pseudopotentials.
   How much do E and P move? (Different pseudopotential, different absolute
   energy — compare differences, not absolutes.)
3. Predict, then test: at `ecutwfc = 30 Ry`, what happens to P if you raise
   only `ecutrho`? Does the Pulay stress care?
