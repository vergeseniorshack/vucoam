# Lesson 2 — MgO vc-relax: the PBE lattice parameter

> New to a technical word here? See the [glossary](../../GLOSSARY.md).

**Status: complete (18 December 2026).** Settings come from
[Lesson 1](../01-convergence/README.md): ecutwfc = 90 Ry, ecutrho = 540 Ry,
8×8×8 k-grid, SSSP PBE Efficiency pseudopotentials, 2-atom primitive cell
(`ibrav = 2`, `nat = 2`). Starting lattice parameter: experimental
A = 4.212 Å. Change `pseudo_dir` in `MgO_vr.in` to your own path.

## 1. Crystal structure first

Same rocksalt MgO primitive cell as Lesson 1: Mg at (0, 0, 0), O at
(0.5, 0.5, 0.5) in crystal coordinates. The primitive cell *is* the infinite
crystal under periodic boundary conditions, so relaxing its volume relaxes
bulk MgO. The 8-atom conventional cell would give the same lattice
parameter at roughly 4× the cost.

## 2. Predict before running

Lesson 1 ended with pressure P = +42.37 kbar at A = 4.212 Å. Pressure is a
slope, P = −dE/dV: positive pressure means the energy still falls as volume
grows, so vc-relax must expand the cell until P = 0. How far depends on
stiffness. With bulk modulus B ≈ 160 GPa for MgO:

- ΔV/V ≈ P/B = 4.2 GPa / 160 GPa ≈ 2.6%
- ΔA/A ≈ 2.6% / 3 ≈ 0.87%
- ΔA ≈ +0.037 Å, so A ≈ 4.25 Å

PBE typically underbinds slightly (lattice ~1% too large); LDA does the
opposite. Remember: **LDA small, PBE large.**

## 3. Input, explained

`MgO_vr.in` differs from the Lesson 1 template in exactly the ways
vc-relax requires:

- `calculation = 'vc-relax'`, new `prefix = 'MgO_vr'`
- `etot_conv_thr` / `forc_conv_thr` now matter (they do nothing in `scf`)
- `&IONS` with `ion_dynamics = 'bfgs'`
- `&CELL` with `cell_dynamics = 'bfgs'`, target `press = 0.0` kbar,
  `press_conv_thr = 0.5` kbar (0.5 kbar residual ≈ 0.0004 Å uncertainty
  in A — far below the ~0.04 Å effect being measured)
- Namelist order is fixed: `&CONTROL → &SYSTEM → &ELECTRONS → &IONS → &CELL`

Every line should be explainable by the person who wrote it. A line that
arrived as an editor suggestion (`cell_factor = 2.0` in an early draft —
it only pre-sizes FFT grids/memory for expected cell growth and changes no
physics) was deleted rather than kept unexplained.

## 4. Run

```bash
time mpirun -np 4 pw.x -nk 4 -in MgO_vr.in > MgO_vr.out
```

Runtime on my laptop (i7-8565U, 4 MPI processes): 27.75 s wall,
3 BFGS moves (4 optimisation SCF evaluations: P = 42.47 → 7.75 →
−0.23 → −0.07 kbar, the last with energy error 1.8×10⁻⁸ Ry) plus a
final SCF at the relaxed structure (P = 0.00 kbar) — 5 SCF runs total. Raw output:
[`outputs/MgO_vr.out`](outputs/MgO_vr.out).

## 5. Check the result

With `ibrav = 2` the output reports primitive vectors and volume, not a
single "A =" line. For the FCC primitive cell V = A³/4, so A = (4V)^⅓:

| Quantity | Value |
|---|---|
| Final volume | 19.17928 Å³ |
| Relaxed A = (4 × 19.17928)^⅓ | **4.249 Å** |
| Experimental A | 4.212 Å |
| Difference | +0.037 Å (+0.88%) |
| Final pressure | 0.00 kbar |
| Final energy | −75.53867977 Ry |
| Energy gain vs A = 4.212 Å | −3.24 meV/atom |

The estimate from Section 2 (+0.037 Å) matches the result (+0.037 Å):
pressure plus bulk modulus really does predict the relaxation. The cell
stayed cubic (final primitive vectors are the ideal FCC set), forces stayed
zero by symmetry, and the energy gain is small — the E(V) curve is shallow
near its minimum, which is why a 42 kbar pressure buys only 3.2 meV/atom.

## 6. Common mistakes (all made in this lesson's drafts)

- Missing `/` closing `&CELL` — namelists end with `/`, cards do not.
- `&CELL` placed before `&ELECTRONS`/`&IONS` — namelist order is fixed.
- Keeping a suggested line (`cell_factor`) without knowing what it does.
- Leaving the old `prefix` (`MgO_30wfc`) on a 90 Ry vc-relax input.
- Omitting `&CELL` entirely: QE defaults would run, but a default you did
  not choose is a hidden decision.

## 7. Try it yourself

1. Predict, before running: with LDA pseudopotentials, will A come out
   above or below 4.212 Å, and roughly by how much? Then test it.
2. Restart vc-relax from A = 4.249 Å. How many BFGS steps now, and why?
3. Estimate the bulk modulus from your own numbers: B ≈ P / (ΔV/V) using
   Lesson 1's pressure and this lesson's volume change. Compare with
   ~160 GPa.

## Quick steps

- Copy the converged template; change `calculation`, `prefix`, thresholds.
- Add `&IONS` and `&CELL` (in that order, each closed with `/`).
- Delete any line you cannot explain.
- Run, check `JOB DONE`, final pressure, and BFGS convergence.
- Extract A from the final volume: A = (4V)^⅓ for `ibrav = 2`.
- Compare with experiment and with your pre-run estimate.

## Extension: PBEsol (22 December 2026)

Later I repeated this vc-relax with PBEsol pseudopotentials
(SSSP PBEsol Efficiency), changing only `pseudo_dir`, the pseudopotential
filenames, and `prefix` (`MgO_vr_pbesol`). Cutoffs, k-grid, and starting
A = 4.212 Å stayed the same, so the comparison is fair.

My prediction before running: A between 4.20 and 4.22 Å, because PBEsol
is built to give better lattice parameters for solids than PBE.

Result: BFGS converged in 2 steps, final pressure -0.46 kbar, final
volume 18.74439 Å³, so A = (4 × 18.74439)^⅓ = **4.2167 Å**. That is
inside my predicted range and only +0.0047 Å above the experimental
4.212 Å, compared with PBE's 4.249 Å (+0.037 Å).

One trap I nearly fell into: `alat` in the output does not change during
vc-relax. It stays at the starting value (7.9595 a.u. = 4.212 Å), so
converting it directly gives the *starting* lattice, not the relaxed one.
What changes is the `CELL_PARAMETERS` vectors. At the start each FCC
primitive vector component is exactly 0.5 (half a face diagonal). In the
final coordinates they are 0.500563, because the whole cell expanded
slightly. The scale factor is 0.500563 / 0.5 = 1.001126, so
A = 4.212 × 1.001126 = 4.2167 Å. The volume gives the same answer:
A = (4 × 18.74439)^⅓ = 4.2167 Å.

Input: [`MgO_vr_pbesol.in`](MgO_vr_pbesol.in). Raw output:
[`outputs/MgO_vr_pbesol.out`](outputs/MgO_vr_pbesol.out).
Change `pseudo_dir` to your own path.
