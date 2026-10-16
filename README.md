# Bioinfo-Proteomics -- Study Notes

Self-study log for proteomics bioinformatics and molecular dynamics.
Platform: macOS Apple Silicon, Conda + Rosetta 2.
Started: 9 Oct 2026.

---

## Progress

| Day | Topic | Done | Date |
|-----|-------|------|------|
| 1 | Databases overview + setup | [x] | 9 Oct 2026 |
| 2 | PRIDE / PX API + download | [x] | 10 Oct 2026 |
| 3 | Import + QC + normalization (test data) | [x] | 11 Oct 2026 |
| 4 | Real data: GBS pipeline -- load + log2 + QC | [x] | 11 Oct 2026 |
| 5 | GBS limma + volcano + enrichment | [x] | 13 Oct 2026 |
| 6 | Final report + reproducibility (GBS v1.0.0) | [x] | 15 Oct 2026 |
| 7 | EGFR + Erlotinib docking (AutoDock Vina) | [x] | 15 Oct 2026 |

---

## Day 1 -- Databases Overview + Setup (9 Oct 2026)

### Databases checked

| Database | Content |
|---|---|
| PRIDE | Raw MS/MS spectra, peptide/protein IDs, PTMs, metadata |
| ProteomeXchange | Aggregator of PRIDE + MassIVE + PeptideAtlas + jPOST + iProX |
| MaxQB | MaxQuant-processed datasets, expression atlas |
| PeptideAtlas | Curated peptide/protein catalogs, PTM coverage |
| ProteomicsDB | Human proteome expression (iBAQ, Top3) |

### What each is good for

- **PRIDE** -- find datasets by protein/species, download raw files
- **ProteomeXchange** -- cross-repo search, FTP URLs, PROXI API
- **MaxQB** -- expression comparison across tissues/cell lines
- **PeptideAtlas** -- protein coverage, PTM catalogs
- **ProteomicsDB** -- tissue-level expression baseline

### Setup

    conda create -n proteomics -c conda-forge -c bioconda \
      python=3.11 pandas numpy matplotlib seaborn scipy \
      pyteomics pyopenms requests \
      r-base=4.3 r-essentials \
      bioconductor-msnbase bioconductor-limma \
      bioconductor-msstats bioconductor-qfeatures

Apple Silicon: needed CONDA_SUBDIR=osx-64 + Rosetta 2.

### Tested

- Python imports: OK
- R MSnbase + limma: OK
- pyOpenMS in-silico trypsin digestion of BSA:
  - BSA = 607 aa
  - Trypsin digest = 82 peptides
  - Filtered to 7-40 aa = 42 peptides
  - First peptide mass: WVTFISLLLLFSSAYSR = 2002.0928 Da

---

## Day 2 -- PRIDE v3 + ProteomeXchange (10 Oct 2026)

### API endpoints

- PRIDE v3: https://www.ebi.ac.uk/pride/ws/archive/v3/
- Swagger UI: https://www.ebi.ac.uk/pride/ws/archive/v3/swagger-ui.html
- PROXI: https://proteomecentral.proteomexchange.org/api/proxi/v0.1

| Endpoint | Returns |
|---|---|
| `/proteins/search?accession=X` | `[{id, proteinAccession, projects[]}]` |
| `/search/projects?keyword=X` | `[{accession, title, ...}]` |
| `/projects/{PXD}` | Project metadata |
| PROXI `/datasets/{PXD}` | Aggregated metadata + FTP URL |

### Deprecated (do not use)

- BioMart `prideMart.do` -- retired, 404
- v2 `/proteinevidences` -- 404, use v3 `/proteins/search`

### Tested

- TP53 (P04637) -> 169 PRIDE projects
- FTP path pattern: `ftp://ftp.pride.ebi.ac.uk/pride/data/archive/YYYY/MM/PXDxxxxxx/`

---

## Real Data Reproduction -- GBS Study (COMPLETE)

Reproduction of a published Guillain-Barre Syndrome proteomics study,
end-to-end. Status: **complete**.

### Source

- Repository: https://github.com/NeRveLabBCN/GBS-Proteomics
- Platform: SomaLogic SomaScan 7k
- Design: 20 GBS acute + 20 GBS recovery + 15 healthy controls

### Pipeline

1. **Load & map** (`01_load_and_map.py`)
   - Raw SomaScan RFU -> gene symbols
   - 6939 / 6939 aptamers mapped (100%)

2. **Log2 + QC** (`02_log2_qc.py`)
   - Log2 transform only (paper method)
   - PCA + Spearman correlation
   - Within-group r = 0.87-0.92

3. **limma** (`03_limma.R`)
   - 3 contrasts: Acute-Recovery (paired), Acute-Healthy (adj.),
     Recovery-Healthy (adj.)
   - **Result: 40 / 257 / 442 significant proteins**
   - **logFC Spearman vs paper: 1.000 / 0.959 / 1.000**

4. **Volcano plots** (`04_volcano.py`)
   - Top hits: SAA1, APOC1, C4A/C4B, IDH1, ACP5, L1CAM

5. **Pathway enrichment** (`05_enrichment.py`)
   - 5 / 56 / 208 significant terms (GO BP + KEGG + Reactome)
   - Top: Complement, Innate Immune System, Neuron Death regulation

### Key insight

**Clinical recovery is not molecular recovery.** One year after the
acute phase, GBS patients still show persistent innate immune
activation and ongoing neuron death regulation.

### Outputs

- `04-real-data/GBS/SUMMARY.md` -- executive summary
- `04-real-data/GBS/README.md` -- full documentation with 13 figures
- `04-real-data/GBS/requirements.txt`, `renv.lock` -- reproducibility
- `04-real-data/GBS/results/figures/` -- all figures
- `04-real-data/GBS/results/tables/` -- all tables
- `04-real-data/GBS/results/reference/` -- paper's outputs

### Version

Tagged **v1.0.0** on 15 Oct 2026.

---

## Next Plan -- MD Simulation + AutoDock Docking

A new module for structure-based drug design using terminal tools only
(no web platforms).

### Planned Pipeline

| Step | Tool | Purpose |
|---|---|---|
| 1 | RCSB API + `requests` | Download protein structure (PDB) |
| 2 | `PDBFixer` + `pdb-tools` | Clean structure, add missing atoms |
| 3 | `openbabel` + `meeko` | Prepare ligand (PDBQT) |
| 4 | AutoDock Vina | Docking, binding affinity |
| 5 | `PyMOL` / `PLIP` | Analyze binding site |
| 6 | GROMACS | MD simulation (minimize -> NVT -> NPT -> prod) |
| 7 | `MDAnalysis` + `gmx_MMPBSA` | RMSD, RMSF, H-bonds, MM-PBSA |
| 8 | `matplotlib` + `PyMOL` | Publication-ready figures |

### Location

    Bioinfo-Proteomics/
    `-- 05-md-docking/
        |-- 01-protein-prep/     # PDB download, cleaning
        |-- 02-ligand-prep/      # Ligand from PubChem, PDBQT
        |-- 03-docking/          # AutoDock Vina run, poses
        |-- 04-md-setup/         # GROMACS system build
        |-- 05-md-run/           # Minimize, NVT, NPT, production
        |-- 06-md-analysis/      # RMSD, RMSF, MM-PBSA
        `-- 07-figures/          # Final images

### Target

To be decided. Requirements:
- Protein with known PDB structure
- At least one known or predicted ligand
- Biological relevance to a disease of interest

### Status

Docking complete (EGFR + Erlotinib, best -7.72 kcal/mol).
Next: GROMACS MD simulation.

---

## Installation

### Prerequisites

- macOS 13+ (Apple Silicon or Intel) or Linux
- [Miniconda](https://docs.conda.io/en/latest/miniconda.html) or Miniforge
- Git

### Clone and Setup

    git clone https://github.com/muberrakarakaya/Bioinfo-Proteomics
    cd Bioinfo-Proteomics

### Create Conda Environments

Three environments are provided in `envs/`:

    conda env create -f envs/environment-proteomics.yml
    conda env create -f envs/environment-docking.yml
    conda env create -f envs/environment-md.yml

| Environment | File | Purpose |
|---|---|---|
| `proteomics` | `envs/environment-proteomics.yml` | PDB prep, GBS pipeline, R/Bioconductor |
| `docking` | `envs/environment-docking.yml` | AutoDock Vina, meeko, RDKit, OpenBabel |
| `md` | `envs/environment-md.yml` | GROMACS, acpype, MDAnalysis |

### Activate

    conda activate proteomics   # PDB prep, GBS analysis
    conda activate docking      # Molecular docking
    conda activate md           # MD simulation

### Apple Silicon Note

Some Bioconductor packages are not yet available for ARM64.
If `environment-proteomics.yml` fails:

    CONDA_SUBDIR=osx-64 conda env create -f envs/environment-proteomics.yml
    conda activate proteomics
    conda config --env --set subdir osx-64

Requires Rosetta 2: `softwareupdate --install-rosetta --agree-to-license`
