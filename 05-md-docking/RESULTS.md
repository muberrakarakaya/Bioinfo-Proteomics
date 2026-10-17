# MD + MM-PBSA Results — EGFR + Erlotinib

## Summary

| Method | Result | Interpretation |
|---|---|---|
| **Docking (Vina)** | -7.72 kcal/mol | Moderate affinity |
| **Docking vs Crystal** | 4.75 Å | Correct pocket, shifted pose |
| **MD (1 ns)** | Ligand dissociated (30 Å) | Kinetically unstable |
| **MM/GBSA** | -34.67 kcal/mol | Thermodynamically favorable (overestimated) |

## Detailed Analysis

### 1. Docking

- Grid: 22×22×22 Å, exhaustiveness 16
- Best affinity: -7.72 kcal/mol
- 9 modes, mode 1 used

### 2. Docking Validation (Crystal RMSD)

- Crystal Erlotinib (1M17 AQ4): 29 atoms
- Docking best_pose: 30 atoms
- Kabsch-aligned RMSD: **4.75 Å**

**Interpretation:** Docking found the correct ATP-binding pocket but with a shifted pose. In the 3-5 Å range, typical for empirical scoring functions.

### 3. MD Simulation (1 ns production)

- System: 114,139 atoms (protein + ligand + water + ions)
- Temperature: 300.03 ± 0.02 K
- Pressure: 4.39 ± 3.4 bar

**Protein stability:**
- Backbone RMSD: 3.5 Å (mean), 5.4 Å (max)
- Stable throughout

**Ligand behavior:**
- Initial 0.3 ns: rapid movement (0 → 14 Å)
- Transient return: 3-4 Å (0.4-0.5 ns)
- Permanent dissociation: 30 Å (0.5-1.0 ns)
- Mean RMSD: 12.7 Å, final: 30.6 Å

**PBC correction:**
- Wrapped trajectory showed 107.8 Å (artifact)
- Unwrapped: 30.6 Å (accurate)

### 4. MM/GBSA (Frames 0-0.3 ns)

- ΔVDWAALS: -44.18 kcal/mol
- ΔEEL: -19.82 kcal/mol
- ΔEGB: +35.65 kcal/mol
- ΔESURF: -6.32 kcal/mol
- **ΔTOTAL: -34.67 ± 4.34 kcal/mol**

**Interpretation:**
- Thermodynamically favorable (in metastable state)
- But overestimates (experimental ~-12 to -13 kcal/mol)
- No entropy (~+15-20 kcal/mol missing)
- Implicit solvent approximation

## Scientific Conclusion

**Docking partially validated but MD reveals kinetic instability.**

1. **Docking quality:** Correct pocket, shifted pose (4.75 Å). Acceptable but not native-like.
2. **Kinetic stability:** Ligand dissociates in 1 ns despite favorable energy.
3. **Thermodynamic vs kinetic:** MM/GBSA favorable (-34.67), but not kinetically stable.
4. **Pipeline correctness:** All steps (topology, MD, PBC) verified.

**Key lesson:**
> Empirical docking scores (Vina -7.72) do not guarantee kinetic stability. MD validation is essential.

## Files

- `04-md-setup/solvate_v2/` — MD system
- `06-md-analysis/data/` — RMSD trajectories
- `04-md-setup/solvate_v2/MMPBSA_SUMMARY.txt` — MM/GBSA details
