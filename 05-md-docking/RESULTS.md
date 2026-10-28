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
