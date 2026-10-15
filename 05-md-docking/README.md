# 05 -- MD Simulation + AutoDock Docking

Structure-based drug design using terminal tools only.
No web platforms (no CB-Dock, no SwissDock, no HADDOCK).

## Pipeline

    PDB structure   ->   protein prep   ->   cleaned protein
                                                |
    PubChem ligand  ->   ligand prep    ->   PDBQT ligand
                                                |
                                                v
                                        AutoDock Vina docking
                                                |
                                                v
                                        top poses (PDBQT)
                                                |
                                                v
                                        GROMACS MD setup
                                                |
                                                v
                                        Minimize -> NVT -> NPT -> Production
                                                |
                                                v
                                        Analysis (RMSD, RMSF, MM-PBSA)
                                                |
                                                v
                                        Publication-ready figures

## Folder Structure

| Folder | Purpose |
|---|---|
| `01-protein-prep/` | Download PDB, clean, add H, fix missing atoms |
| `02-ligand-prep/` | Download ligand, convert to PDBQT |
| `03-docking/` | AutoDock Vina config, receptor/ligand, poses |
| `04-md-setup/` | GROMACS topology, box, solvate, ions |
| `05-md-run/` | Minimization, NVT, NPT, production |
| `06-md-analysis/` | RMSD, RMSF, H-bonds, MM-PBSA |
| `07-figures/` | Final images for publication |

## Environment

Two conda environments (see top-level README for details):

    # Docking
    conda create -n docking -c conda-forge -c bioconda \
      python=3.11 pandas numpy requests \
      vina openbabel meeko

    # MD
    conda create -n md -c conda-forge -c bioconda \
      python=3.11 pandas numpy matplotlib \
      gromacs openbabel acpype mdanalysis

## RAM Requirements

See main README's "Environment Notes" for RAM budget.
Small-medium protein MD (30k-60k atoms) works on 8 GB RAM
with careful parameter choices. See module notes.

## Status

- Folder structure: created
- Target selection: pending
- Scripts: to be written
