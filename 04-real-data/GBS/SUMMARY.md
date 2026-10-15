# GBS Proteomics -- Executive Summary

**Date:** 13-15 October 2026
**Status:** Complete
**Repository:** https://github.com/muberrakarakaya/Bioinfo-Proteomics

---

## One-Paragraph Summary

We reproduced a published Guillain-Barre Syndrome (GBS) proteomics
study using its public SomaScan 7k dataset (55 plasma samples: 20 acute,
20 recovery, 15 healthy controls). After mapping 6939 aptamers to gene
symbols and applying log2 transformation, we ran limma differential
abundance analysis on three contrasts. Our results match the published
outputs almost exactly (Spearman r = 1.000 for two contrasts, 0.959 for
the third). Pathway enrichment revealed a persistent molecular signature
in recovery patients -- innate immune activation and neuron death
regulation remain elevated one year after the acute phase, even though
patients are clinically recovered. **Clinical recovery is not molecular
recovery.**

---

## Key Numbers

| Metric | Value |
|---|---|
| Samples | 55 (20 acute + 20 recovery + 15 healthy) |
| Proteins (aptamers) | 6939 |
| Aptamers mapped to genes | 6939 / 6939 (100%) |
| Log2 range | 4.47 - 18.83 |
| PC1 + PC2 variance | 23.4% + 17.0% = 40.4% |
| Within-group correlation | 0.87 - 0.92 |

---

## Differential Abundance (limma)

| Contrast | Significant proteins | vs Paper | logFC r |
|---|---|---|---|
| Acute vs Recovery (paired) | 40 | 40 | **1.000** |
| Acute vs Healthy (adj.) | 257 | 206 | **0.959** |
| Recovery vs Healthy (adj.) | 442 | 442 | **1.000** |

Thresholds: FDR < 0.05, |logFC| > 1.

---

## Top Protein Hits

**Acute vs Healthy:**
- Up: ACP5, ACTN2, IDH1, ASL
- Down: CA11, ROR1, FMOD, L1CAM

**Acute vs Recovery (paired):**
- Up: SAA1 (acute-phase protein)
- Down: APOC1, APOA4, CRABP2, THBS4

**Recovery vs Healthy:**
- Up: C4A/C4B, APOC1, QPCTL, IDH1
- Down: MAT1A, S100A5, ANXA7, PSMB4

---

## Pathway Enrichment (ORA)

| Contrast | Sig terms | Dominant themes |
|---|---|---|
| Acute vs Recovery | 5 | Lipid metabolism, ECM-receptor |
| Acute vs Healthy | 56 | Innate immune, complement, phagocytosis |
| Recovery vs Healthy | 208 | Innate immune (p~1e-9), glycolysis, neuron death |

**Top pathways:**

- **Complement and coagulation cascades** (KEGG) -- acute and recovery
- **Innate Immune System** (Reactome) -- strongest in recovery (p ~ 1e-9)
- **Neuron Death regulation** (GO BP) -- persists in recovery
- **Glycolysis / Gluconeogenesis** (KEGG) -- metabolic reprogramming
- **Renin-angiotensin system** (KEGG) -- autonomic dysfunction

---

## Biological Interpretation

### Acute Phase
Immune activation, complement cascade, phagocytosis, and acute-phase
response (SAA1 up, APOC1/APOA4 down). Classic inflammatory response to
GBS onset.

### Recovery Phase (1 year post-acute)
Despite clinical recovery, patients still show:
- **Persistent innate immune activation** (Reactome: Innate Immune System, p ~ 1e-9)
- **Ongoing neuron death regulation** (GO: Regulation Of Neuron Death)
- **Metabolic stress** (Proteasome, Glycolysis, Fructose metabolism)
- **Platelet activation + Hemostasis** (thrombosis risk)
- **Renin-angiotensin system** changes (autonomic dysfunction)

### Clinical Implication
GBS patients may benefit from:
- Long-term immune monitoring (> 1 year)
- Anti-inflammatory intervention trials
- Cardiovascular risk assessment

---

## Reproducibility

    # Clone the source repository
    git clone https://github.com/NeRveLabBCN/GBS-Proteomics /tmp/GBS-Proteomics
    cp /tmp/GBS-Proteomics/Data/*.csv 04-real-data/GBS/data/

    # Run pipeline
    cd Bioinfo-Proteomics
    conda activate proteomics
    pip install -r 04-real-data/GBS/requirements.txt

    python 04-real-data/GBS/scripts/01_load_and_map.py
    python 04-real-data/GBS/scripts/02_log2_qc.py
    Rscript 04-real-data/GBS/scripts/03_limma.R
    python 04-real-data/GBS/scripts/04_volcano.py
    python 04-real-data/GBS/scripts/05_enrichment.py

See `README.md` for full details and figures.

---

## Citation

Original study: NeRveLabBCN/GBS-Proteomics

Platform: SomaLogic SomaScan 7k
