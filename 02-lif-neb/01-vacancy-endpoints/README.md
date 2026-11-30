# Lesson 4 — LiF vacancy endpoints: the two pictures before a hop

> New to a technical word here? See the [glossary](../../GLOSSARY.md).

**Status: complete (20 December 2026).** New material, new functional:
Lessons 1–3 used PBE on MgO; this lesson switches to **PBEsol** on LiF,
because PBEsol usually gives lattice parameters closer to experiment for
solids, and the next lesson (NEB) needs a realistic cell. A functional
change between lessons must never be silent, so it is stated here and in
every input: `pseudo_dir` points at the SSSP PBEsol Efficiency set.
Change `pseudo_dir` in the inputs to your own path.

Goal: build a LiF supercell with one lithium vacancy, relax it, then
relax the same cell with the vacancy moved to a neighbouring Li site.
Those two relaxed structures are the **endpoints** for the migration
barrier in Lesson 5. Endpoint 1 is the picture before a Li hop,
endpoint 2 the picture after it.

## 1. Crystal structure first

LiF is rocksalt, same structure as MgO (Fm-3m, No. 225): primitive cell
2 atoms, Li at (0,0,0), F at (0.5,0.5,0.5) in crystal coordinates
(`ibrav = 2`). Experimental lattice parameter A ≈ 4.03 Å, so the Li–F
nearest-neighbour distance is A/2 ≈ 2.02 Å and each Li sits in an
octahedron of 6 F.

A vacancy needs a supercell, otherwise the vacancy interacts strongly
with its own periodic images. We use a 2×2×2 repeat of the primitive
cell: 16 atoms (Li8F8). Removing one Li leaves 15 atoms. The two
endpoints differ only in *which* Li is removed: site 0 for endpoint 1,
a neighbouring Li site (2.833 Å away, the Li–Li nearest-neighbour
distance A/√2) for endpoint 2. By symmetry the two relaxed endpoints
must have identical energy — that equality is our construction check.

Pseudopotentials (SSSP PBEsol Efficiency, ultrasoft this time, not PAW —
two pseudopotential families; ultrasoft usually needs a lower wavefunction
cutoff but a larger density cutoff, PAW the reverse):
`li_pbesol_v1.4.uspp.F.UPF` (3 valence electrons — the dense Li 1s is in
valence) and `f_pbesol_v1.4.uspp.F.UPF` (7 valence electrons). Total
10 valence electrons, 5 occupied bands.

## 2. Predict before running

Three predictions were recorded before any LiF input was run:

1. **Which element is harder?** Prediction: Li, because its 1s is dense
   and in valence. The pseudopotential header supports the mechanism
   (1s in valence), but the convergence scan below only tests the pair
   together, so this stays *header-supported, not proven*.
2. **PBEsol lattice vs experiment (4.03 Å)?** Prediction: slightly
   bigger, by analogy with PBE on MgO. **Wrong** — see §4.
3. **When Li is removed, do the six F neighbours move in or out, and by
   how much?** Prediction: inward, ~0.03 Å, pulled by charge density.
   **Wrong, in the opposite direction** — see §6.

## 3. Convergence first (do not reuse MgO settings)

New elements, new pseudopotentials, new functional: MgO's 90/540 Ry
settings mean nothing here. Template `LiF.in` (A = 4.03 Å, 8×8×8)
generates all scan points via `scripts/convergence_scan.py`; raw
outputs are in `outputs/`, parsed results in
`data/convergence_results.csv`. Same pass rule as Lesson 1: energy
change < 1 meV/atom for two successive steps.

**ecutwfc** (ecutrho = 640 Ry fixed, 8×8×8):

| ecutwfc (Ry) | E (Ry) | step (meV/atom) | P (kbar) |
| ---: | ---: | ---: | ---: |
| 30 | −63.14321684 | — | −166.91 |
| 40 | −63.15996189 | −113.9 | −17.14 |
| 50 | −63.16018457 | −1.52 | −11.49 |
| 60 | −63.16022025 | −0.24 | −11.52 |
| 70 | −63.16023742 | −0.12 | −12.85 |
| 80 | −63.16027347 | −0.25 | −12.95 |

Criterion met at 50→60, confirmed 60→70: **production ecutwfc = 60 Ry**,
much softer than MgO's 90 Ry because these are ultrasoft
pseudopotentials, not PAW. Note the pressure: converged P ≈ −12 kbar at
A = 4.03 Å. Negative pressure means the cell wants to *contract* —
PBEsol's equilibrium lattice is smaller than experiment, opposite to
PBE on MgO (+42 kbar, expansion). The sign of the converged pressure
already told us prediction 2 was wrong, before the vc-relax ran. Stress
also converges slower than energy (−11.5 kbar at 60 Ry vs −13.0 at
80 Ry) and not monotonically (−17.1, −11.5, −11.5, −12.9, −13.0 kbar
from 40 to 80 Ry; the k-grid scan shows the same kind of fluctuation,
so pressure at this level carries ~1–2 kbar of numerical noise);
that uncertainty shifts A by only ~0.003 Å, recorded
here honestly rather than hidden.

**ecutrho** (ecutwfc = 60 Ry, 8×8×8): 360 Ry → −63.16021832,
480 Ry → −63.16022044, 640 Ry → −63.16022025. Spread 0.014 meV/atom —
already converged at dual 6×. **Production ecutrho = 480 Ry (dual 8×)**
for safety margin, the usual ultrasoft pattern: soft wavefunction
cutoff, larger density dual.

**k-points** (60/640 Ry): 4×4×4 → −63.16008540,
6×6×6 → −63.16021884, 8×8×8 → −63.16022025, 10×10×10 → −63.16022028.
Steps: −0.91, −0.010, ~0 meV/atom. **6×6×6 is converged** for the
primitive cell. (The 15-atom supercell below uses 4×4×4: doubling
the real-space cell halves the reciprocal vectors, so a 3×3×3 grid
on the supercell matches the converged 6×6×6 on the primitive cell,
and 4×4×4 on the supercell matches 8×8×8 — a safety margin.)

**Production settings: ecutwfc = 60 Ry, ecutrho = 480 Ry** (k-grid:
6×6×6 converged; the vc-relax below kept 8×8×8 for stress margin).

## 4. vc-relax: the PBEsol lattice

`LiF_vr.in` — same pattern as Lesson 2: `calculation = 'vc-relax'`,
60/480 Ry, 8×8×8 (kept denser than the converged 6×6×6 for stress
safety; it costs seconds), `press_conv_thr = 0.5` kbar.

Result (`outputs/LiF_vr.out`, 3 BFGS moves — 4 optimisation SCF
evaluations, pressures −12.20 → −7.83 → −1.33 → +0.03 kbar — plus a
final SCF at +0.01 kbar, 5 SCF runs total, 7.1 s wall): final volume
108.5069 a.u.³ = 16.07907 Å³, so A = (4V)^⅓ with V in Å³ gives
**4.007 Å**, final pressure
+0.01 kbar, final energy −63.16029989 Ry. That is −0.023 Å (−0.58%)
versus experimental 4.03 Å: PBEsol overbinds LiF slightly, opposite
sign to PBE on MgO (+0.88%). Prediction 2 ("slightly bigger") was
wrong; the pressure sign in §3 was the tell. Lesson: read the sign of
the converged pressure before predicting the relaxed lattice.

All structures below use this relaxed lattice.

## 5. Supercell and vacancy: script route

`scripts/make_supercell.py` does the whole construction reproducibly:

1. `read("LiF_vr.out", index=-1)` — the **last** frame of the vc-relax
   output, i.e. the relaxed structure. Without `index=-1` you get every
   BFGS step as a trajectory, and tools that show "phase 1" hand you
   the *unrelaxed* first frame (one of the mistakes in §7).
2. Verify: 2 atoms, cell lengths 2.833 Å. Then `repeat((2, 2, 2))` →
   16 atoms, Li8F8, cell lengths 5.666157 Å, angles 60°. Verify again.
   **Count atoms after reading, never from the table you see** — a CIF
   can store symmetry-unique sites plus symmetry operations, so the
   visible table and the real atom count differ (16 visible sites
   expanded to 64 atoms in one attempt here).
3. Save the 16-atom supercell CIF *before* deleting anything
   (`del` mutates the object), print the symbols, then
   `del supercell[0]` → 15 atoms, F8Li7: endpoint 1.
4. Write the vacancy CIF and a draft QE input with
   `format="espresso-in"`. The `pseudopotentials` dictionary argument
   is required; without it ASE raises `KeyError: 'F'`. The draft is
   only a structure carrier: empty namelists, `K_POINTS gamma`, no
   cutoffs. Every setting must be edited in by hand (§6) — an
   ASE-generated input contains defaults you did not choose.

`scripts/make_endpoint2.py` is identical except `del supercell[2]`:
index 2 is a Li at 2.833 Å from index 0 (checked by printing all
distances from atom 0 with `get_distances(..., mic=True)` — six F at
2.003 Å, six Li at 2.833 Å, one Li at 4.007 Å, exactly the rocksalt
neighbour shells). Endpoint 2 = vacancy at the neighbouring site, Li
back at site 0: the picture after that Li hops into the vacancy.

Both scripts read `LiF_vr.out` from, and write CIFs/inputs to, the
current directory — run them alongside `LiF_vr.out` (here it lives in
`outputs/`, so copy it next to the scripts or adjust the path).

The CIF files these scripts generate are collected in `structures/`
(`LiF_relaxed_final.cif`, `LiF_supercell16.cif`, `LiF_vacancy.cif`,
`LiF_vacancy2.cif`) so you can open them in VESTA and see each stage —
relaxed primitive cell, 16-atom supercell, and the two 15-atom vacancy
endpoints — without running anything first.

## 6. Relaxing the endpoints: the charged vacancy

First attempt removed a neutral Li atom. It crashed:

```
WARNING: integrated charge = 76.60000000, expected = 77.00000000
Error in routine electrons (1): charge is wrong: smearing is needed
```

Count the electrons: 7 Li × 3 + 8 F × 7 = **77, odd**.
`occupations = 'fixed'` fills bands with exactly 2 electrons; 77
cannot fill whole bands. The physical defect is a **Li⁺ vacancy**, and
getting its charge right is the lesson. The perfect 16-atom cell has
80 valence electrons (8 Li⁺ with 2 each + 8 F⁻ with 8 each). Removing
one Li⁺ removes **2 electrons** — its 2s electron stays behind on
F⁻ — leaving 78 electrons against 77 units of nuclear valence
charge. In QE, `tot_charge = ΣZ_val − N_elec = 77 − 78 = -1`, and
78 electrons fill 39 closed-shell bands. So both endpoint inputs set
`tot_charge = -1`.

**Correction (20 Dec 2026, external audit):** the first version of
this lesson set `tot_charge = 1` — the sign was wrong (mentor error).
That ran 76 electrons: a Li⁺ vacancy **plus two holes in the F 2p
band**, not the physical vacancy. It still converged and the
endpoints still matched, which is why it survived until an audit
cross-checked the electron count and noticed the Lesson 5 smearing
shift. The endpoints were rerun with `tot_charge = -1` (on AWS,
QE v.7.6, 8 cores; the published inputs use the generic
`pseudo_dir = './pseudo'`, while the raw output logs still show the
AWS path `/home/ubuntu/pseudo/...` from the actual run) and every number
below is from the corrected outputs. With the correct charge the
cell is a true wide-gap insulator and `occupations = 'fixed'`
converges cleanly in under a minute per endpoint. Honest scope note: a periodically repeated charged
cell needs finite-size corrections for quantitative defect formation
energies; that is beyond this lesson, whose goal is endpoint geometry
and the Lesson 5 barrier, where both endpoints (and images) carry the
same charge.

Endpoint settings (`LiF_vacancy.in`, `LiF_vacancy2.in` — `diff` shows
they differ only in `prefix` and atomic positions):
`calculation = 'relax'` (cell fixed at the relaxed lattice; vc-relaxing
the charged vacancy cell carries about +99 kbar of pressure, so
vc-relax would expand the cell around the defect instead of keeping the
bulk lattice), 60/480 Ry,
4×4×4 k-grid, `tot_charge = -1`, `forc_conv_thr = 1.0d-5`,
`etot_conv_thr = 1.0d-6`. SCF needed gentler mixing than bulk:
`conv_thr = 1.0d-7`, `mixing_beta = 0.2`, `mixing_mode = 'local-TF'`
(a gentler charge-mixing scheme that helps charged cells converge)
(see mistakes). ASE's empty `&CELL`/`&FCP`/`&RISM` namelists were
deleted: relax does not change the cell, and FCP (constant-potential
electrochemistry) and RISM (implicit solvent) are lines nobody here can
explain yet — unexplained lines do not belong in a teaching input.

Results:

| | Endpoint 1 | Endpoint 2 |
| --- | ---: | ---: |
| Final energy (Ry) | −490.37830130 | −490.37830135 |
| Final total force (Ry/Bohr) | 0.000005 | 0.000022 |
| BFGS steps (SCF cycles) | 6 (8) | 7 (10) |
| Wall time (AWS, 8 cores, QE v.7.6) | 39s | 48s |

Energy difference: 0.00000005 Ry = **0.0007 meV** — numerical noise.

Footnote: endpoint 2's output prints `history already reset at
previous step: stopping` before its final SCF — force noise
(SCF correction ~1e-4 Ry/Bohr at conv_thr = 1.0d-7) in the flat
minimum. It is not a failure: gradient error 8.9e-6 Ry/Bohr is
below forc_conv_thr, and the energy matches endpoint 1.
The symmetry check passes: both endpoints are the same physical
structure with the vacancy at equivalent sites, built correctly.

> **Warning for Lesson 5 (atom order):** rows 1–2 of the two endpoint
> inputs are swapped. In `LiF_vacancy.in` row 1 is F (−2.0033, 2.0033,
> 2.0033) and row 2 is Li (−2.0033, 2.0033, 0.0000); in
> `LiF_vacancy2.in` row 1 is Li (0, 0, 0) and row 2 is that same F.
> Rows 3–15 match one-to-one. `neb.x` interpolates row by row, so
> feeding the final coordinates straight in would pair an F with a Li.
> When building `LAST_IMAGE`, swap lines 1 and 2 of endpoint 2 so
> row 1 maps F → F (only the 0.075 Å relaxation) and row 2 maps
> Li → Li (the 2.833 Å hop into the vacancy).

**The F neighbours moved outward, not inward.** In endpoint 1 the six F
around the vacancy sit 2.078 Å from the empty site, up from 2.003 Å
(+0.075 Å); every other atom is unmoved. Prediction 3 (inward,
0.03 Å) was wrong in direction and size. Mechanism, as balance of
forces: each neighbouring F⁻ sits between the vacancy on one side and
a Li⁺ on the other. Before removal, both Li⁺ attract it and the pulls
balance. After removal, the remaining Li⁺ pulls it outward, and the
other five F⁻ push it away — both effects point outward. Lesson: at a
defect, ask what forces *remain* after removal, not what the removed
ion used to do.

## 7. Common mistakes (all actually made)

1. **Invented pseudopotential filenames.** Copied the MgO PAW naming
   pattern (`Li.pbe-n-kjpaw...`) for files that do not exist and are
   the wrong functional. Filenames come from `ls`, never pattern memory.
2. **Copied values from MgO**: `ecutrho = 560`, and `A = 4.212` in the
   first vc-relax draft. Every copied number is a claim; check it.
3. **Silent k-grid change** (8×8×8 → 6×6×6 "to save compute") before
   any evidence it was converged. It turned out 6×6×6 *is* converged —
   but the k-check had to prove it first.
4. **VESTA site-count trap**: a 2×2×2 transform of the conventional
   cell showed 16 rows in the table but stored 16 symmetry-unique sites
   plus operations = 64 atoms. Verify by reading the file back and
   counting (ASE: `len(atoms)`, formula, cell lengths).
5. **Trajectory CIF trap**: converting `LiF_vr.out` without selecting
   the last frame wrote all five BFGS steps; VESTA showed Phase 1, the
   unrelaxed structure, and transformed that. Python route:
   `index=-1`. CLI route: `ase convert LiF_vr.out out.cif
   --image-number -1`. (The mentor first gave `@-1`, which is
   `ase gui` syntax and is silently ignored by `ase convert` — mentor
   error, owned.)
6. **Python pasted into zsh** (twice): `zsh: parse error`,
   `zsh: number expected`. If it has `=` and brackets and no `$`, it is
   Python — write the file first, run `python3 file.py` second.
7. **Neutral vacancy crash, then the wrong charge sign** (§6): odd
   electron count first; then `tot_charge = 1` instead of `-1`,
   which simulated a vacancy plus two F 2p holes and caused the
   SCF charge-sloshing blamed on other things in Lesson 5. Count
   valence electrons *and* the sign of `ΣZ_val − N_elec` before
   running any defect cell.
8. **Davidson crash, then a "successful" non-converged run.** With
   bulk mixing settings the charged cell hit
   `Error in routine cdiaghg: S matrix not positive definite`.
   Switching to `diagonalization = 'cg'` avoided the crash but the SCF
   stalled, hit the iteration limit after 23m 42s, and QE printed
   `JOB DONE` anyway. **JOB DONE does not mean converged** — check
   `bfgs converged` and the final force. The real fix was gentler
   mixing (`mixing_beta = 0.2`, `mixing_mode = 'local-TF'`), back on
   Davidson: 8 minutes (on the laptop), converged.
9. **Swapped prefixes**: the endpoint-2 prefix was typed into endpoint
   1's file and vice versa. Caught by reading both files side by side;
   `grep prefix LiF_vacancy.in LiF_vacancy2.in` is the one-line check.
   A wrong prefix silently overwrites the other endpoint's `.save`.

## 8. Try it yourself

1. Remove a *far* Li instead (index 14, 4.007 Å from site 0), relax,
   and predict the energy before running. Then explain why this is not
   a valid NEB endpoint pair with endpoint 1 even if the energy matches.
2. Rerun endpoint 1 with `mixing_beta = 0.4` and no `local-TF`. Does it
   crash, stall, or converge? Record which, and why the charged cell
   is harder to converge than bulk.
3. Test the harder-element prediction properly: converge Li and F
   cutoffs separately (e.g. in Li metal and F2, or via SSSP
   recommendations) and compare with the header-supported claim in §2.
4. Estimate the vacancy formation energy from these endpoints and a Li
   reservoir of your choice — then list every correction (charged-cell
   finite size, potential alignment, chemical potential) that makes
   that number not yet publishable.

## Quick steps

- [ ] Convergence scan from `LiF.in` (template + script), one variable
      at a time; production 60/480 Ry, 6×6×6 converged (vc-relax kept
      8×8×8 for stress margin).
- [ ] vc-relax from A = 4.03 Å → A = 4.007 Å; check pressure sign first.
- [ ] `make_supercell.py`: read last frame (`index=-1`), verify counts,
      repeat 2×2×2, save 16-atom CIF, delete Li index 0.
- [ ] `make_endpoint2.py`: same, delete neighbouring Li index 2.
- [ ] Edit both drafts: relax, 60/480, 4×4×4, `tot_charge = -1`,
      gentle mixing; delete unexplained namelists; check prefixes.
- [ ] Run both endpoints; verify `bfgs converged`, final forces, and
      equal energies (here: within 0.001 meV).
- [ ] Measure the F-neighbour displacement from the final coordinates.
