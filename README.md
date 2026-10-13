# Bioinfo-Proteomics -- Study Notes

Private learning repo. Not for public until finished.

Platform: macOS Apple Silicon, Conda + Rosetta 2
Started: 10 Oct 2026

---

## Progress

| Day | Topic | Done | Date |
|-----|-------|------|------|
| 1 | Databases overview + setup | [x] | 9 Oct 2026 |
| 2 | PRIDE / PX API + download | [x] | 10 Oct 2026 |
| 3 | Import + QC + normalization (test data) | [x] | 11 Oct 2026 |
| 4 | Real data: GBS pipeline -- load + log2 + QC | [x] | 11 Oct 2026 |
| 5 | GBS limma + volcano plots + enrichment | [x] | 13 Oct 2026 |
| 6 | Final report + reproducibility bundle | [ ] | -- |
| 7 | Final report + renv.lock | [ ] | -- |
---

## Day 1 -- Databases Overview + Setup (10 Oct 2026)

### Checked

- PRIDE -- https://www.ebi.ac.uk/pride
- ProteomeXchange -- https://proteomecentral.proteomexchange.org
- MaxQB -- https://maxqb.biochem.mpg.de
- PeptideAtlas -- https://www.peptideatlas.org
- ProteomicsDB -- https://www.proteomicsdb.org

### What each gives

| Database | Content |
|---|---|
| PRIDE | Raw MS/MS spectra, peptide/protein IDs, PTMs, metadata |
| ProteomeXchange | Aggregator of PRIDE + MassIVE + PeptideAtlas + jPOST + iProX |
| MaxQB | MaxQuant-processed datasets, expression atlas (11 cell lines, 26 mouse tissues) |
| PeptideAtlas | Curated peptide/protein catalogs, PTM coverage |
| ProteomicsDB | Human proteome expression (iBAQ, Top3) |

### What I can use them for

- **PRIDE** -- find datasets by protein/species, download raw files
- **ProteomeXchange** -- cross-repo search, get FTP URLs, PROXI API for metadata
- **MaxQB** -- compare protein expression across tissues/cell lines
- **PeptideAtlas** -- check protein coverage, PTM catalogs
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
- pyOpenMS in-silico trypsin digestion of BSA
  - BSA = 607 aa
  - Trypsin digest = 82 peptides
  - Filtered to 7-40 aa = 42 peptides
  - First peptide mass: WVTFISLLLLFSSAYSR = 2002.0928 Da

---

## Day 2 -- PRIDE v3 + ProteomeXchange (10 Oct 2026)

### Checked

- PRIDE v3 API: https://www.ebi.ac.uk/pride/ws/archive/v3/
- Swagger UI: https://www.ebi.ac.uk/pride/ws/archive/v3/swagger-ui.html
- ProteomeXchange PROXI: https://proteomecentral.proteomexchange.org/api/proxi/v0.1

### What each endpoint gives

| Endpoint | Returns |
|---|---|
| `/proteins/search?accession=X` | `[{id, proteinAccession, projects[]}]` |
| `/search/projects?keyword=X` | `[{accession, title, ...}]` |
| `/projects/{PXD}` | Project metadata (title, species, instrument, date) |
| `/projects/{PXD}/files` | File listing |
| PROXI `/datasets/{PXD}` | Aggregated metadata + FTP URL |

### What I can use them for

- **Find all projects with a protein** -- `/proteins/search`
- **Find projects by keyword** -- `/search/projects`
- **Get FTP download URL** -- PROXI or PRIDE project page
- **Bulk download** -- FTP via `wget -r -np -nH --cut-dirs=5`
- **Automate** -- `pridepy` CLI (pip install pridepy)

### Deprecated (do not use)

- BioMart `prideMart.do` -- retired, 404
- v2 `/proteinevidences` -- 404, use v3 `/proteins/search`

### Tested

- TP53 (P04637) -> 169 PRIDE projects
- First 5 titles fetched:
  - PXD002270 -- "An impaired respiratory electron chain triggers retrograde r..."
  - PXD003698 -- "Identification of CDK8 and CDK19 substrates..."
  - PXD005285 -- "SMAD2/3 interactome in human pluripotent stem cells"
  - PXD005514 -- "TUMOUR KINOME RE-WIRING GOVERNS RESISTANCE TO PALBOCICLIB..."
  - PXD006638 -- "An OMICS perspective on N-terminal Methionine Excision"

### FTP path pattern

    ftp://ftp.pride.ebi.ac.uk/pride/data/archive/YYYY/MM/PXDxxxxxx/

---

## Day 3 -- Web Tools (next)

### To check

- LFQ-Analyst -- https://analyst-suites.org/apps/lfq-analyst-dev/
- MSAID -- https://platform.msaid.io
- CURTAIN -- https://curtain.proteo.info
- STRING -- https://string-db.org
- Enrichr -- https://maayanlab.cloud/Enrichr/

### To find out

- What input format each tool needs
- What output each produces
- Which ones work without login
- Which ones keep data private

---

## Real Data Reproduction -- GBS Study

Beyond the synthetic test pipeline, this repo now reproduces a
published proteomics study end-to-end.

### Source
- Repository: https://github.com/NeRveLabBCN/GBS-Proteomics
- Platform: SomaLogic SomaScan 7k
- Design: 20 GBS acute + 20 GBS recovery + 15 healthy controls

### Pipeline
1. **Load & map** (`01_load_and_map.py`)
   - Raw SomaScan RFU -> gene symbols via SomaScan dictionary
   - 6939 / 6939 aptamers mapped (100%)

2. **Log2 + QC** (`02_log2_qc.py`)
   - Log2 transform only (paper method)
   - PCA + Spearman correlation
   - Result: within-group r = 0.87-0.92

3. **limma** (`03_limma.R`) -- DONE
   - 3 contrasts: Acute-Recovery (paired), Acute-Healthy (adj.),
     Recovery-Healthy (adj.)
   - Result: 40 / 257 / 442 significant proteins
   - logFC Spearman vs paper: **1.000 / 0.959 / 1.000**

4. **Volcano plots** (`04_volcano.py`) -- DONE
   - Top hits: SAA1, APOC1, C4A/C4B, IDH1, ACP5, L1CAM
   - Key insight: persistent molecular signature in recovery

### Outputs
- `04-real-data/GBS/results/figures/` -- PCA, correlation
- `04-real-data/GBS/results/tables/` -- maps, log2 matrix, limma results
- `04-real-data/GBS/results/reference/` -- paper's published outputs
---

## Day 4 -- Import + QC (planned)

### To check

- pandas read proteinGroups.txt
- MSnbase read mzML
- limma normalizeBetweenArrays
- Filter: Reverse, Potential contaminant, Only identified by site

---

## Day 5 -- Differential Expression (planned)

### To check

- limma lmFit + eBayes
- BH correction
- Volcano plot

---

## Day 6 -- Enrichment (planned)

### To check

- clusterProfiler enrichGO
- STRING network
- pheatmap heatmap

---

## Day 7 -- Report (planned)

### To check

- R Markdown
- renv::snapshot()
- Git tag v1.0.0

---

## Scripts

    scripts/00_setup.sh              # Conda env setup
    scripts/01_pride_query.py        # PRIDE v3 protein -> projects
    scripts/02_download.sh           # FTP dataset download
    scripts/03_pyopenms_intro.py     # In-silico trypsin digestion

## Warnings to ignore

- `mzR has been built against a different Rcpp version` -- harmless
- `Determination of memory status is not supported` -- pyOpenMS on ARM
---

## Extended Plan (Days 8-14): Structure + Docking + MD

### Day 8 -- Protein structure
- Sources: RCSB PDB, AlphaFold DB, PDBe
- Tools: requests, pdb-tools, PDBFixer

### Day 9 -- Ligand retrieval
- Sources: PubChem, ZINC20, ChEMBL
- Tools: requests, openbabel, meeko

### Day 10 -- Docking
- Tool: AutoDock Vina
- Env: conda create -n docking ...

### Day 11 -- Web docking
- CB-Dock2, SwissDock, HADDOCK

### Day 12 -- MD setup
- Tool: GROMACS
- Env: conda create -n md ...

### Day 13 -- MD run
- Minimize -> NVT -> NPT -> production

### Day 14 -- MD analysis
- RMSD, RMSF, H-bonds, MM-PBSA

---

## Real Data Reproduction -- GBS Study

Beyond the synthetic test pipeline, this repo reproduces a published
proteomics study end-to-end.

### Source
- Repository: https://github.com/NeRveLabBCN/GBS-Proteomics
- Platform: SomaLogic SomaScan 7k
- Design: 20 GBS acute + 20 GBS recovery + 15 healthy controls

### Pipeline
1. **Load & map** (`01_load_and_map.py`)
   - Raw SomaScan RFU -> gene symbols via SomaScan dictionary
   - 6939 / 6939 aptamers mapped (100%)

2. **Log2 + QC** (`02_log2_qc.py`)
   - Log2 transform only (paper method)
   - PCA + Spearman correlation
   - Within-group r = 0.87 - 0.92

3. **limma** (`03_limma.R`) -- script ready, will run next session
   - 3 contrasts: Acute-Recovery (paired), Acute-Healthy (adj.),
     Recovery-Healthy (adj.)

See `04-real-data/GBS/README.md` for details.
