# Lesson 6 — MgO band structure

> New to a technical word here? See the [glossary](../../GLOSSARY.md).

I am still learning DFT. In Lesson 3, my DOS gave a PBE gap of 4.48 eV,
but a DOS cannot say *where* in k-space the gap lives. This lesson
answers that question with a band structure along a chosen path through
the Brillouin zone.

![MgO band structure](figures/MgO_band_structure.svg)

The plot is generated from [`outputs/MgO_bands.dat`](outputs/MgO_bands.dat)
by [`scripts/plot_bands.py`](scripts/plot_bands.py). The script was
written with AI assistance and checked against the raw data; I am still
learning Python. Energies in the plot are shifted so the valence-band
maximum is at 0 eV.

## 1. Crystal structure first

MgO is rocksalt (face-centred cubic). I use the two-atom primitive cell
from the earlier MgO lessons: Mg at (0, 0, 0) and O at (1/2, 1/2, 1/2)
in crystal coordinates, with my PBE relaxed lattice parameter
A = 4.249 Å from Lesson 2. Nothing about the structure changes in this
lesson; only the k-points change.

## 2. Predict before running

The smallest gap should be at Gamma: the valence-band top (O 2p) and
the conduction-band bottom (Mg 3s) both reach their extrema there in
rocksalt MgO, making the gap direct.

## 3. Inputs, explained

The three input files are kept in this folder, exactly as I ran
them, so the link between input, output and lesson text is preserved:

1. [`MgO.in`](MgO.in) — the SCF run. It uses the Lesson 1
   production settings: ecutwfc = 90 Ry, ecutrho = 540 Ry and an
   8×8×8 k-grid at A = 4.249 Å. This run makes the charge density.
2. [`MgO_bands.in`](MgO_bands.in) — the same cell and
   cutoffs, but `calculation = 'bands'`, `nbnd = 12`, and
   `K_POINTS crystal_b` with the path Gamma -> X -> W -> Gamma -> L,
   20 intervals per segment (81 k-points in total). It must use the
   same `prefix` and `outdir` as the SCF, because it reads the SCF
   charge density and only diagonalises at the path k-points.
3. [`MgO_bandsx.in`](MgO_bandsx.in) — the small
   `bands.x` post-processing input that writes
   `outputs/MgO_bands.dat`, the file the plot script reads.

Update `pseudo_dir` in the inputs to your own pseudopotential folder
before running.

## 4. Run it

```bash
pw.x < MgO.in > outputs/MgO.out
pw.x < MgO_bands.in > outputs/MgO_bands.out
bands.x < MgO_bandsx.in
python3 scripts/plot_bands.py
```

Run the SCF first, from a clean `outdir`. The bands run is not
self-consistent, so it inherits whatever charge density it finds.

## 5. Check your result

From `outputs/MgO_bands.dat` (81 k-points, 12 bands; 8 valence
electrons, so the first 4 bands are occupied):

- Valence-band maximum: Gamma, 5.372 eV
- Conduction-band minimum: Gamma, 9.847 eV
- Direct gap at Gamma: 9.847 − 5.372 = **4.475 eV** (PBE)

My prediction was right: the gap is direct at Gamma. The value also
matches the Lesson 3 DOS gap of 4.48 eV, as it should for the same cell
and settings — that agreement is the check that both lessons are
describing the same electronic structure. As in Lesson 3, PBE
underestimates the experimental gap (~7.8 eV); that is a known
limitation of the functional, not a convergence failure.

## 6. Common mistakes (actually made here)

My first bands run read an old SCF charge density from before the
vc-relax (A = 4.212 Å), so it gave a gap of 4.851 eV (the raw output
of that wrong run was not kept). An audit caught
the `alat` vs `celldm(1)` mismatch in the output. Rerunning the SCF
and bands cleanly at A = 4.249 Å gave 4.475 eV. Lesson: a
non-self-consistent run silently trusts the density it finds, so check
which SCF produced it.

`bands.x` also failed once with "reading bands namelist" because my
input file had no trailing newline after the final `/`. Fixed with
`echo >> MgO_bandsx.in`.

## 7. Try it yourself

Before running anything, predict what happens to the gap if you repeat
this lesson at the experimental lattice parameter A = 4.212 Å instead
of my relaxed 4.249 Å: larger, smaller, or almost unchanged — and why?
Then run the SCF and bands cleanly at that lattice and compare with
your prediction.

## Quick steps

- [ ] SCF at A = 4.249 Å, then bands along Γ–X–W–Γ–L.
- [ ] bands.x to extract the band energies.
- [ ] Check: VBM 5.372 eV, CBM 9.847 eV, direct gap 4.475 eV at Γ.
