# Lesson 3 — MgO DOS/PDOS: anatomy right, gap wrong

> New to a technical word here? See the [glossary](../../GLOSSARY.md).

**Status: complete (18 December 2026).** Structure from
[Lesson 2](../02-vc-relax/README.md): A = 4.249 Å (PBE-relaxed), settings
from [Lesson 1](../01-convergence/README.md): ecutwfc = 90 Ry,
ecutrho = 540 Ry, SSSP PBE Efficiency pseudopotentials, 2-atom primitive
cell. Change `pseudo_dir` in the pw.x inputs to your own path.

![MgO DOS and PDOS](figures/dos_pdos.svg)

## 1. Crystal structure first

Same rocksalt primitive cell (Mg at (0,0,0), O at (0.5,0.5,0.5)), now at
the PBE equilibrium lattice parameter. No atoms move in this lesson; we
ask what the electrons are doing: which orbitals form the valence and
conduction bands, and how large is the gap?

## 2. Predict before running

Experimental MgO gap ≈ 7.8 eV. The prediction recorded before running was
"similar". It is wrong, for a reason that is core DFT theory:

- DFT guarantees the ground-state density and energy, not excitation
  energies. Kohn–Sham eigenvalues are auxiliary quantities.
- Even the exact functional's Kohn–Sham gap misses the derivative
  discontinuity Δxc of the fundamental gap.
- PBE's self-interaction error pushes occupied states up and unoccupied
  states down, squeezing the gap further.

> **Post-theory expectation** (after the explanation above, not the
> original prediction): PBE gap ≈ 4.5–5 eV, but DOS shape and
orbital character qualitatively right — O 2p valence top, Mg-derived
conduction bottom. **Energies wrong, anatomy right.**

## 3. Inputs, explained

Four steps, one shared `prefix = 'MgO_scf'` and `outdir = './MgO/'` —
that shared prefix is how each step finds the previous step's data in
`./MgO/MgO_scf.save/`.

1. `MgO_scf.in` — `calculation = 'scf'`, 8×8×8 k-grid,
   `occupations = 'fixed'` (insulator, no smearing). Converges the
   charge density.
2. `MgO_nscf.in` — differs from the scf input in exactly four lines
   (check with `diff`): `calculation = 'nscf'`, `nbnd = 16`
   (4 occupied + 12 empty bands — without empty bands there is no
   conduction DOS), `occupations = 'tetrahedra'`, denser 16×16×16
   k-grid (DOS is an integral over the Brillouin zone; it needs many
   k-points). The density is read, not updated.
3. `MgO_DOS.in` — `&DOS` namelist for `dos.x`: energy window
   −15 to +20 eV, `DeltaE = 0.01` eV, `fildos = 'MgO_dos'`.
   The window must cover the deep O 2s band (−11.8 to −10.2 eV) and
   enough conduction band above the minimum (9.85 eV).
4. `MgO_PDOS.in` — `&PROJWFC` namelist for `projwfc.x`, same window,
   `filpdos = 'MgO_pdos'` (note: **filpdos**, not fildos).

**No `degauss` anywhere in steps 3–4.** The tetrahedron method is used
only if the pw.x run used `occupations = 'tetrahedra'` *and* no
`degauss` is given to dos.x/projwfc.x; giving one switches to Gaussian
broadening, which smears states into the gap.

## 4. Run

```bash
time mpirun -np 4 pw.x -nk 4 -in MgO_scf.in  > MgO_scf.out
time mpirun -np 4 pw.x -nk 4 -in MgO_nscf.in > MgO_nscf.out
dos.x     < MgO_DOS.in  > MgO_DOS.out
projwfc.x < MgO_PDOS.in > MgO_PDOS.out
python3 scripts/plot_dos.py
```

Note dos.x/projwfc.x read the namelist from standard input (`<`), unlike
pw.x's `-in`. Runtimes on my laptop (i7-8565U): scf 12.14 s,
nscf 72.46 s (145 irreducible k-points (MgO is a direct-gap insulator at Γ and the
16×16×16 grid is Γ-centred, so the mesh contains the band extrema; a
shifted grid or an indirect-gap material can miss them in an nscf mesh)), dos.x 65.57 s, projwfc.x 5.40 s.
Raw outputs in [`outputs/`](outputs/), DOS data in [`data/`](data/).

## 5. Check the result

From `outputs/MgO_nscf.out` (all 145 k-points × 16 bands):

| Quantity | Value |
|---|---:|
| SCF total energy | −75.53867976 Ry |
| Valence-band maximum (band 4) | 5.3706 eV |
| Conduction-band minimum (band 5) | 9.8464 eV |
| **PBE Kohn–Sham gap** | **4.48 eV** |
| Experimental gap | ≈ 7.8 eV |

Checks that the DOS itself is sound:

- Integrated DOS reaches exactly 2.0 after the O 2s band and 8.0 at the
  valence top — all 8 valence electrons accounted for.
- DOS is exactly 0.0000 from 5.39 to 9.83 eV: a clean gap, no smearing
  tails (tetrahedra, no degauss).
- Orbital anatomy (integrated PDOS): deep band ≈ O 2s (1.56 of 2.0),
  valence top ≈ O 2p (5.19 of 6.0), conduction bottom Mg 3s/3p mix.
- Spilling parameter 0.0046: projections capture 99.5% of the states.
- Löwdin charges: Mg 1.135, O 6.828 (sum 7.963 ≈ 8). Versus valence
  counts Mg 2 / O 6 this is roughly Mg +0.86 / O −0.83 — strongly
  ionic, but not the formal +2/−2; projection charges are
  basis-dependent and should not be quoted as oxidation states.

**Trap:** the dos.x data header says `EFermi = 9.304 eV`. For an
insulator the Fermi level inside the gap is not physical; tetrahedra
placed it near the conduction band. The figure sets zero at the VBM
(5.3706 eV), which is the convention to state explicitly in any paper.

## 6. Common mistakes (all made while writing this lesson)

- Copying the Lesson 1 template carried the *first scan point* cutoffs
  (30/560 Ry) into both inputs. `diff` between related inputs exposes
  this class of error immediately.
- `nbnd = 16` added to the scf file instead of the nscf file.
- Energy window −10 to +10 eV would have missed nearly the entire O 2s band (−11.8 to −10.2 eV) and
  shown almost no conduction band. Choose the window from the
  eigenvalues, not by habit.
- `fildos` in the projwfc input (it is `filpdos`); misspelled
  broadening variables (`deguess`, `nguess`, `deguss`, `nguss`) —
  and the real fix was deleting those lines so tetrahedra apply.
- `dox.x` is not a program; it is `dos.x`.
- Missing newline after the final `/` of a namelist file
  (`cat` shows `/%` in zsh; bash shows no marker): dos.x/projwfc.x stop with "reading dos namelist".
  Fix: `echo >> file.in`.
- Filename case: `MgO_DOS.in` / `MgO_PDOS.in` are not `MgO_dos.in` /
  `MgO_pdos.in` on Linux.

## 7. Try it yourself

1. Add `degauss = 0.01` to `MgO_DOS.in` (note: dos.x `degauss` is in Ry, so 0.01 Ry ≈ 0.136 eV), rerun dos.x, and watch DOS
   tails appear inside the gap. How small does the apparent gap become?
2. Repeat the nscf with an 8×8×8 grid and compare the DOS peak shapes.
   Which features need the dense grid?
3. Shift the figure zero to EFermi = 9.304 eV instead of the VBM.
   Why would a reader misread the gap from that plot?

## Quick steps

- [ ] scf at relaxed A, production cutoffs, 8×8×8, fixed occupations
- [ ] nscf: same prefix/outdir, nbnd set, tetrahedra, dense k-grid
- [ ] `diff` scf vs nscf — only intended lines differ
- [ ] dos.x / projwfc.x via stdin, no degauss, window from eigenvalues
- [ ] Check integrated DOS = electron count; gap region exactly zero
- [ ] Plot with zero at VBM, stated explicitly; never quote the PBE gap
      as the material's gap
