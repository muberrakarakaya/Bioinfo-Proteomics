# 01 -- Databases

Practical usage of proteomics databases.

## Contents

| Folder | Database | Focus |
|---|---|---|
| `01-pride/` | PRIDE | v3 REST API, protein-to-project mapping |
| `02-proteomexchange/` | ProteomeXchange | Dataset search, PROXI API, FTP |

## Key URLs

- PRIDE: https://www.ebi.ac.uk/pride
- PRIDE API v3: https://www.ebi.ac.uk/pride/ws/archive/v3/
- PRIDE Swagger: https://www.ebi.ac.uk/pride/ws/archive/v3/swagger-ui.html
- ProteomeXchange: https://proteomecentral.proteomexchange.org
- PROXI API: https://proteomecentral.proteomexchange.org/api/proxi/v0.1

## Quick Commands

    # Find all PRIDE projects containing a protein
    python scripts/01_pride_query.py P04637 --list-projects --limit 20 --titles

    # Download a dataset
    bash scripts/02_download.sh PXD000464 2014 01

    # Get ProteomeXchange metadata
    curl -s "https://proteomecentral.proteomexchange.org/api/proxi/v0.1/datasets/PXD000001"

## Real Result (Day 2)

    Protein: TP53 (P04637)
    Projects found in PRIDE: 169
    First result: PXD002270 -- "An impaired respiratory electron chain..."
