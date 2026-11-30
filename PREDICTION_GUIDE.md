# How to Predict Before You Run

*The teaching method behind every lesson in this repository.*

Running a calculation and extracting numbers is not yet research. Research
starts when you say, **before** running, what you expect and why — then let
the result prove you right or wrong. A wrong prediction with a clear reason
teaches more than a right answer copied from an output file.

This guide turns that habit into a method. Each example below gives you
**options first**. Choose one, write your reason in one sentence, and only
then open the answer. The examples are real: they come from Lessons 1–8
(MgO bulk, then LiF vacancy endpoints and NEB) in this repository, including the
predictions that were wrong.

## The five steps

1. **What kind of quantity is it?** Energy is variational. Force and
   pressure are derivatives. Kohn–Sham eigenvalues are auxiliary. The kind
   tells you half the behaviour before any calculation.
   - Variational quantity → monotonic change, then a plateau.
   - Derivative (force, pressure) → converges more slowly; its sign has
     a physical meaning.
   - Eigenvalue → may not be a physical excitation energy.
2. **What changes, and what stays fixed?** One variable at a time. If two
   settings change together, the result cannot teach you which one mattered.
3. **State the mechanism in one sentence.** "The energy falls when the
   basis grows because…" If you cannot write the sentence, your honest
   prediction is "I have no idea" — write that, run, and learn. That is a
   valid entry, not a failure.
4. **Estimate the magnitude, not only the direction.** 0.01, 0.05, or
   0.2 Å? 0.5, 2, or 4 eV? A number forces the mechanism to be real.
5. **Decide in advance which output line proves you right or wrong.**
   Total energy, pressure, highest occupied level, integrated DOS — name
   it before you press Enter.

## Worked examples (choose before you open the answer)

### Example 1 — Raising the plane-wave cutoff

MgO bulk, `ecutwfc` rises 30 → 100 Ry, everything else fixed.
What happens to the total energy?

- A. It rises, because more plane waves cost more energy.
- B. It falls, then plateaus.
- C. It oscillates around the converged value.

<details>
<summary>Answer and mechanism</summary>

**B.** Raising `ecutwfc` only *adds* plane waves (|k+G|² ≤ ecutwfc in Rydberg atomic units) to
the basis. A larger variational space can only lower (or keep) the total
energy, until extra waves change nothing — the plateau. In Lesson 1 the
energy fell monotonically, −75.4739 → −75.5382 Ry. Note the step sizes
(−411.6, −16.1, −2.8, −4.6, −2.0, −0.28, −0.11 meV/atom) did not shrink
smoothly, because FFT grids and shells jump discretely. That is why the
convergence criterion demanded **two successive steps** below 1 meV/atom.
</details>

### Example 2 — Which element sets the harder cutoff?

MgO with SSSP PBE Efficiency pseudopotentials. Which element demands the
larger `ecutwfc`?

- A. Mg, because it is the heavier, metallic element.
- B. O, because its 2p states are compact.
- C. Both equally; the cutoff is a property of the crystal, not the atoms.

<details>
<summary>Answer and mechanism</summary>

**B.** Compact, localised states in real space are spread out in
reciprocal space and need high-G plane waves. O 2p is compact; the Mg
valence is diffuse. Pseudopotential headers suggest ≈46.6 Ry for O and
≈13.0 Ry for Mg — yet true convergence needed 90 Ry. Suggested cutoffs
are starting points, not convergence. The hardest element sets the cutoff;
look for compact p, d, or f valence states.
</details>

### Example 3 — Reading a pressure sign

At the experimental lattice parameter (A = 4.212 Å), converged PBE gives
P = +42 kbar. In `vc-relax`, the lattice will:

- A. Shrink, because positive pressure squeezes the cell.
- B. Expand, because the energy still falls as volume grows.
- C. Stay, because 42 kbar is negligible.

<details>
<summary>Answer and mechanism</summary>

**B.** Pressure is a slope: P = −dE/dV. Positive pressure means the
energy decreases when volume increases, so the cell expands until P = 0.
How far? Estimate before running: ΔV/V ≈ P/B with bulk modulus
B ≈ 160 GPa for MgO, so ΔV/V ≈ 4.2/160 ≈ 2.6%, ΔA/A ≈ 0.87%,
ΔA ≈ +0.037 Å. Lesson 2 obtained A = 4.249 Å — exactly +0.037 Å.
Warning from Lesson 1: at an unconverged cutoff (30 Ry) the pressure was
−338 kbar, pure Pulay stress from an incomplete basis. Energy convergence
and stress convergence are different questions; `vc-relax` trusts the stress.
</details>

### Example 4 — Densening the k-point grid

MgO (an insulator), k-grid 4×4×4 → 12×12×12 at fixed cutoff. The energy:

- A. Must fall monotonically — it is variational, like the cutoff.
- B. Usually falls toward the converged value, but small wiggles are allowed.
- C. Does not change; k-points only affect metals.

<details>
<summary>Answer and mechanism</summary>

**B.** A denser grid approximates the Brillouin-zone integral better, so
the energy usually falls — but k-point convergence is *not* variational:
changing the grid changes the sampled points and their weights, so small
non-monotonic wiggles near convergence are allowed. MgO has smooth bands,
so convergence was fast and clean (steps −6.16, −0.19, −0.008,
−0.0005 meV/atom). 6×6×6 was already within 0.20 meV/atom of the
densest 12×12×12 grid, but 8×8×8 was the first grid passing the
two-successive-steps rule, so Lesson 1 chose it — also a safety
margin for the stress in Lesson 2.
</details>

### Example 5 — The PBE band gap

Experimental MgO gap ≈ 7.8 eV. The PBE Kohn–Sham gap will be:

- A. Similar, within ~0.5 eV.
- B. Larger, by ~2 eV.
- C. Smaller, by ~3 eV.

<details>
<summary>Answer and mechanism</summary>

**C.** The Kohn–Sham eigenvalue gap is not
the fundamental (quasiparticle) gap: even exact DFT misses the derivative
discontinuity Δxc, and PBE's self-interaction error pushes occupied
states up and unoccupied states down. Lesson 3 obtained 4.48 eV, about
3.3 eV too small. But the DOS *anatomy* was right: O 2p valence top,
O 2s deep band, Mg 3s/3p conduction bottom. Trust PBE for density,
energy, structure, and orbital character; never quote its gap as the
material's gap.
</details>

### Example 6 — The same pressure sign, opposite answer

Example 3 was MgO with PBE: P = +42 kbar at the experimental lattice,
and the cell expanded to A = 4.249 Å. Now LiF with PBEsol (Lesson 4):
at the experimental lattice A = 4.03 Å, the converged pressure is
P = −12 kbar. In `vc-relax`, the lattice will:

- A. Expand, because DFT functionals always overestimate lattice parameters.
- B. Stay at 4.03 Å, because PBEsol is exact for solids.
- C. Contract, because negative pressure means the energy falls as volume shrinks.

<details>
<summary>Answer and mechanism</summary>

**C**. The mechanism is the same slope as Example 3:
P = −dE/dV. Negative pressure means dE/dV > 0, so shrinking the volume
lowers the energy, and the cell contracts until P = 0. Lesson 4 obtained
A = 4.007 Å, −0.58% below experiment. The lesson is not "PBE expands,
PBEsol contracts" as a slogan; it is that **the sign of the converged
pressure at the experimental lattice already tells you the direction**
before you run `vc-relax`. MgO/PBE said +42 kbar → expand; LiF/PBEsol
said −12 kbar → contract. Read the sign first, then predict.
</details>

### Example 7 — Which way do the neighbours of a vacancy move?

Remove one Li⁺ from LiF (a charged vacancy, `tot_charge = -1`), keep the
cell fixed, and relax. The six F⁻ neighbours around the empty site move:

- A. Inward, pulled toward the vacancy by its high charge density.
- B. Nowhere; without the Li⁺ there is no force on them.
- C. Outward, away from the vacancy.

<details>
<summary>Answer and mechanism</summary>

**C** — the six F⁻ moved **outward by 0.075 Å**, from
2.003 Å to 2.078 Å from the vacancy site. Do not ask what
the removed ion used to do; ask instead **what forces remain after
removal**. Each F⁻ sits between the vacancy on one side and a Li⁺ on
the other. Before removal, the two Li⁺ pulled in opposite directions
and balanced. After removal, the remaining Li⁺ pulls the F⁻ outward
unopposed, and the other five F⁻ neighbours repel it as well. Both
remaining effects point outward. Balance-of-forces reasoning — list
what is still there, not what is gone — is the reusable tool.
</details>

### Example 8 — How expensive is one Li hop?

A Li⁺ hops into a neighbouring vacancy in LiF (Lesson 5, CI-NEB).
The migration barrier is closest to:

- A. Less than 0.1 eV — lithium is small and mobile.
- B. 0.5–1.0 eV.
- C. More than 2 eV.

<details>
<summary>Answer and mechanism</summary>

**B** — the result was **0.713 eV**. Halfway through the hop the Li⁺ must squeeze
between two F⁻ ions in a small, strongly ionic lattice — that
bottleneck, not the size of the hopping ion, sets the barrier
scale. 0.1 eV would mean near-liquid mobility at room temperature.
Barrier scale follows lattice tightness and ionicity.
</details>

### Example 9 — Where is the MgO gap?

**Question:** DOS gave a gap of 4.48 eV, but where in k-space is the
smallest gap — Gamma, X, or L?

<details>
<summary>Answer</summary>

Gamma. The valence band maximum and conduction band minimum are both
at Gamma, so the gap is direct: 4.475 eV (PBE) along the
Gamma-X-W-Gamma-L path.

</details>

### Example 10 — How high are the optical phonons?

**Question:** At Gamma the acoustic phonons are 0 cm⁻¹. Will the optical
phonons be close to that, or much higher? And will LO and TO be equal?

<details>
<summary>Answer</summary>

Much higher, and not equal. TO is 372.3 cm⁻¹ and LO is 681.7 cm⁻¹. Phonon
frequency follows bond stiffness and atomic mass, not the electronic
band gap. MgO is ionic, so the longitudinal mode builds a macroscopic
electric field that stiffens it — that is the LO–TO splitting.

</details>

### Example 11 — Softer lattice, softer modulus?

PBE gives MgO a larger lattice than experiment (4.249 Å vs 4.212 Å,
Lesson 2). The experimental bulk modulus is about 160 GPa. In Lesson 8,
the PBE bulk modulus will be, and the largest elastic constant will be:

- A. Above 160 GPa; C12 largest.
- B. Below 160 GPa; C11 largest.
- C. Below 160 GPa; C44 largest.

<details>
<summary>Answer and mechanism</summary>

**B.** The PBE bulk modulus is **153.1 GPa**, below experiment: a larger
equilibrium lattice means softer bonds, so the crystal resists compression
less. The constants order as **C11 = 275.9 GPa > C44 = 143.1 GPa >
C12 = 91.7 GPa**. Pulling along x stretches Mg–O bonds directly, so C11
is strongest; shear bends the bond network, so C44 is in between; the
transverse response C12 is indirect, so it is weakest. Read the lattice
error first — its sign already hints at the modulus error.

</details>

## Keep your own logbook

For every calculation, before running, write five lines:

```markdown
- Question:
- My prediction (before running):
- Reason (one sentence of mechanism):
- Result (from the output file):
- Verdict and lesson:
```

Rules that make it work:

1. Predict **before** running, even if the prediction is "I have no idea."
2. Never edit a prediction after seeing the result; add the verdict below it.
   In this repository the lesson READMEs show the mechanism-first version
   for readers, while the raw prediction stays in the private logbook.
3. Record wrong predictions honestly — they are where the learning is.
4. End with the one sentence you will reuse in the next system.

If you are learning from this repository, do the examples above before
opening each lesson's results. That is the whole method: structure first,
predict, run, check, and keep the mistakes where you can see them.


---

📡 daily picks: [https://194-242-56-10.sslip.io/m/gh](https://194-242-56-10.sslip.io/m/gh)
