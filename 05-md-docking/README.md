# 05 -- MD Simulation + AutoDock Docking

Structure-based drug design pipeline using terminal tools only.
No web platforms (no CB-Dock, no SwissDock, no HADDOCK).

**Target:** EGFR kinase domain + Erlotinib (NSCLC)
**Status:** In progress (production MD running)
**Last updated:** 16 Oct 2026

---

## Table of Contents

1. [Target and Rationale](#target-and-rationale)
2. [Pipeline Overview](#pipeline-overview)
3. [System Details](#system-details)
4. [Directory Structure](#directory-structure)
5. [Software and Versions](#software-and-versions)
6. [Step-by-Step Reproduction](#step-by-step-reproduction)
7. [Results So Far](#results-so-far)
8. [Troubleshooting](#troubleshooting)
9. [Reproducibility Notes](#reproducibility-notes)
10. [Citations](#citations)

---

## Target and Rationale

### Protein

- **Name:** Epidermal Growth Factor Receptor (EGFR) kinase domain
- **PDB:** [1M17](https://www.rcsb.org/structure/1M17) (2.6 A resolution)
- **Chain:** A (312 residues, 2511 heavy atoms)
- **UniProt:** P00533

### Ligand

- **Name:** Erlotinib
- **PubChem CID:** 176870
- **SMILES:** `COCCOc1cc2c(cc1OCCOc)ncnc2Nc1cccc(c1)C#C`
- **Molecular formula:** C22H23N3O4 (52 atoms including H)
- **Class:** 4-anilinoquinazoline (reversible EGFR inhibitor)

### Disease Context

Erlotinib is a first-generation EGFR tyrosine kinase inhibitor
approved for non-small cell lung cancer (NSCLC). It competes with ATP
at the kinase active site.

### Why This Target?

- **Well-characterized binding site:** Met769, Thr766, Lys721
- **Rich literature:** >10,000 published docking studies
- **Small system:** ~28k atoms - feasible on 8 GB RAM
- **High-resolution structure:** 1M17 is 2.6 A with Erlotinib co-crystallized

---

## Pipeline Overview

    +---------------------------------------------------------------+
    | STEP 1: Fetch PDB structures                                  |
    |         Tool: requests, RCSB API                              |
    |         Output: raw/1M17.pdb                                  |
    +---------------------------------------------------------------+
                                  |
                                  v
    +---------------------------------------------------------------+
    | STEP 2: Clean protein (chain A, remove HETATM)                |
    |         Output: clean/egfr_clean.pdb (312 aa, 2511 atoms)     |
    +---------------------------------------------------------------+
                                  |
                                  v
    +---------------------------------------------------------------+
    | STEP 3: Extract ligand (AQ4)                                  |
    |         Output: erlotinib_raw.pdb (29 heavy atoms)            |
    +---------------------------------------------------------------+
                                  |
                                  v
    +---------------------------------------------------------------+
    | STEP 4: Prepare receptor (PDBQT)                              |
    |         Tool: OpenBabel                                       |
    |         Output: egfr_receptor.pdbqt (3050 atoms)              |
    +---------------------------------------------------------------+
                                  |
                                  v
    +---------------------------------------------------------------+
    | STEP 5: Prepare ligand PDBQT from SMILES                      |
    |         Tool: RDKit (ETKDG) + meeko                           |
    |         Output: erlotinib_ligand.pdbqt (30 atoms)             |
    +---------------------------------------------------------------+
                                  |
                                  v
    +---------------------------------------------------------------+
    | STEP 6: Docking (AutoDock Vina)                               |
    |         Grid: 22x22x22 A, exhaustiveness 16                   |
    |         Output: docked_poses.pdbqt (9 modes)                  |
    +---------------------------------------------------------------+
                                  |
                                  v
    +---------------------------------------------------------------+
    | STEP 7: Pose analysis                                         |
    |         Output: best_pose.pdbqt, contacts.csv                 |
    +---------------------------------------------------------------+
                                  |
                                  v
    +---------------------------------------------------------------+
    | STEP 8: GROMACS topology (protein)                            |
    |         Force field: AMBER99SB-ILDN                           |
    |         Output: egfr.top, egfr.gro (5029 atoms)               |
    +---------------------------------------------------------------+
                                  |
                                  v
    +---------------------------------------------------------------+
    | STEP 9: Ligand parameters (AM1-BCC + GAFF2)                   |
    |         Tool: acpype                                          |
    |         Output: ERL_GMX.itp, ERL_GMX.gro (52 atoms)           |
    +---------------------------------------------------------------+
                                  |
                                  v
    +---------------------------------------------------------------+
    | STEP 10: Complex topology                                     |
    |         Output: complex.gro (5081 atoms, charge -8)           |
    +---------------------------------------------------------------+
                                  |
                                  v
    +---------------------------------------------------------------+
    | STEP 11: Solvate + ionize                                     |
    |         Box: Dodecahedron, 11.8 nm                            |
    |         Water: 36256 SOL + 113 Na+ + 105 Cl-                  |
    |         Output: ionized.gro (114,067 atoms, neutral)          |
    +---------------------------------------------------------------+
                                  |
                                  v
    +---------------------------------------------------------------+
    | STEP 12: Energy minimization                                  |
    |         Result: converged in 1283 steps                       |
    |         Epot = -1.85e6 kJ/mol, Fmax = 985 kJ/mol/nm           |
    +---------------------------------------------------------------+
                                  |
                                  v
    +---------------------------------------------------------------+
    | STEP 13: NVT equilibration (100 ps, 300 K)                    |
    |         Result: DONE, avg 300.0 K, 6.62 ns/day                |
    +---------------------------------------------------------------+
                                  |
                                  v
    +---------------------------------------------------------------+
    | STEP 14: NPT equilibration (100 ps, 1 bar)                    |
    |         Result: DONE, avg 300.0 K, 6.07 ns/day                |
    +---------------------------------------------------------------+
                                  |
                                  v
    +---------------------------------------------------------------+
    | STEP 15: Production MD (5 ns)                                 |
    |         Status: IN PROGRESS                                   |
    +---------------------------------------------------------------+
                                  |
                                  v
    +---------------------------------------------------------------+
    | STEP 16: Analysis                                             |
    |         RMSD, RMSF, H-bonds, MM-PBSA, Rg                    |
    +---------------------------------------------------------------+

## System Details

| Property | Value |
|---|---|
| **Protein atoms (heavy)** | 2511 |
| **Protein atoms (with H)** | 5029 |
| **Ligand atoms (heavy)** | 29 |
| **Ligand atoms (with H)** | 52 |
| **Complex atoms** | 5081 |
| **Complex net charge** | -8 e |
| **Water molecules** | 36256 |
| **Na+ ions** | 113 |
| **Cl- ions** | 105 |
| **Total atoms** | 114,067 |
| **Box volume** | 1163 nm?? |
| **Box density** | 993 g/L |
| **Force field** | AMBER99SB-ILDN |
| **Water model** | TIP3P |
| **Simulation temperature** | 300 K |
| **Simulation pressure** | 1 bar |

---

## Directory Structure

    05-md-docking/
    |-- README.md                     (this file)
    |-- CITATION.md                   (references)
    |
    |-- 01-protein-prep/              PDB download + cleaning
    |   |-- 00_fetch_multiple.py      Download 7 EGFR structures
    |   |-- 02_clean_protein.py       Extract chain A, remove HETATM
    |   |-- raw/                      (git-ignored) raw PDB files
    |   `-- clean/
    |       `-- egfr_clean.pdb        Cleaned protein
    |
    |-- 02-ligand-prep/               Erlotinib extraction
    |   |-- 01_extract_ligand.py
    |   `-- erlotinib_raw.pdb
    |
    |-- 03-docking/                   AutoDock Vina pipeline
    |   |-- 02_prepare_receptor.py
    |   |-- 03_prepare_ligand.py
    |   |-- 04_find_pocket.py
    |   |-- 07_extract_best_pose.py
    |   |-- 08_contact_residues.py
    |   |-- egfr_receptor.pdbqt
    |   |-- erlotinib_ligand.pdbqt
    |   |-- erlotinib_ligand.sdf
    |   |-- erlotinib_ligand.pdb
    |   |-- vina_config.txt
    |   |-- docked_poses.pdbqt
    |   |-- best_pose.pdbqt
    |   |-- best_pose.pdb
    |   |-- contacts.csv
    |   `-- contacts.txt
    |
    |-- 04-md-setup/                  MD system preparation
    |   |-- topology/
    |   |   |-- 01_pdb2gmx.sh
    |   |   |-- egfr.top              GROMACS topology
    |   |   |-- egfr.gro              Coordinates
    |   |   `-- posre.itp             Position restraints
    |   |-- ligand_params/
    |   |   |-- 01_acpype.sh
    |   |   `-- ERL.acpype/
    |   |       |-- ERL_GMX.itp       GROMACS ligand params
    |   |       |-- ERL_GMX.gro
    |   |       |-- ERL_AC.frcmod
    |   |       |-- ERL_AC.prmtop
    |   |       `-- ERL_bcc_gaff2.mol2
    |   |-- system/
    |   |   |-- complex.top           Master topology
    |   |   |-- complex.gro           Merged coordinates
    |   |   `-- (component copies)
    |   |-- solvate/
    |   |   |-- boxed.gro             (git-ignored)
    |   |   |-- solvated.gro          (git-ignored)
    |   |   |-- ionized.gro           (git-ignored)
    |   |   |-- em.gro                (git-ignored)
    |   |   |-- em.mdp                Energy min params
    |   |   |-- ions.mdp
    |   |   |-- nvt.mdp               NVT params
    |   |   |-- npt.mdp               NPT params
    |   |   |-- nvt.log               (git-ignored)
    |   |   `-- ...
    |   `-- mdp_files/                (shared mdp templates)
    |
    |-- 05-md-run/                    MD production runs
    |   |-- em/
    |   |-- nvt/
    |   |-- npt/
    |   `-- production/
    |
    |-- 06-md-analysis/               Analysis scripts + figures
    |   |-- data/
    |   `-- figures/
    |
    `-- 07-figures/                   Publication figures
        `-- (ChimeraX, PyMOL renders)

---

## Software and Versions

| Software | Version | Purpose |
|---|---|---|
| Python | 3.11 | Protein/ligand prep, analysis |
| RDKit | 2024.x | Ligand 3D building (ETKDG) |
| meeko | 0.8.0 | Ligand PDBQT writer |
| OpenBabel | 3.2.1 | PDB/QT conversion |
| AutoDock Vina | 1.2.7 | Molecular docking |
| acpype | 2023.10.27 | Ligand AM1-BCC params |
| ambertools | 26.0 | AM1-BCC charges |
| GROMACS | 2026.3 | MD simulation |
| MDAnalysis | 2.10.0 | Trajectory analysis |
| ChimeraX | 1.12 | Visualization |

### Conda Environments

Three isolated environments are used:

    # 1. Protein prep (PDB download, cleaning)
    conda create -n proteomics -c conda-forge -c bioconda \
      python=3.11 pandas numpy matplotlib requests pyteomics pyopenms

    # 2. Docking (Vina + ligand prep)
    conda create -n docking -c conda-forge -c bioconda \
      python=3.11 pandas numpy requests vina openbabel meeko rdkit

    # 3. MD simulation (GROMACS + acpype)
    conda create -n md -c conda-forge -c bioconda \
      python=3.11 numpy matplotlib \
      gromacs openbabel acpype mdanalysis

### Quick Setup with environment.yml

Three conda environments are provided in `envs/`:

    # From repo root
    conda env create -f envs/environment-proteomics.yml
    conda env create -f envs/environment-docking.yml
    conda env create -f envs/environment-md.yml

    # Activate as needed
    conda activate proteomics    # PDB download, GBS analysis
    conda activate docking       # AutoDock Vina, ligand prep
    conda activate md            # GROMACS MD simulation

| Environment | File | Purpose |
|---|---|---|
| `proteomics` | `envs/environment-proteomics.yml` | PDB, GBS pipeline, R/Bioconductor |
| `docking` | `envs/environment-docking.yml` | Vina, meeko, RDKit, OpenBabel |
| `md` | `envs/environment-md.yml` | GROMACS, acpype, MDAnalysis |
---

## Step-by-Step Reproduction

### Prerequisites

- macOS 13+ (Apple Silicon or Intel)
- Miniconda or Miniforge
- ~2 GB free disk space for MD system
- ~8 GB RAM (16 GB recommended)

### Setup

    git clone https://github.com/muberrakarakaya/Bioinfo-Proteomics
    cd Bioinfo-Proteomics

    # Create environments (see above)
    # ...

### Step 1 - Fetch PDB structures

    cd 05-md-docking/01-protein-prep
    conda activate proteomics
    python 00_fetch_multiple.py

Downloads 7 EGFR-related structures: 1M17, 4HJO, 1M14, 2ITY, 4WKQ, 1IEP, 3POZ.

### Step 2 - Clean protein

    python 02_clean_protein.py

Extracts chain A from 1M17, removes HETATM (Erlotinib AQ4 + water).
Output: `clean/egfr_clean.pdb` (312 residues, 2511 heavy atoms).

### Step 3 - Extract ligand

    cd ../02-ligand-prep
    python 01_extract_ligand.py

Extracts AQ4 (Erlotinib) from 1M17.
Output: `erlotinib_raw.pdb` (29 heavy atoms).

### Step 4 - Prepare receptor

    cd ../03-docking
    conda activate docking
    python 02_prepare_receptor.py

OpenBabel: adds H, assigns Gasteiger charges, writes PDBQT.
Output: `egfr_receptor.pdbqt` (3050 atoms).

### Step 5 - Prepare ligand

    python 03_prepare_ligand.py

Uses RDKit + meeko to build ligand from SMILES.
Output: `erlotinib_ligand.pdbqt` (30 atoms, 10 torsions).

### Step 6 - Docking

    python 04_find_pocket.py
    vina --config vina_config.txt --out docked_poses.pdbqt

Grid: 22x22x22 A, exhaustiveness 16, 9 modes.
Runtime: ~2 minutes.

### Step 7 - Pose analysis

    python 07_extract_best_pose.py
    python 08_contact_residues.py

Extracts best mode and identifies contact residues within 4 A.

### Step 8 - GROMACS topology (protein)

    cd ../04-md-setup/topology
    conda activate md
    bash 01_pdb2gmx.sh

Force field: AMBER99SB-ILDN, water: TIP3P, histidine: auto (HID/HIE).
Output: `egfr.top`, `egfr.gro` (5029 atoms with H).

### Step 9 - Ligand parameters

    cd ../ligand_params
    bash 01_acpype.sh

AM1-BCC charges, GAFF2 atom types.
Runtime: ~2 minutes.
Output: `ERL.acpype/ERL_GMX.itp` (52 atoms).

### Step 10 - Complex topology

    cd ../system

    # Copy component files
    cp ../topology/egfr.* .
    cp ../ligand_params/ERL.acpype/ERL_GMX.* .

    # Create complex.top and complex.gro
    # (see system/ folder for merged files)

Output: `complex.top`, `complex.gro` (5081 atoms, net charge -8).

### Step 11 - Solvate and ionize

    cd ../solvate

    # Define box
    gmx editconf -f complex.gro -o boxed.gro -bt dodecahedron -d 1.2 -c

    # Solvate
    gmx solvate -cp boxed.gro -cs spc216.gro -o solvated.gro -p complex.top

    # Ionize (neutralize + 0.15 M NaCl)
    gmx grompp -f ions.mdp -c solvated.gro -p complex.top -o ions.tpr
    echo "SOL" | gmx genion -s ions.tpr -o ionized.gro -p complex.top \
      -pname NA -nname CL -neutral -conc 0.15

Output: `ionized.gro` (114,067 atoms).

### Step 12 - Energy minimization

    gmx grompp -f em.mdp -c ionized.gro -p complex.top -o em.tpr
    gmx mdrun -deffnm em -nt 4

Runtime: ~5 min on M1.
Result: converged in 1283 steps.

### Step 13 - NVT equilibration

    gmx grompp -f nvt.mdp -c em.gro -r em.gro -p complex.top -o nvt.tpr
    gmx mdrun -deffnm nvt -nt 4

Runtime: ~20 min on M1.
Result: 300 K stable, conserved energy.

### Step 14 - NPT equilibration

    gmx grompp -f npt.mdp -c nvt.gro -t nvt.cpt -r nvt.gro -p complex.top -o npt.tpr
    gmx mdrun -deffnm npt -nt 4

Runtime: ~25 min.

### Step 15 - Production MD

    gmx grompp -f md.mdp -c npt.gro -t npt.cpt -p complex.top -o md.tpr
    nohup gmx mdrun -deffnm md -nt 4 > md.log 2>&1 &

Runtime: ~10-18 hours (5 ns).

---

## Results So Far

### Docking (AutoDock Vina 1.2.7)

**Best pose:** -7.72 kcal/mol

| Mode | Affinity (kcal/mol) |
|---|---|
| 1 | **-7.72** |
| 2 | -7.58 |
| 3 | -7.55 |
| 4 | -7.41 |
| 5 | -7.34 |
| 6 | -7.26 |
| 7 | -7.24 |
| 8 | -7.19 |
| 9 | -7.06 |

Literature range: -8.5 to -10.5 kcal/mol.
Difference (1-3 kcal/mol) likely due to smaller grid box, no
crystallographic waters, and moderate exhaustiveness.

### Contact Residues (4 A cutoff)

13 residues identified, **all matching known EGFR-Erlotinib binding site:**

| Residue | Role | Distance (A) |
|---|---|---|
| Glu738 | alphaC helix | 2.71 |
| Lys721 | Catalytic lysine | 3.10 |
| Leu820 | Hinge/DFG | 3.21 |
| Thr830 | Hinge/DFG | 3.25 |
| Asp831 | DFG motif | 3.28 |
| Ala719 | ATP pocket | 3.38 |
| Thr766 | Hinge | 3.44 |
| Phe699 | ATP pocket | 3.45 |
| Val702 | ATP pocket | 3.49 |
| Met769 | Gatekeeper | 3.77 |
| Gly695 | ATP pocket | 3.80 |
| Met742 | Front pocket | 3.85 |
| Leu694 | ATP pocket | 3.85 |

**11 of 13 residues match the ATP-binding pocket**, confirming correct
binding pose prediction.

### MD System (In Progress)

| Stage | Status | Result |
|---|---|---|
| Topology | DONE | 5029 protein atoms |
| Ligand params | DONE | AM1-BCC, GAFF2 |
| Complex | DONE | 5081 atoms, -8 e |
| Solvate | DONE | 114,503 atoms |
| Ionize | DONE | 114,067 atoms, neutral |
| Minimize | DONE | Epot = -1.85e6 kJ/mol |
| NVT | DONE | 100 ps, 300 K stable, 6.62 ns/day |
| NPT | DONE | 100 ps, 300 K, 1 bar, 6.07 ns/day |
| Production | IN PROGRESS | 5 ns, running overnight |

---

## Troubleshooting

### Common Issues

**1. "Fatal error: Invalid order for directive defaults"**

Cause: Force field included twice (in both egfr.top and complex.top).
Fix: Remove `#include "forcefield.itp"` from egfr.top. Only complex.top
should include it.

**2. "Long Bond" warnings during pdb2gmx**

Cause: Disulfide or metal coordination misassignment.
Impact: Minor. Minimization will fix it.

**3. "Detected locale C with character encoding US-ASCII"** (ChimeraX)

Fix: Add to `~/.zshrc`:

    export LC_ALL=en_US.UTF-8
    export LANG=en_US.UTF-8

**4. PDBQT not opening in ChimeraX**

ChimeraX does not natively support PDBQT. Convert to PDB first:

    obabel input.pdbqt -O output.pdb

**5. gseapy install fails (Rust compiler)**

Fix: `pip install gseapy --only-binary :all:`

**6. GROMACS slow on 8 GB RAM**

For 114k atom system:

- Use `-nt 2` instead of `-nt 4` (less memory pressure)
- Reduce trajectory output frequency (`nstxout-compressed = 10000`)
- Consider smaller box (1.0 nm padding instead of 1.2)

### Verification Commands

    # Check topology correctness
    gmx grompp -f test.mdp -c complex.gro -p complex.top -o test.tpr

    # Check system charge
    grep "System has non-zero total charge" grompp.log

    # Check energy conservation (NVT log)
    # Conserved En. should be nearly constant

---

## Reproducibility Notes

### Source Files (Tracked)

- All scripts (.py, .sh)
- All topologies (.top, .itp)
- All parameter files (.frcmod, .prmtop, .mol2)
- All mdp files
- Initial coordinates (complex.gro, ERL_GMX.gro, egfr.gro)
- Analysis outputs (contacts.csv, docked_poses.pdbqt)

### Large Files (Git-Ignored)

- `raw/*.pdb`, `raw/*.cif` - regenerable from RCSB
- `em.gro`, `solvated.gro`, `ionized.gro` - regenerable from scripts
- `*.trr`, `*.xtc`, `*.edr`, `*.tpr` - MD outputs
- `nvt.log`, `npt.log`, `md.log` - run logs

### Reproducibility Checklist

- [x] Fixed random seeds (Vina, NVT velocity generation)
- [x] Explicit versions documented
- [x] All input files committed
- [x] All scripts in git history
- [ ] Production trajectory (5 ns) - pending
- [ ] Analysis results - pending

### Expected Runtime (M1 8GB, 114k atoms)

| Stage | Steps | Runtime |
|---|---|---|
| Minimization | 1283 | ~5 min |
| NVT (100 ps) | 50,000 | ~22 min |
| NPT (100 ps) | 50,000 | ~25 min |
| Production (5 ns) | 2,500,000 | ~14-18 h |

---

## Citations

### Primary Software

**AutoDock Vina:**

> Eberhardt, J., Santos-Martins, D., Tillack, A.F., & Forli, S. (2021).
> AutoDock Vina 1.2.0: New Docking Methods, Expanded Force Field, and
> Python Bindings. *Journal of Chemical Information and Modeling*,
> 61(8), 3891-3898. https://doi.org/10.1021/acs.jcim.1c00203

**GROMACS:**

> Abraham, M.J., Murtola, T., Schulz, R., Pall, S., Smith, J.C.,
> Hess, B., & Lindahl, E. (2015). GROMACS: High performance molecular
> simulations through multi-level parallelism from laptops to
> supercomputers. *SoftwareX*, 1-2, 19-25.
> https://doi.org/10.1016/j.softx.2015.06.001

**AMBER99SB-ILDN:**

> Lindorff-Larsen, K., Piana, S., Palmo, K., Maragakis, P., Klepeis, J.L.,
> Dror, R.O., & Shaw, D.E. (2010). Improved side-chain torsion potentials
> for the Amber ff99SB protein force field. *Proteins*, 78(8), 1950-1958.
> https://doi.org/10.1002/prot.22711

**acpype:**

> Sousa da Silva, A.W., & Vranken, W.F. (2012). ACPYPE - AnteChamber
> PYthon Parser interfacE. *BMC Research Notes*, 5, 367.
> https://doi.org/10.1186/1756-0500-5-367

**meeko:**

> Forli Lab (2024). meeko: Python library for preparing small molecules
> for AutoDock. https://github.com/forlilab/meeko

**RDKit:**

> RDKit: Open-source cheminformatics. https://www.rdkit.org

**OpenBabel:**

> O'Boyle, N.M., Banck, M., James, C.A., Morley, C., Vandermeersch, T.,
> & Hutchison, G.R. (2011). Open Babel: An open chemical toolbox.
> *Journal of Cheminformatics*, 3, 33.
> https://doi.org/10.1186/1758-2946-3-33

**ChimeraX:**

> Pettersen, E.F., Goddard, T.D., Huang, C.C., Meng, E.C., Couch, G.S.,
> Croll, T.I., Morris, J.H., & Ferrin, T.E. (2021). UCSF ChimeraX:
> Structure visualization for researchers, educators, and developers.
> *Protein Science*, 30(1), 70-82. https://doi.org/10.1002/pro.3943

### Experimental Data

**PDB 1M17:**

> Stamos, J., Sliwkowski, M.X., & Eigenbrot, C. (2002). Structure of the
> epidermal growth factor receptor kinase domain alone and in complex
> with a 4-anilinoquinazoline inhibitor. *Journal of Biological Chemistry*,
> 277(48), 46265-46272. https://doi.org/10.1074/jbc.M209033200

### See Also

- [`CITATION.md`](CITATION.md) - full reference list with BibTeX
- [`04-chimera/CITATION.md`](../04-chimera/CITATION.md) - ChimeraX specific

---

## License

UCSF ChimeraX is licensed for academic, non-profit, government, and
personal use. Commercial use requires a separate license.

All scripts in this repository are released under the MIT License.

---

## Author

M??berra Karakaya (2026)
GitHub: [@muberrakarakaya](https://github.com/muberrakarakaya)
