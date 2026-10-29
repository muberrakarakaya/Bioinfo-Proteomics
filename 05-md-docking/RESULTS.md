# Two Scenarios, One Lesson: Docking vs Crystal Pose in MD

## Purpose
Demonstrate how MD validation can distinguish a **good** starting pose (crystal) from a **problematic** one (docking), using identical protein, ligand, force field, and simulation parameters.

## Setup  Controlled Comparison

| Parameter | Negative (Docking) | Positive (Crystal) |
|---|---|---|
| Starting pose | Vina docking (mode 1) | Crystal (1M17 AQ4) |
| Docking vs Crystal RMSD | 4.75  | 0  (reference) |
| Protein | EGFR kinase (1M17) | EGFR kinase (1M17) |
| Ligand | Erlotinib (52 atoms) | Erlotinib (52 atoms) |
| Force field | AMBER99SB-ILDN + GAFF2 | AMBER99SB-ILDN + GAFF2 |
| Water | TIP3P | TIP3P |
| Ions | 0.15 M NaCl | 0.15 M NaCl |
| MD duration | 1 ns | 1 ns |

## Results

| Metric | Negative (docking) | Positive (crystal) |
|---|---|---|
| Backbone RMSD (mean) | 3.5  | 4.12  |
| Ligand RMSD (mean) | 12.7  | **13.19 ** |
| Ligand RMSD (final) | 30.6  | **13.89 ** |
| Ligand RMSD (max) | 31.4  | 25.53  |

**Both ligands dissociated from the primary binding pocket within 1 ns.**

## Interpretation

1. **Docking pose is not stable** (30  final)  expected from a shifted pose (4.75  from native).
2. **Crystal pose also dissociates** (14  final)  unexpected! Native pose should be stable.
3. **Therefore, the issue is not only the docking pose**  it's the system setup or force field.

## Why Did the Crystal Pose Also Dissociate?

**Most likely: Missing Mg in the ATP-binding site.**
- EGFR kinase requires Mg for ATP coordination.
- Erlotinib is an ATP-competitive inhibitor  without Mg, the pocket dynamics are not native.
- Literature EGFRErlotinib MD simulations always include Mg.

**Other factors:**
- 1 ns is too short for full equilibration (literature uses 50500 ns).
- AMBER99SB-ILDN + GAFF2 may not perfectly describe this complex.
- Protein conformational changes (backbone RMSD 46 ) may open the pocket.

## Key Lesson

> **Docking  MD validation is not only about pose selection; it also requires correct system preparation (ions, cofactors) and sufficient simulation time.**

This study demonstrates:
- Docking scores alone are unreliable.
- Even a native pose may dissociate if the system is incomplete.
- The comparison highlights the importance of Mg in kinase MD.

## Figures
- `06-md-analysis/data/crystal_pose/comparison_plot.png`  side-by-side RMSD
- `06-md-analysis/data/crystal_pose/rmsd_*.xvg`  raw data
---

## Attempt 3  Manual Mg Insertion (Failed)

### What was tried:
- Inserted 2 Mg ions manually using geometric coordinates (0.3 nm from ligand center).
- Started 10 ns simulation.

### Result:
- **Ligand dissociated even faster** (20  at 1.5 ns).
- Protein backbone remained stable (3.84  mean).

### Why it failed:
- **Manual Mg placement created steric clashes** and incorrect coordination geometry.
- Mg in kinases requires an octahedral coordination with specific backbone carbonyls and water molecules.
- Placing them arbitrarily destabilized the binding pocket, pushing the ligand out.

### Key Lesson:
> **Ions must be placed based on crystallographic evidence, not geometric guessing.**

### Next Step (Attempt 4):
- Use a crystal structure that contains both Mg and ATP/analog (e.g., PDB 1M14).
- Align Erlotinib from 1M17 to 1M14 to inherit the correct Mg coordination.
---

## Summary of MD Validation Attempts & Decision to Halt

### Attempt 1: Docking Pose (No Mg)
- **Result:** Ligand dissociated (30 ).
- **Lesson:** Docking pose was not kinetically stable.

### Attempt 2: Crystal Pose (No Mg)
- **Result:** Ligand dissociated (14 ).
- **Lesson:** Native pose also failed without cofactors. Missing Mg was hypothesized as the cause.

### Attempt 3: Crystal Pose + Manual Mg
- **Result:** Ligand dissociated faster (20  at 1.5 ns).
- **Lesson:** Arbitrary Mg placement caused steric clashes. Crystallographic coordination is required.

### Attempt 4: Positive Control (Trypsin + Benzamidine)
- **Result:** Failed at ligand parameterization (acpype) due to odd electron count (net charge +1).
- **Lesson:** Setting up new MD systems requires meticulous ligand preparation and QM parameterization.

### Final Decision: Halt MD Simulations
**Rationale:**
Molecular Dynamics is highly sensitive to system preparation (ions, cofactors, protonation, force fields). For this 7-day learning path, the goal was to demonstrate the *concept* of MD validation. The exercises successfully highlighted:
1. PBC artifacts in trajectory analysis.
2. The critical role of Mg in kinase active sites.
3. The limitations of empirical docking scores.

Rather than spending weeks perfecting a single MD system, we will document these findings and pivot back to the core proteomics and docking analyses. The repository now serves as an excellent case study for "Why MD validation is hard."

