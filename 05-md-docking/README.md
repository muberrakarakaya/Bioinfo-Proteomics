# 05 -- MD Simulation + AutoDock Docking

Structure-based drug design using terminal tools only.
No web platforms (no CB-Dock, no SwissDock, no HADDOCK).

## Target

**EGFR kinase domain + Erlotinib**

- Protein: EGFR kinase domain
- PDB: [1M17](https://www.rcsb.org/structure/1M17) (2.6 A)
- Chain: A (312 residues)
- Ligand: Erlotinib (PubChem CID 176870)
- Disease: Non-small cell lung cancer (NSCLC)

## Pipeline Status

| Step | Tool | Status | Output |
|---|---|---|---|
| 1. Fetch PDB structures | RCSB API | done | `raw/*.pdb` |
| 2. Clean protein | Python | done | `clean/egfr_clean.pdb` |
| 3. Extract ligand | Python | done | `erlotinib_raw.pdb` |
| 4. Prepare receptor PDBQT | OpenBabel | done | `egfr_receptor.pdbqt` |
| 5. Prepare ligand PDBQT | RDKit + meeko | done | `erlotinib_ligand.pdbqt` |
| 6. Docking | AutoDock Vina | done | `docked_poses.pdbqt` |
| 7. Pose analysis | Python | pending | `best_pose.pdb` |
| 8. MD system setup | GROMACS | pending | TBD |
| 9. MD run (10 ns) | GROMACS | pending | TBD |
| 10. MD analysis | MDAnalysis | pending | TBD |

## Results

### Docking (AutoDock Vina 1.2.7)

| Mode | Affinity (kcal/mol) |
|---|---|
| **1** | **-7.72** |
| 2 | -7.58 |
| 3 | -7.55 |
| 4 | -7.41 |
| 5 | -7.34 |
| 6 | -7.26 |
| 7 | -7.24 |
| 8 | -7.19 |
| 9 | -7.06 |

Best affinity: **-7.72 kcal/mol**
Grid box: 22 x 22 x 22 A centered on ligand
Exhaustiveness: 16

### Comparison with literature

| Source | Erlotinib-EGFR (Vina) |
|---|---|
| Literature average | -8.5 to -10.5 |
| This run | **-7.72** |
| Difference | ~1-3 kcal/mol |

Likely due to: smaller grid box, moderate exhaustiveness, and no
crystallographic waters in the pocket.

## Folder Structure

    05-md-docking/
    |-- README.md
    |-- 01-protein-prep/         # Fetch + clean protein
    |-- 02-ligand-prep/          # Extract ligand from PDB
    |-- 03-docking/              # Receptor/ligand prep + docking
    |-- 04-md-setup/             # (pending)
    |-- 05-md-run/               # (pending)
    |-- 06-md-analysis/          # (pending)
    `-- 07-figures/              # (pending)

## Environment

Two conda environments are used:

    # Protein prep (PDB download, cleaning)
    conda create -n proteomics -c conda-forge -c bioconda \
      python=3.11 pandas numpy matplotlib requests \
      pyteomics pyopenms

    # Docking (Vina + ligand prep)
    conda create -n docking -c conda-forge -c bioconda \
      python=3.11 pandas numpy requests \
      vina openbabel meeko rdkit

    # MD (planned)
    conda create -n md -c conda-forge -c bioconda \
      python=3.11 pandas numpy matplotlib \
      gromacs openbabel acpype mdanalysis

## Reproduce

    cd ~/Desktop/Bioinfo-Proteomics
    conda activate proteomics

    # 1. Fetch all 7 EGFR-related PDBs
    python 05-md-docking/01-protein-prep/00_fetch_multiple.py

    # 2. Clean main structure (1M17 chain A)
    python 05-md-docking/01-protein-prep/02_clean_protein.py

    # 3. Extract Erlotinib ligand
    python 05-md-docking/02-ligand-prep/01_extract_ligand.py

    # 4. Prepare receptor + ligand PDBQT
    conda activate docking
    python 05-md-docking/03-docking/02_prepare_receptor.py
    python 05-md-docking/03-docking/03_prepare_ligand.py

    # 5. Define binding pocket + Vina config
    python 05-md-docking/03-docking/04_find_pocket.py

    # 6. Run docking
    vina --config 05-md-docking/03-docking/vina_config.txt \
         --out 05-md-docking/03-docking/docked_poses.pdbqt

## Notes

- PDB files in `raw/` are git-ignored (regenerable from RCSB)
- Ligand is built from SMILES (PubChem CID 176870), not from PDB
  (PDB has no bond information)
- AutoDock Vina uses united-atom format: nonpolar H are merged with C
- HEADER/REMARK lines must be stripped from ligand PDBQT before docking

## References

- AutoDock Vina 1.2.7: https://github.com/ccsb-scripps/AutoDock-Vina
- RCSB PDB 1M17: https://www.rcsb.org/structure/1M17
- PubChem Erlotinib: https://pubchem.ncbi.nlm.nih.gov/compound/176870
- meeko: https://github.com/forlilab/meeko
