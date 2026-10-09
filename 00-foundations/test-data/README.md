# Test Data

## Test Organisms

| Organism | Size | Why |
|---|---|---|
| S. cerevisiae (yeast) | ~12 Mb | Small, fast, low RAM |
| Drosophila (fruit fly) | ~140 Mb | Medium size |
| Human cell line (K562/HEK293) | ~3 Gb | Realistic but heavy |

## Recommendation: Use Pre-computed MaxQuant Output

Instead of running a search engine from scratch (MaxQuant, MSFragger
require ~16 GB RAM), use a pre-computed proteinGroups.txt:

- PRIDE: https://www.ebi.ac.uk/pride
- ProteomeXchange: https://proteomecentral.proteomexchange.org
- LFQ-Analyst demo data: https://analyst-suites.org/apps/lfq-analyst-dev/

## Datasets to Use (Day 2)

1. PXD000001 -- Classic test dataset (PRIDE)
2. PXD043985 -- S. cerevisiae label-free (example)
3. LFQ-Analyst demo data -- for web tools

## Download Location

    data/raw/<DATASET_ACCESSION>/

These folders are excluded from Git via .gitignore.
