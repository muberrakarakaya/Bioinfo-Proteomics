# ProteomeXchange -- Usage Guide

## Overview

ProteomeXchange (PX) is a consortium that provides a single point of
submission and access for proteomics data. It aggregates datasets from:

- PRIDE (EBI, UK)
- MassIVE (UCSD, USA)
- PeptideAtlas (ISB, USA)
- jPOST (Japan)
- iProX (China)

- URL: https://proteomecentral.proteomexchange.org
- API (PROXI): https://proteomecentral.proteomexchange.org/api/proxi/v0.1

## Web Interface

### Searching for Datasets

1. Go to https://proteomecentral.proteomexchange.org
2. Use the left sidebar to filter by species
3. Enter keywords (protein name, PTM, disease, etc.)
4. Click Search

### Dataset Details

Each dataset page shows:

| Field | Description |
|---|---|
| Accession | PXDxxxxxx, MSVxxxxxx, etc. |
| Title | Dataset title |
| Description | Experiment summary |
| Hosting Repository | PRIDE, MassIVE, etc. |
| Announce Date | When it became public |
| Species | Organism(s) studied |
| Instrument | MS instrument used |
| Modification List | PTMs measured |
| FTP Location | Direct download URL |

## PROXI API

### Get Dataset Metadata

    curl -s "https://proteomecentral.proteomexchange.org/api/proxi/v0.1/datasets/PXD000001" \
      | python -m json.tool

### Response Fields

    {
      "id": "PXD000001",
      "title": "...",
      "species": "Erwinia carotovora",
      "instrument": "...",
      "repository": "PRIDE",
      "ftp_url": "ftp://ftp.pride.ebi.ac.uk/pride/data/archive/2012/03/PXD000001"
    }

### Python Example

    import requests

    def get_dataset(accession):
        url = f"https://proteomecentral.proteomexchange.org/api/proxi/v0.1/datasets/{accession}"
        r = requests.get(url, timeout=30)
        r.raise_for_status()
        return r.json()

    data = get_dataset("PXD000001")
    print(f"Title:   {data.get('title')}")
    print(f"Species: {data.get('species')}")
    print(f"FTP:     {data.get('ftp_url')}")

## FTP Download

The FTP location is shown on each dataset page. General pattern:

    ftp://ftp.pride.ebi.ac.uk/pride/data/archive/YYYY/MM/PXDxxxxxx/

Use wget:

    wget -r -np -nH --cut-dirs=5 \
      ftp://ftp.pride.ebi.ac.uk/pride/data/archive/2012/03/PXD000001/ \
      -P data/raw/PXD000001/

## Relationship to PRIDE

- ProteomeXchange is the aggregator -- it indexes datasets from all members.
- PRIDE is the hosting repository for most PXD accessions.
- Same accession can be viewed in both:
  - https://proteomecentral.proteomexchange.org/cgi/GetDataset?ID=PXD000001
  - https://www.ebi.ac.uk/pride/archive/projects/PXD000001

## Notes

- PROXI is the recommended programmatic interface for PX metadata.
- FTP access to PRIDE files is fastest for bulk downloads.
- pridepy provides a higher-level Python CLI.
