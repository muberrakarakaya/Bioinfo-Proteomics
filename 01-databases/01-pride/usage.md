# PRIDE Database -- Usage Guide

## Overview

PRIDE (PRoteomics IDEntifications database) is a centralized, standards-compliant
repository of protein and peptide identifications, mass spectra, and metadata.
Hosted by EMBL-EBI.

- URL: https://www.ebi.ac.uk/pride
- API v3 (current): https://www.ebi.ac.uk/pride/ws/archive/v3/
- Swagger UI: https://www.ebi.ac.uk/pride/ws/archive/v3/swagger-ui.html
- Python client: https://github.com/PRIDE-Archive/pridepy

## Deprecation Notice

| Interface | Status |
|---|---|
| PRIDE BioMart (`prideMart.do`) | Retired |
| API v2 `/proteinevidences` | Returns 404 |
| API v3 `/proteins/search` | Active, recommended |
| API v3 `/search/projects` | Active, recommended |

## Query Methods

### Method 1: Web Interface

1. Go to https://www.ebi.ac.uk/pride
2. Use the search box for keywords (protein name, gene, species)
3. Browse results by project accession (PXDxxxxxx)

### Method 2: REST API v3 -- Protein Search

    import requests

    url = "https://www.ebi.ac.uk/pride/ws/archive/v3/proteins/search"
    params = {"accession": "P04637", "pageSize": 5, "page": 0}
    r = requests.get(url, params=params)
    entry = r.json()[0]
    print(entry["id"])               # "P04637"
    print(entry["proteinAccession"]) # "P04637"
    print(entry["projects"])         # ["PXD002270", "PXD003698", ...]

Returns one entry per protein with a list of all PRIDE projects where it
was identified.

### Method 3: REST API v3 -- Project Search

    url = "https://www.ebi.ac.uk/pride/ws/archive/v3/search/projects"
    params = {"keyword": "TP53", "pageSize": 10}
    r = requests.get(url, params=params)
    for proj in r.json():
        print(proj["accession"], "-", proj["title"])

### Method 4: pridepy (Recommended CLI)

    pip install pridepy

    pridepy search-projects-by-keywords-and-filters -k "p53"
    pridepy download-all-public-raw-files -a PXD000464 -o data/raw/

## Key API v3 Endpoints

| Endpoint | Purpose |
|---|---|
| GET /search/projects?keyword=X | Search projects by keyword |
| GET /proteins/search?accession=X | All projects containing a protein |
| GET /proteins/{accession} | Protein details |
| GET /projects/{accession} | Project details |
| GET /projects/{accession}/files | List files in a project |

## Notes

- PRIDE project accessions start with "PXD" (e.g., PXD000464)
- FTP base URL: ftp://ftp.pride.ebi.ac.uk/pride/data/archive/
- Path structure: archive/YYYY/MM/PXDxxxxxx/
