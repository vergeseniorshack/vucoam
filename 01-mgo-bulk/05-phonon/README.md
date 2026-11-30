# Lesson 7 — MgO phonon dispersion

> New to a technical word here? See the [glossary](../../GLOSSARY.md).

I calculated the phonon dispersion of bulk MgO with density-functional
perturbation theory (DFPT, `ph.x`), then used `q2r.x` and `matdyn.x`
for the dispersion curve and phonon DOS. This is the vibrational
counterpart of Lesson 6: there I asked how electron energies vary with
k; here I ask how lattice-vibration frequencies vary with q.

## 1. Crystal structure first

The same rocksalt MgO primitive cell as Lessons 1-3 and 6: Mg at
(0, 0, 0), O at (1/2, 1/2, 1/2), at my PBE relaxed lattice parameter
A = 4.249 Å. Two atoms per cell means six phonon branches: three
acoustic and three optical.

## 2. Predict before running

At Gamma the acoustic modes must be 0 cm⁻¹, because a uniform
translation of the whole crystal costs no energy. The optical modes,
where Mg and O move against each other, should be much higher: their
frequency follows bond stiffness and atomic mass. MgO is ionic, so the
longitudinal optical mode should sit well above the transverse one —
the LO-TO splitting — because it builds a macroscopic electric field
that stiffens it.

## 3. Inputs, explained

- SCF first: [`MgO_scf.in`](MgO_scf.in), PBE lattice A = 4.249 Å from
  Lesson 2, ecutwfc 90 Ry, ecutrho 540 Ry, 8×8×8 k-grid,
  prefix `MgO_ph`, outdir `./phonon`.
- Phonons: [`MgO_ph.in`](MgO_ph.in), `ldisp = .true.`, 4×4×4 q-grid
  (8 irreducible q-points — the symmetry-unique ones actually computed).
  For an insulator, ph.x computes the
  dielectric tensor and Born effective charges at Gamma automatically
  in this mode.
- Force constants: [`MgO_q2r.in`](MgO_q2r.in).
- Dispersion: [`MgO_matdyn_disp.in`](MgO_matdyn_disp.in), path
  Γ–X–W–K–Γ–L–U–W–L–K.
- DOS: [`MgO_matdyn_dos.in`](MgO_matdyn_dos.in), 24×24×24 q-mesh.

The SCF and ph.x runs must share the same prefix and outdir, because
ph.x looks for `outdir/prefix.save`. Different prefixes fail.

## 4. Run it

Run order: SCF, then ph.x, then q2r.x and matdyn.x in the folder that
contains the `MgO.dyn*` files. In this repository those raw files are
under `outputs/`, so copy them next to the inputs or run from
`outputs/`.

## 5. Check your result

At Gamma (first row of [`outputs/MgO.freq.gp`](outputs/MgO.freq.gp)):

- Acoustic modes: 0 cm⁻¹ (printed as `-0.0000`), as they must be.
- TO modes: degenerate at 372.3 cm⁻¹.
- LO mode: 681.7 cm⁻¹, so the LO-TO splitting is about 309 cm⁻¹.

The LO-TO splitting is large because MgO is ionic: the longitudinal
mode creates a macroscopic electric field that stiffens it. No negative
frequencies anywhere on the path, so the structure is dynamically
stable at this lattice parameter. In the phonon DOS the low part is
mostly Mg and the high part mostly O, because O is lighter.

One raw value needs explaining, because it looks like a contradiction.
In `outputs/MgO.dyn1` — the raw DFPT output at Gamma, before any
post-processing — the three acoustic modes print as 24.7 cm⁻¹, not 0,
and all three optical modes print at 372.7 cm⁻¹ with no LO-TO split.
The zeros and the split appear only after `q2r.x`/`matdyn.x` apply the
acoustic sum rule (`zasr`/`asr = 'crystal'` in the inputs) and the
non-analytic correction from the dielectric tensor and Born charges.
So a small non-zero acoustic frequency in the raw `dyn` file is normal
numerical noise that the sum rule removes; it is the corrected
dispersion (`MgO.freq.gp`) that must show 0 at Gamma. A large value
that survives the sum rule would be the real warning sign.

Honest limitation: I did not test q-grid convergence. The dispersion
comes from interpolating a 4×4×4 DFPT q-grid; a denser grid (6×6×6)
might shift the interpolated branches between high-symmetry points.
The Gamma TO/LO values are computed directly, so they are the least
affected part.

![MgO phonon dispersion](figures/MgO_phonon_dispersion_dos.png)

The plot script is [`scripts/plot_mgo_phonon.py`](scripts/plot_mgo_phonon.py).
It was written with AI help (Gemini) and checked against the raw
frequency data; I am still learning Python.

## 6. Common mistakes (actually made here)

I first thought `epsil = .true.` had to be added by hand for the
dielectric tensor and Born effective charges. In `ldisp` mode for an
insulator, `ph.x` computes them automatically at Gamma; adding flags
without checking what the mode already does is how inputs become
unexplainable.

## 7. Try it yourself

Predict first: if the q-grid is reduced from 4×4×4 to 2×2×2, which
changes more — the Gamma TO/LO frequencies, or the interpolated
dispersion between high-symmetry points? Then test your prediction.

## Quick steps

- [ ] SCF at A = 4.249 Å, prefix `MgO_ph`, outdir `./phonon`.
- [ ] ph.x with `ldisp = .true.`, 4×4×4 q-grid, same prefix/outdir.
- [ ] q2r.x for force constants, matdyn.x for dispersion and DOS.
- [ ] Check Gamma: acoustic 0, TO 372.3, LO 681.7 cm⁻¹; no negative
      frequencies on the path.
