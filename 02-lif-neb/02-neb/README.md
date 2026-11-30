# Lesson 5 — LiF climbing-image NEB: how expensive is one Li hop?

> New to a technical word here? See the [glossary](../../GLOSSARY.md).

**Status: complete (20 December 2026).** Lesson 4 built and relaxed the
two endpoints: a charged Li⁺ vacancy at site A (endpoint 1) and the
same vacancy at neighbouring site B (endpoint 2). This lesson connects
them with a climbing-image nudged elastic band (CI-NEB) and measures
the **migration barrier** — the energy a Li⁺ must climb to hop into
the vacancy. That barrier is the quantity that decides how easily
lithium moves through a material, which is the core question behind
solid electrolytes for batteries.

**Result: barrier = 0.713 eV.**

![Barrier profile](figures/barrier_profile.svg)

## 1. Crystal structure first

Same cell as Lesson 4, nothing new to build: 2×2×2 repeat of the
primitive LiF cell at the PBEsol lattice (A = 4.007 Å), 15 atoms
(Li7F8), one Li⁺ vacancy, `tot_charge = -1` (see Lesson 4 §6 for
why the sign is negative, and the mistake we first made). The hop is between two
neighbouring Li sites 2.833 Å apart (A/√2). Halfway, the hopping Li⁺
must squeeze between two F⁻ ions — that bottleneck is where the
barrier comes from.

The NEB does not know which Li hops. Endpoint 2 is how you tell it:
"vacancy now at B" means B's Li hopped into A. `neb.x` then builds
the intermediate pictures (images) itself, relaxes them together
under spring forces so they stay spread along the path, and the
highest image (the climbing image) is pushed up to the saddle point.
The barrier is the saddle energy minus the endpoint energy.

## 2. Predict before running

Recorded before the input was written:

- **My prediction: barrier less than 0.1 eV.** Wrong by ~7×.
- **Mentor estimate: 0.5–1.0 eV**, because the hopping Li⁺ squeezes
  between two F⁻ in a strongly ionic, small-lattice crystal; 0.1 eV
  would mean near-liquid mobility. Confirmed.

Lesson: barrier scale follows lattice tightness and ionicity, not how
"small" the hopping ion feels.

## 3. The input, explained

`LiF_neb.in` has two parts. The `&PATH` part controls the band:

```text
BEGIN
BEGIN_PATH_INPUT
&PATH
   restart_mode = 'from_scratch'
   string_method = 'neb'
   nstep_path = 100
   ds = 1.0D0
   opt_scheme = "broyden"
   num_of_images = 7
   CI_scheme = "auto"
   path_thr = 0.05D0
/
END_PATH_INPUT
BEGIN_ENGINE_INPUT
... pw.x-like settings ...
BEGIN_POSITIONS
FIRST_IMAGE
ATOMIC_POSITIONS (angstrom)
... endpoint 1 final coordinates (Lesson 4) ...
LAST_IMAGE
ATOMIC_POSITIONS (angstrom)
... endpoint 2 final coordinates, rows 1-2 swapped (see §6) ...
END_POSITIONS
END_ENGINE_INPUT
END
```

- `num_of_images = 7`: 7 images total — 2 frozen endpoints + 5 moving.
- `CI_scheme = "auto"`: the highest image climbs to the saddle point.
- `path_thr = 0.05`: path converged when residual force < 0.05 eV/Å.
- `ds`: optimization step length (a.u.) used to advance the path
  optimizer — not the spring constant. The springs between images
  are controlled by `k_max` / `k_min` (defaults here).
- Engine part: identical settings to the Lesson 4 endpoints
  (60/480 Ry, 4×4×4 k-grid, `tot_charge = -1`, `mixing_beta = 0.2`,
  `mixing_mode = 'local-TF'`, `occupations = 'fixed'`), with
  `calculation = 'scf'` — NEB moves the atoms, each image only needs
  an SCF. `electron_maxstep = 300` was also set (a leftover safety
  margin from the failed runs in §6; it is not reached).

The input uses `pseudo_dir = './pseudo'` — point it to your own
SSSP PBEsol Efficiency folder before running.

## 4. Run it

```bash
mpirun -np 8 neb.x -inp LiF_neb.in > LiF_neb.out
```

Note `-inp`, not pw.x's `-in`, and `neb.x` does not read stdin.
The output prints `WARNING: atom 2 moved more than 1/2 alat from
image 1 to image 2`. Here alat = 5.666157 Å, so alat/2 = 2.833079 Å,
and the hopping Li moves exactly that (A/√2) between endpoints —
coordinate rounding puts it a hair over the threshold. (`neb.x`
checks FIRST_IMAGE against LAST_IMAGE, temporarily held in slot 2
before interpolating, which is why it says "image 1 to image 2".)
Harmless here; the warning exists to catch atoms jumping across
the cell.

This run was done on a cloud VM (AWS, 8 cores, Quantum ESPRESSO
v.7.6) because my laptop (4 cores, QE v.7.5) needed
~85 s per image SCF against ~15 s on the VM. Wall time on AWS:
**15m 7s**. On the laptop, 5 moving images × 17 iterations at
~85 s per SCF is roughly 2 hours. Raw files are in `outputs/`
(`LiF_neb.out`, `.path`, `.int`, `.crd`, `.axsf`, `.xyz`, plus
`pw_1.in` / `pw_2.in`, the two endpoint inputs neb.x generates
from FIRST_IMAGE and LAST_IMAGE — not images 1 and 2 of the band;
note these two files were hand-edited after generation to replace
the machine-specific `pseudo_dir` with `./pseudo`, so they are not
byte-for-byte raw);
the final profile data is
`data/LiF_neb.dat`, plotted by `scripts/plot_barrier.py`.

## 5. Check the result

From `outputs/LiF_neb.out`, final iteration:

```text
     activation energy (->) =   0.713037 eV
     activation energy (<-) =   0.713038 eV

     image        energy (eV)        error (eV/A)        frozen

         1      -6671.9366810            0.000325            T
         2      -6671.8177796            0.033411            F
         3      -6671.4815531            0.022714            F
         4      -6671.2236439            0.016954            F
         5      -6671.4815520            0.022714            F
         6      -6671.8177799            0.033410            F
         7      -6671.9366817            0.001981            T

     climbing image =  4

     neb: convergence achieved in  17 iterations
```

Checks that must pass, and do:

- **Converged, not just finished:** `neb: convergence achieved in
  17 iterations`, every image error < `path_thr` = 0.05 eV/Å.
  (Lesson 4's rule applies here too: JOB DONE does not mean
  converged.)
- **Endpoint symmetry:** images 1 and 7 differ by 0.0000007 eV —
  the two endpoints really are the same site, as Lesson 4 proved.
- **Profile symmetry:** images 2/6 and 3/5 match pairwise; the
  saddle sits exactly midway (image 4, reaction coordinate 0.5).
- **Barrier:** 0.713037 eV forward, 0.713038 eV backward →
  **0.713 eV**. Image 1 also matches Lesson 4 endpoint 1
  (−490.37830130 Ry × 13.605693 = −6671.9367 eV), as it must with
  identical settings — the check whose failure exposed the
  `tot_charge` sign error (see §6).

What this number is and is not: it is the PBEsol migration barrier
for one Li⁺ vacancy hop in a 16-atom cell — one vacancy per 8 Li
sites, 12.5% of the Li sublattice — with a charged periodic cell
and no finite-size
correction. It is a learning-grade number, honestly labelled — not
yet a publishable transport coefficient. Supercell-size and
image-count convergence are the obvious next tests (§7).

## 6. Common mistakes (all actually made)

1. **Wrong `tot_charge` sign (the big one).** The first version of
   Lessons 4–5 ran `tot_charge = 1`: a Li⁺ vacancy plus two holes
   in the F 2p band (Lesson 4 §6). The endpoints converged, but
   intermediate NEB images charge-sloshed — SCF accuracy oscillated
   at 0.01–0.05 Ry at `mixing_beta` 0.2, 0.1 and 0.05, on laptop
   and VM — and Gaussian smearing (`degauss = 0.01`) was used to
   force convergence, giving a barrier of 0.669 eV for the wrong
   system (the raw outputs of that wrong-charge run were not kept).
   An external audit caught it by cross-checking energies:
   smearing had shifted the frozen endpoints by 0.142 eV, impossible
   for a closed-shell insulator. With `tot_charge = -1` (78
   electrons, 39 filled bands) `occupations = 'fixed'` converges
   cleanly at every image, no smearing needed, and the barrier is
   0.713 eV. **When SCF sloshes in a defect cell, check the
   electron count and charge sign before reaching for smearing.**
2. **Atom-order trap in LAST_IMAGE.** Endpoint 1 row 1 is F, row 2
   is the hopping Li; endpoint 2 as relaxed has them swapped
   (row 1 Li at the origin, row 2 F). NEB interpolates row by row,
   so without swapping rows 1–2 of LAST_IMAGE, an F would try to
   travel to a Li site and the whole barrier would be garbage.
   Caught in review before running; the warning is also in
   Lesson 4 §6. **Always diff the endpoint rows before building
   the band.**
3. **`neb.dat` is not progress.** It is a restart copy of the
   `&PATH` namelist. Energies appear in `LiF_neb.out` after each
   iteration (`grep 'activation energy' LiF_neb.out`); the final
   profile is `LiF_neb.dat` (coordinate, relative energy, error).
4. **Wrong input skeleton first.** The first draft put `&PATH`
   outside `BEGIN_PATH_INPUT`/`END_PATH_INPUT`, used
   `calculation = 'relax'`, and left the cell vectors as `...`.
   The correct block structure is in §3. `calculation` must be
   `'scf'`: the band optimizer moves atoms, images only do SCF.
5. **Time estimate wrong by ~4×.** "30–60 minutes on the laptop"
   assumed endpoint-like SCF times. Cold-start SCF at intermediate
   images plus 5 images × ~16 iterations made it hours. Estimate
   from one image SCF, multiplied honestly.
6. **Restarting from a crashed run's `.save`** reproduced the
   Lesson 4 Davidson crash (`cdiaghg: S matrix not positive
   definite`). Delete the outdir and generated files
   (`LiF/`, `pw_*.in`, `neb.dat`, `LiF_neb.path`) before a fresh
   start.

## 7. Try it yourself

1. Rerun with 5 images instead of 7. Predict first: does the
   barrier move by more or less than 0.01 eV? Then check.
2. Rerun with `tot_charge = 1` and smearing, as we first did.
   Which checks in §5 fail, and by how much? That is how the
   sign error was caught.
3. The saddle image (4) has the Li⁺ midway between sites. Measure
   its distance to the two nearest F⁻ from `outputs/LiF_neb.xyz`
   and compare with the endpoint Li–F distance (2.003 Å). That
   squeeze is the barrier, in one number.
4. Estimate a hop rate at 300 K from ν·exp(−0.713 eV / kT) with
   ν = 10¹³ s⁻¹, and say in one sentence why LiF is a poor Li-ion
   conductor despite containing lithium.

## 8. Animation visualiser

Two extra files animate the seven NEB images so the hop can be seen,
not just read from a table:

- `lif_neb.html` — open it in a browser; it shows the hopping Li⁺
  moving between the two vacancy sites, image by image, with the
  saddle image (4 of 7) in the middle.
- `scripts/animate_lif.py` — a matplotlib version of the same
  animation.

**Honest disclaimer:** the HTML and Python animation code was
generated with AI assistance (Gemini), and I am still learning
Python and HTML — I do not present this code as my own work, and
parts of it I do not yet fully understand. What is my own is the
calculation behind it: the
coordinates embedded in both files are taken directly from the
actual NEB output (`outputs/LiF_neb.axsf`, verified identical),
and the barrier they visualise is the 0.713 eV result of §5. The
animation is a viewing aid only; no number in this lesson comes
from it.

## Quick steps

- [ ] Endpoints relaxed and energies equal (Lesson 4).
- [ ] Predict the barrier, with a reason, before writing the input.
- [ ] Build `LiF_neb.in`: `&PATH` block, engine settings =
      endpoint settings, FIRST/LAST_IMAGE final coordinates.
- [ ] Swap LAST_IMAGE rows if atom order differs between endpoints;
      diff the rows to prove it.
- [ ] Count electrons and the `tot_charge` sign before running;
      if intermediate-image SCF sloshes, suspect the charge state
      before smearing or lowering `mixing_beta`.
- [ ] Run `neb.x -inp`; watch `grep 'activation energy'`.
- [ ] Verify `convergence achieved`, all errors < `path_thr`,
      endpoint/profile symmetry; only then quote the barrier.
