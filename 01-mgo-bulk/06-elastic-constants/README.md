# Lesson 8 — MgO elastic constants: how stiff is the crystal?

> New to a technical word here? See the [glossary](../../GLOSSARY.md).

**Status: complete (23 December 2026).** Settings come from
[Lesson 1](../01-convergence/README.md): ecutwfc = 90 Ry, ecutrho = 540 Ry,
SSSP PBE Efficiency pseudopotentials. Structure from
[Lesson 2](../02-vc-relax/README.md): PBE equilibrium A = 4.249 Å.
Every number below comes from an output file in this folder. Inputs use
`pseudo_dir = './pseudo'`; the raw outputs still show my own path from
when the calculations were run.

![MgO energy-volume curve](figures/energy_volume.svg)

## 1. Crystal structure first

Same rocksalt MgO as Lessons 1–3 and 6–7. This lesson uses two cells:

- The 2-atom primitive cell (`ibrav = 2`, Mg at (0, 0, 0), O at
  (0.5, 0.5, 0.5)) for the hydrostatic scan, exactly as in Lesson 1.
- The 8-atom conventional cubic cell (`ibrav = 0`, `nat = 8`) for the
  tetragonal and shear strains, because those strains are easiest to
  describe on cubic axes: Mg on the FCC positions (0, 0, 0),
  (0, 0.5, 0.5), (0.5, 0, 0.5), (0.5, 0.5, 0), and O on the same four
  positions shifted by 0.5 along x. `CELL_PARAMETERS angstrom` gives the
  cell vectors; `ATOMIC_POSITIONS crystal` gives fractional positions,
  so when I strain the cell the atoms move with it and the positions
  never change.

Elastic constants connect strain (how much I deform the cell) to stress
(how hard the crystal pushes back). A cubic crystal needs only three:
**C11** (resistance to stretching along one axis), **C12** (stress
appearing along the other axes when I stretch one), and **C44**
(resistance to shear — tilting the cell like pushing the top of a book
sideways). The bulk modulus is a combination, B = (C11 + 2·C12)/3.

## 2. Predict before running

Questions I set myself before running, with the mechanism to check
against the results:

- **Bulk modulus vs experiment (~160 GPa):** PBE gave a larger lattice
  than experiment in Lesson 2 (4.249 vs 4.212 Å), i.e. softer bonds, so
  B should come out *below* 160 GPa.
- **Pressure sign on compression:** at the PBE equilibrium pressure is
  ~0 by construction. Compressing 1% from there must give *positive*
  pressure — the cell pushes back out. (Positive pressure in QE means
  compressed, as Lesson 1's scan showed.)
- **C11 vs C12:** stretching along x lengthens Mg–O bonds directly,
  while C12 is only the sideways reaction. Direct bond stretching is
  the stiffer response, so expect C11 well above C12. Note C12 is the
  response along *one* transverse axis, not the sum of both.
- **C44:** shear mostly bends bond angles rather than stretching bonds,
  so expect it between the two: C12 < C44 < C11.

## 3. Inputs, explained

Two template inputs at the lesson root; the thirteen strained inputs
they generated are in [`inputs/`](inputs/), raw outputs in
[`outputs/`](outputs/).

`MgO_hydrostatic.in` — the Lesson 1 primitive-cell SCF with
`tstress = .true.` (the stress tensor is the measurement here) and
A = 4.249 Å. The scan changes only `A` and `prefix`:
A = 4.2065, 4.2278, 4.249, 4.2702, 4.2915 Å (±0.5%, ±1% around
equilibrium).

`MgO_conv.in` — the conventional cell. Differences from the primitive
template, each deliberate:

- `ibrav = 0` and a `CELL_PARAMETERS angstrom` card: I supply the cell
  vectors myself, which is what makes arbitrary strains possible. For
  the unstrained cube only the diagonal entries are 4.249; the rest
  are 0.
- `nat = 8` — count the positions you actually listed.
- K-grid 6×6×6, not 8×8×8 and not 2×2×2. The conventional cell has
  4× the volume, so it needs ~4× fewer k-points *in total*:
  512/4 = 128, i.e. about 5 per direction. 6×6×6 is safely above
  that; 2×2×2 (8 points) would be 64× fewer, far too coarse.
- Tetragonal strain δ: cell diagonal (4.249(1−δ), 4.249(1−δ),
  4.249(1+2δ)) for δ = ±0.005, ±0.01. Volume is unchanged to first
  order, so the bulk response cancels and only the shape response,
  C11 − C12, remains.
- Shear strain γ: the second cell vector tilts,
  (γ·4.249, 4.249, 0), for γ = ±0.005, ±0.01.

One sign convention to state before it bites: **QE's printed stress
has the opposite sign to the Cauchy stress** in elasticity textbooks.
Compressed cell, positive diagonal stress. Every formula below
carries that minus sign explicitly.

## 4. Run

PWSCF v.7.5, 4 MPI processes on my laptop (i7-8565U). The hydrostatic
points took 6–19 s each; the 8-atom conventional-cell runs took
about 1–3 minutes each. I did not edit thirteen inputs by hand. Each
scan is a loop over a template, changing only the strained quantity
and `prefix`, running each point sequentially — not through my `qe`
shell function (a personal shortcut on my laptop that backgrounds jobs;
if you do not have one, the plain `mpirun` commands below are all you
need), which would have started all of them at once on 4 cores. The snippets below are the ones I used
(template names as published here); they write the inputs in
[`inputs/`](inputs/) and the outputs beside them.

Hydrostatic scan — a shell loop with `sed` over `MgO_hydrostatic.in`:

```bash
for a in 4.2065 4.2278 4.249 4.2702 4.2915; do
  sed -e "s/A = 4.249/A = $a/" \
      -e "s/prefix = 'MgO_mod'/prefix = 'MgO_mod_$a'/" \
      MgO_hydrostatic.in > inputs/MgO_mod_$a.in
  mpirun -np 4 pw.x -in inputs/MgO_mod_$a.in > outputs/MgO_mod_$a.out
done
```

Tetragonal strain — a Python loop over `MgO_conv.in`, replacing the
whole `CELL_PARAMETERS` card:

```bash
python3 - << 'EOF'
import subprocess
text = open('MgO_conv.in').read()
for name, a, c in [('p010',4.2065,4.3340),('p005',4.2278,4.2915),
                   ('m005',4.2702,4.2065),('m010',4.2915,4.1640)]:
    cell = f"CELL_PARAMETERS angstrom\n  {a}  0.0  0.0\n  0.0  {a}  0.0\n  0.0  0.0  {c}\n"
    new = text.split('CELL_PARAMETERS')[0] + cell
    new = new.replace("prefix = 'MgO_mod'", f"prefix = 'MgO_tet_{name}'")
    open(f'inputs/MgO_tet_{name}.in','w').write(new)
    with open(f'outputs/MgO_tet_{name}.out','w') as out:
        subprocess.run(['mpirun','-np','4','pw.x','-in',f'inputs/MgO_tet_{name}.in'], stdout=out)
    print(name, 'done')
EOF
```

Shear strain — the same loop, tilting the second cell vector:

```bash
python3 - << 'EOF'
import subprocess
text = open('MgO_conv.in').read()
for name, s in [('p010',0.04249),('p005',0.021245),
                ('m005',-0.021245),('m010',-0.04249)]:
    cell = f"CELL_PARAMETERS angstrom\n  4.249  0.0  0.0\n  {s}  4.249  0.0\n  0.0  0.0  4.249\n"
    new = text.split('CELL_PARAMETERS')[0] + cell
    new = new.replace("prefix = 'MgO_mod'", f"prefix = 'MgO_shr_{name}'")
    open(f'inputs/MgO_shr_{name}.in','w').write(new)
    with open(f'outputs/MgO_shr_{name}.out','w') as out:
        subprocess.run(['mpirun','-np','4','pw.x','-in',f'inputs/MgO_shr_{name}.in'], stdout=out)
    print(name, 'done')
EOF
```

Reading the results back without the SCF iteration lines:

```bash
grep -H -E "^!|P=" outputs/MgO_mod_*.out
grep -A3 "total   stress" outputs/MgO_tet_*.out
grep -A3 "total   stress" outputs/MgO_shr_*.out
```

Analysis (parses `outputs/`, writes [`data/`](data/) CSVs and the
figures; paths are anchored to the script, so it runs from anywhere):

```bash
python3 scripts/analyse_elastic.py
```

The analysis script was written with AI assistance and checked
against the raw outputs; I am still learning Python. The
calculations and predictions are mine.

## 5. Check the result

### 5.1 Hydrostatic scan → bulk modulus

| A (Å) | V (Å³) | E (Ry) | P (kbar) |
|---|---|---|---|
| 4.2065 | 18.608 | −75.53804912 | +49.10 |
| 4.2278 | 18.892 | −75.53852430 | +23.71 |
| 4.249 | 19.178 | −75.53867975 | +0.53 |
| 4.2702 | 19.466 | −75.53853323 | −21.75 |
| 4.2915 | 19.759 | −75.53809614 | −42.75 |

Pressure is positive under compression and negative under expansion,
as predicted. At A = 4.249 Å pressure is +0.53 kbar, not exactly
zero: the true minimum sits slightly higher. A Birch–Murnaghan fit
of E(V) gives **B = 153.1 GPa**, equilibrium A₀ = 4.2491 Å
(consistent with Lesson 2's vc-relax), and B′ = 4.19. B is below the
experimental ~160 GPa, as predicted — PBE's larger lattice is a
softer lattice.

Sanity check on the conventional cell before straining it: unstrained
energy −302.15472491 Ry, i.e. −75.53868123 Ry per primitive cell,
matching the hydrostatic point at the same A to 1.5×10⁻⁶ Ry, with
pressure 0.02 kbar. Same crystal, same answer, two cell choices.

### 5.2 Tetragonal strain → C11 − C12

For strain (−δ, −δ, 2δ), elasticity gives
σ_zz − σ_xx = 3(C11 − C12)δ in Cauchy sign, so with QE's sign the
measured difference is −3(C11 − C12)δ:

| δ | σ_xx (kbar) | σ_zz (kbar) | σ_zz − σ_xx (GPa) |
|---|---|---|---|
| +0.01 | +20.47 | −31.50 | −5.197 |
| +0.005 | +9.95 | −16.68 | −2.663 |
| −0.005 | −8.39 | +19.91 | +2.830 |
| −0.01 | −16.15 | +42.52 | +5.867 |

The slope gives **C11 − C12 = 184.1 GPa**. Combined with
B = (C11 + 2·C12)/3 = 153.1 GPa:

- **C11 = 275.9 GPa**
- **C12 = 91.7 GPa**

C11 is about three times C12, as the bond-stretching argument
expected. (Born stability for a cubic crystal needs C11 − C12 > 0,
C11 + 2·C12 > 0 and C44 > 0 — all satisfied here.)

### 5.3 Shear strain → C44

For shear γ, σ_xy = C44·γ in Cauchy sign, −C44·γ in QE's sign:

| γ | σ_xy (GPa, QE sign) |
|---|---|
| +0.01 | −1.431 |
| +0.005 | −0.715 |
| −0.005 | +0.715 |
| −0.01 | +1.431 |

The slope gives **C44 = 143.1 GPa**, between C12 and C11 as
predicted: shear bends angles, cheaper than stretching bonds,
stiffer than the sideways reaction.

![Stress-strain slopes](figures/stress_strain.svg)

Summary (PBE): **B = 153.1, C11 = 275.9, C12 = 91.7, C44 = 143.1
GPa**, against experimental B ≈ 160 GPa. The pattern is the same one
running through these lessons: PBE geometry slightly too large,
stiffness slightly too soft, qualitative ordering right.

## 6. Common mistakes (all made while writing this lesson)

- `tprnfor = true` without dots. QE's parser accepts it and the
  result is identical, but `.true.` is the Fortran standard form and
  what a reader expects; new inputs here use the dots.
- Copying the primitive template and listing 8 positions while
  leaving `nat = 2`, `ibrav = 2` and no `CELL_PARAMETERS`. When the
  cell choice changes, `ibrav`, `nat`, the k-grid and the cell card
  change together — `diff` against the template shows whether they
  did.
- Scaling the k-grid per direction instead of in total: 4× cell
  volume means ~4× fewer k-points overall (≈5 per direction), not
  8/4 = 2 per direction.
- Forgetting the QE stress sign. If your C11 − C12 comes out
  negative, you have probably used the textbook formula on QE's
  sign-flipped stress.
- Launching a scan through a backgrounding shell function: five
  jobs at once on 4 cores. Sequential `mpirun` in the loop is the
  boring, correct choice.

## 7. Try it yourself

1. Predict, then test: repeat the hydrostatic scan with PBEsol
   (Lesson 2 extension settings). B should move toward 160 GPa —
   by how much?
2. Use only the ±0.5% points for C11 − C12 and C44. How much do the
   slopes move? That is your strain-range error bar.
3. From C11, C12, C44 compute the Voigt–Reuss–Hill shear modulus
   and Young's modulus, and compare with a handbook value for MgO.
   Which averaging bound is closer, and why might that be?

## Quick steps

- [ ] Hydrostatic: primitive cell, A = equilibrium ±0.5%, ±1%, `tstress = .true.`
- [ ] Fit E(V) (Birch–Murnaghan) → B, A₀; check A₀ against vc-relax
- [ ] Conventional cell check: energy = 4× primitive at the same A
- [ ] Tetragonal (−δ, −δ, 2δ): slope of σ_zz − σ_xx → C11 − C12 (mind QE's sign)
- [ ] Shear γ: slope of σ_xy → C44
- [ ] Solve C11, C12 from B and C11 − C12; check Born stability
