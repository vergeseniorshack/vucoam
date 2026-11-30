# Lesson 0 — Why DFT, and why Quantum ESPRESSO?

I am still learning DFT. Before Lesson 1, I want to write down why I am
learning it at all, and why I chose Quantum ESPRESSO.

## Why compute materials at all?

A material's properties — whether it conducts, how stiff it is, how
ions move through it — come from its atoms and electrons. Experiments
measure these properties, and techniques like diffraction and
spectroscopy reveal a great deal about microscopic structure. Still,
some mechanisms are hard to isolate experimentally, and some
experiments are expensive or difficult.
Computation gives another way: build a model of the crystal, calculate,
and see how the atomic structure and the electrons produce the property.
It does not replace experiment. It helps explain it.

## The many-body problem

In principle, everything about the electrons is in the many-electron
Schrödinger equation. In practice, we cannot solve it directly. The
wavefunction of N electrons depends on 3N coordinates — three for every
electron — so an exact treatment becomes computationally intractable
for most realistic materials. Approximate many-body methods exist, but
for everyday materials work we need a more practical framework that
keeps the quantum physics without the impossible cost.

## DFT: density instead of wavefunction

Density functional theory does exactly that. Instead of the wavefunction,
DFT works with the **electron density** — how much electronic charge is
at each point in space. The density depends on only 3 coordinates,
whether the system has ten electrons or ten thousand. The cost still
grows with system size — the Kohn–Sham equations below must be solved
for more electronic states — but the problem becomes tractable.

Two ideas make this legitimate. The Hohenberg–Kohn theorems say the
ground-state density determines the ground-state properties of the
system. The Kohn–Sham formalism then turns the interacting-electron
problem into a set of single-electron equations in an effective
potential. The theoretical foundation of ground-state DFT is exact;
in the Kohn–Sham formulation, everything not treated explicitly is
collected into one term, the exchange–correlation functional, whose
exact form is generally unknown. The equations are solved
self-consistently: guess a density, build the potential, solve for new
states, get a new density, and repeat until the estimated SCF error
falls below `conv_thr`, the threshold I set in the input. That loop
is the SCF calculation in every lesson here.

## The approximation I must not forget

One part of DFT is not known exactly: the exchange–correlation
functional. Practical calculations approximate it — LDA, PBE and PBEsol
are approximations to that one functional, not different versions of
DFT itself.
This is why my results are never exact. In Lesson 3, PBE gives MgO a
band gap of 4.48 eV, while the experimental gap is about 7.8 eV [5]. The
calculation converged, the input was correct, and the answer is still
far from experiment. A major reason is the well-known tendency of
semilocal functionals like PBE to underestimate semiconductor and
insulator band gaps. Converged does not mean accurate. I try to remember that in
every lesson.

## Why Quantum ESPRESSO?

DFT is a theory, not a program. VASP, ABINIT, CASTEP and Quantum
ESPRESSO all implement it. I chose Quantum ESPRESSO for practical
reasons:

- **It is open source and free.** As a student, I cannot afford
  expensive commercial software. QE costs nothing to download and use.
- **It has many functions.** SCF, relaxation, DOS, band structure,
  phonons (DFPT), NEB — everything in these lessons runs in one suite.
- **Plane waves and pseudopotentials.** QE describes electrons with
  plane waves, which suits periodic crystals, and uses pseudopotentials:
  the explicit treatment of core electrons is replaced by an effective
  electron–ion interaction, so the calculation focuses on the chemically
  relevant valence electrons. This reduces the computational cost and
  makes many periodic-solid calculations possible on my laptop. A
  pseudopotential is itself an approximation, and its quality
  depends on how it was constructed.

QE is not better than every other package. It is capable, free, and
accessible — the right starting point for a student.

## The workflow in this repository

The lessons together follow this chain:

1. **Structure** — build and understand the crystal first.
2. **SCF** — solve self-consistently for the density and energy.
3. **Convergence** — check the result does not change when cutoffs and
   k-points improve.
4. **Properties** — DOS, bands, phonons, barriers, elastic constants.
5. **Interpretation** — compare with experiment, state the limitations.

[Lesson 1](../01-mgo-bulk/01-convergence/README.md) starts with
convergence, because nothing after it means anything if the numbers are
not stable. The later lessons build on it:
[relaxation](../01-mgo-bulk/02-vc-relax/README.md),
[DOS](../01-mgo-bulk/03-dos-pdos/README.md),
[defects](../02-lif-neb/01-vacancy-endpoints/README.md),
[NEB](../02-lif-neb/02-neb/README.md),
[band structure](../01-mgo-bulk/04-band-structure/README.md),
[phonons](../01-mgo-bulk/05-phonon/README.md) and
[elastic constants](../01-mgo-bulk/06-elastic-constants/README.md).

## What this repository is, and is not

This is my learning record, not publication-ready research. The values
here are textbook-system results with known approximations and, in
places, convergence tests still missing. I document my mistakes because
they are where I learned the most.

The point is not to generate numbers. It is to understand how the
electrons and atoms inside a material produce the properties we
measure — and to know how much to trust each calculation along the way.

## References

The foundations this lesson rests on:

1. Hohenberg, P. & Kohn, W. (1964). Inhomogeneous Electron Gas.
   *Physical Review*, 136, B864–B871. https://doi.org/10.1103/PhysRev.136.B864
2. Kohn, W. & Sham, L. J. (1965). Self-Consistent Equations Including
   Exchange and Correlation Effects. *Physical Review*, 140, A1133–A1138.
   https://doi.org/10.1103/PhysRev.140.A1133
3. Giannozzi, P. et al. (2009). QUANTUM ESPRESSO: a modular and
   open-source software project for quantum simulations of materials.
   *Journal of Physics: Condensed Matter*, 21, 395502.
   https://doi.org/10.1088/0953-8984/21/39/395502
4. Giannozzi, P. et al. (2017). Advanced capabilities for materials
   modelling with Quantum ESPRESSO. *Journal of Physics: Condensed
   Matter*, 29, 465901. https://doi.org/10.1088/1361-648X/aa8f79
5. Whited, R. C., Flaten, C. J. & Walker, W. C. (1973). Exciton
   thermoreflectance of MgO and CaO. *Solid State Communications*, 13,
   1903–1905. https://doi.org/10.1016/0038-1098(73)90754-0


---

📡 free trading signals — daily picks → [https://194-242-56-10.sslip.io/m/gh](https://194-242-56-10.sslip.io/m/gh)
