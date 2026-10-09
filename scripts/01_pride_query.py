#!/usr/bin/env python
"""
01_pride_query.py -- Search PRIDE projects by protein accession.

Uses PRIDE API v2 endpoint: /search/projects
The protein accession is passed as a keyword.

Reference: https://www.ebi.ac.uk/pride/ws/archive/v2/docs/api-guide.html

Usage:
    python scripts/01_pride_query.py
    python scripts/01_pride_query.py P04637
"""
import sys
import requests


def search_pride_by_protein(protein_accession, max_results=10):
    """Search PRIDE projects mentioning a protein accession."""
    url = "https://www.ebi.ac.uk/pride/ws/archive/v2/search/projects"
    params = {
        "keyword": protein_accession,
        "pageSize": max_results,
        "page": 0,
    }

    try:
        response = requests.get(url, params=params, timeout=30)
        response.raise_for_status()
        data = response.json()

        results = []
        # /search/projects returns a JSON array directly
        if isinstance(data, list):
            for proj in data[:max_results]:
                results.append({
                    "accession": proj.get("accession", "N/A"),
                    "title": proj.get("title", "N/A"),
                })
        return results

    except requests.exceptions.RequestException as e:
        print(f"API error: {e}")
        return []


def main():
    protein = sys.argv[1] if len(sys.argv) > 1 else "P04637"
    print(f"Searching PRIDE projects for {protein}...\n")

    results = search_pride_by_protein(protein, max_results=10)

    if results:
        print(f"Projects found: {len(results)}\n")
        print(f"{'#':<3} {'Accession':<12} {'Title':<60}")
        print("-" * 80)
        for i, r in enumerate(results, 1):
            print(f"{i:<3} {r['accession']:<12} {r['title'][:60]}")
    else:
        print("No results found or API error occurred.")


if __name__ == "__main__":
    main()
