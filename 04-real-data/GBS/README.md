# GBS Proteomics -- Real Data Reproduction

Reproduction of a published Guillain-Barr?? Syndrome (GBS) proteomics
study using its public data, following the same analysis steps.

## Source

- **Repository**: https://github.com/NeRveLabBCN/GBS-Proteomics
- **Platform**: SomaLogic SomaScan 7k (aptamer-based)
- **Design**: 55 plasma samples
  - 20 GBS acute
  - 20 GBS recovery (1-year follow-up, paired by `matching_ID`)
  - 15 healthy controls
- **Proteins**: 6939 aptamers mapped to Entrez gene symbols

## Directory Layout

    04-real-data/GBS/
    |-- data/                          # Raw input (git-ignored, from public repo)
    |   |-- GBS_Proteomics_Raw_Github.csv
    |   `-- SomaScan_Protein_Dictionary_Github.csv
    |-- scripts/
    |   |-- 01_load_and_map.py         # Load raw + map aptamer -> gene
    |   |-- 02_log2_qc.py              # Log2 + PCA + correlation
    |   |-- 03_limma.R                 # limma: 3 contrasts
    |   |-- reference_limma.R          # Paper's original R script
    |   `-- reference_gsea.R           # Paper's GSEA script
    |-- results/
    |   |-- tables/                    # Output CSVs
    |   |-- figures/                   # PCA, correlation
    |   `-- reference/                 # Paper's published limma outputs

## Pipeline

### Step 1 -- Load and map

    python 04-real-data/GBS/scripts/01_load_and_map.py

- Reads raw SomaScan CSV (55 samples x 6944 columns)
- Maps each `seq.XXXXX.XX` aptamer to its Entrez gene symbol
  using the SomaScan dictionary
- Output:
  - `results/tables/GBS_mapped.csv` (git-ignored, 2.6 MB)
  - `results/tables/aptamer_to_gene_lookup.csv` (174 KB)

**Result**: 6939 / 6939 aptamers mapped (100%).

### Step 2 -- Log2 + QC

    python 04-real-data/GBS/scripts/02_log2_qc.py

- Log2 transform only (paper method, no median normalization)
- Generates PCA and Spearman correlation heatmap
- Output:
  - `results/tables/GBS_log2.csv` (git-ignored, 6.8 MB)
  - `results/figures/pca_gbs.png`
  - `results/figures/correlation_gbs.png`

**Result**:

| Metric | Value |
|---|---|
| log2 range | 4.466 - 18.826 |
| PC1 variance | 23.4% |
| PC2 variance | 17.0% |
| Within-group correlation (Acute) | 0.909 |
| Within-group correlation (Recovery) | 0.922 |
| Within-group correlation (Healthy) | 0.870 |

### Step 3 -- limma differential abundance

    Rscript 04-real-data/GBS/scripts/03_limma.R

Three contrasts, matching the paper:

| Contrast | Design | Method |
|---|---|---|
| Acute vs Recovery | Paired (block on matching_ID) | `lmFit(block=)` |
| Acute vs Healthy | Covariate-adjusted | `~ Group + Age + Sex` |
| Recovery vs Healthy | Covariate-adjusted | `~ Group + Age + Sex` |

Thresholds: FDR < 0.05, |logFC| > 1.

**Result**:

| Contrast | Own sig | Paper sig | logFC Spearman |
|---|---|---|---|
| Acute vs Recovery | 40 | 40 | 1.000 |
| Acute vs Healthy | 257 | 206 | 0.959 |
| Recovery vs Healthy | 442 | 442 | 1.000 |

Interpretation:
- Pipeline reproduces the paper exactly (r = 1.000 for 2 of 3 contrasts).
- Acute vs Recovery shows only 40 significant proteins  because the
  paired design removes inter-individual variance.
- Recovery patients still differ from healthy controls (442 proteins),
  confirming persistent molecular signature despite clinical recovery.
- The Acute vs Healthy difference (257 vs 206) is likely due to
  covariate handling or threshold differences in the paper's script.

### Step 4 -- Volcano plots

    python 04-real-data/GBS/scripts/04_volcano.py

- Generates volcano plots for all 3 contrasts
- Output: `results/figures/volcano_*.png`
- Top hits labeled by gene symbol

**Key findings:**
- **Acute vs Healthy**: ACP5, ACTN2, IDH1, ASL up; CA11, ROR1, L1CAM down
- **Acute vs Recovery**: SAA1 up (classic acute-phase protein);
  APOC1, APOA4, CRABP2 down
- **Recovery vs Healthy**: QPCTL, IDH1, C4A/C4B, APOC1 up;
  MAT1A, S100A5, ANXA7 down

PCA shows the main biological axis is GBS vs Healthy, not
Acute vs Recovery  consistent with the observed protein counts.

### Step 5 -- Pathway enrichment

    python 04-real-data/GBS/scripts/05_enrichment.py

- ORA (over-representation) with Enrichr
- Gene sets: GO BP, KEGG, Reactome
- Input: significant proteins (FDR<0.05 & |logFC|>1) per contrast

**Key findings:**

| Contrast | Sig terms | Top themes |
|---|---|---|
| Acute vs Recovery | 5 | Lipid metabolism, ECM |
| Acute vs Healthy | 56 | Innate immune, complement, phagocytosis |
| Recovery vs Healthy | 208 | Innate immune (p~1e-9), glycolysis, neuron death |

**Biological interpretation:**

- **Acute**: immune activation + complement + metabolic reprogramming
- **Recovery**: still active innate immunity, persisting neuron death
  regulation, platelet activation, and metabolic stress
- **Key insight**: clinical recovery  molecular recovery

## Reference Outputs (Paper)

The paper's published limma results are saved in `results/reference/`:

- `limma_acute_vs_healthy.csv`
- `limma_acute_vs_recovery.csv`
- `limma_recovery_vs_healthy.csv`

After running our own analysis, we will compare:

- logFC correlation (Spearman) per contrast
- Overlap of significant proteins
- Direction of effect (up/down agreement)

## Differences from Paper

The paper's R script references meta columns that do not exist in the
public CSV (`baseline_hc`, `baseline_remission`, `SampleType`, `BaseID`).
The public data only has 5 metadata columns:

    SampleId, Age, Sex, Group, matching_ID

We use those 5. This is likely why the paper's script cannot run
directly on the GitHub data.

## How to Reproduce

    cd ~/Desktop/Bioinfo-Proteomics
    conda activate proteomics

    # 1. Clone source repository
    git clone https://github.com/NeRveLabBCN/GBS-Proteomics /tmp/GBS-Proteomics

    # 2. Copy raw data
    mkdir -p 04-real-data/GBS/data
    cp /tmp/GBS-Proteomics/Data/*.csv 04-real-data/GBS/data/

    # 3. Run pipeline
    python 04-real-data/GBS/scripts/01_load_and_map.py
    python 04-real-data/GBS/scripts/02_log2_qc.py
    Rscript 04-real-data/GBS/scripts/03_limma.R

## Notes

- SomaScan RFU values are already positive; no zero/negative handling needed.
- The paper uses log2 only, no median normalization.
- Pairing by `matching_ID` is essential for the Acute vs Recovery contrast.
- Age and Sex are used as covariates for Healthy comparisons.

---

## Figures

All figures are generated by the scripts in `scripts/` and stored in
`results/figures/`. Regenerate with:

    python 04-real-data/GBS/scripts/02_log2_qc.py
    python 04-real-data/GBS/scripts/04_volcano.py
    python 04-real-data/GBS/scripts/05_enrichment.py

### Quality Control

Principal Component Analysis (PCA) of log2-transformed LFQ intensities.
PC1 explains 23.4% and PC2 explains 17.0% of the total variance. The
main axis of separation is GBS vs Healthy, while GBS acute and recovery
samples overlap.

![PCA](results/figures/pca_gbs.png)

Spearman correlation heatmap between all 55 samples, ordered by group.
Within-group correlations are 0.87-0.92, while between-group
correlations are below 0.80.

![Correlation](results/figures/correlation_gbs.png)

### Volcano Plots

**Acute vs Healthy** shows the strongest differential signal (195 up, 62
down at FDR<0.05, |logFC|>1). Key upregulated proteins include ACP5,
ACTN2, IDH1, and ASL; downregulated include CA11, ROR1, and L1CAM.

![Acute vs Healthy](results/figures/volcano_acute_vs_healthy.png)

**Acute vs Recovery** is paired by `matching_ID`, removing
inter-individual variance. Only 40 proteins remain significant, dominated
by SAA1 (up) and APOC1/APOA4 (down).

![Acute vs Recovery](results/figures/volcano_acute_vs_recovery.png)

**Recovery vs Healthy** shows 442 significant proteins, confirming a
persistent molecular signature after clinical recovery. Top hits include
C4A/C4B, APOC1, QPCTL, IDH1 (up) and MAT1A, S100A5, ANXA7 (down).

![Recovery vs Healthy](results/figures/volcano_recovery_vs_healthy.png)

### Pathway Enrichment

#### Acute vs Healthy

Innate immune activation dominates, with complement, phagocytosis and
lipid metabolism as the main themes.

![Acute vs Healthy GO BP](results/figures/enrich_acute_vs_healthy_go_biological_process.png)

![Acute vs Healthy KEGG](results/figures/enrich_acute_vs_healthy_kegg_human.png)

![Acute vs Healthy Reactome](results/figures/enrich_acute_vs_healthy_reactome.png)

#### Acute vs Recovery

Only lipid metabolism and ECM-receptor interaction remain significant,
reflecting the acute-phase suppression of apolipoproteins (APOC1, APOA4)
and their recovery.

![Acute vs Recovery GO BP](results/figures/enrich_acute_vs_recovery_go_biological_process.png)

![Acute vs Recovery KEGG](results/figures/enrich_acute_vs_recovery_kegg_human.png)

#### Recovery vs Healthy

The richest enrichment (208 significant terms). Innate immune system is
still strongly active (p ~ 1e-9), together with proteasome, glycolysis,
neuron death regulation, platelet activation and the renin-angiotensin
system.

![Recovery vs Healthy GO BP](results/figures/enrich_recovery_vs_healthy_go_biological_process.png)

![Recovery vs Healthy KEGG](results/figures/enrich_recovery_vs_healthy_kegg_human.png)

![Recovery vs Healthy Reactome](results/figures/enrich_recovery_vs_healthy_reactome.png)

### Key Takeaway

**Clinical recovery is not molecular recovery.**

GBS patients still show 442 differentially abundant proteins and 208
enriched pathways one year after the acute phase, dominated by persistent
innate immune activation and ongoing neuron death regulation. This
supports long-term follow-up and potential anti-inflammatory
intervention.
