#!/usr/bin/env python
"""
01_pride_query.py -- Search PRIDE database by protein accession.

Usage:
    python scripts/01_pride_query.py
    python scripts/01_pride_query.py P04637
"""
import sys
import requests


def search_pride_by_protein(protein_accession, max_results=10):
    """Search PRIDE by protein accession."""
    url = "https://www.ebi.ac.uk/pride/ws/archive/v2/search/protein"
    params = {"keyword": protein_accession, "pageSize": max_results}

    try:
        response = requests.get(url, params=params, timeout=30)
        response.raise_for_status()
        data = response.json()

        results = []
        embedded = data.get("_embedded", {})
        for proj in embedded.get("compactprojects", []):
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
    print(f"Searching PRIDE for {protein}...\n")

    results = search_pride_by_protein(protein, max_results=10)

    if results:
        print(f"Experiments found: {len(results)}\n")
        for i, r in enumerate(results, 1):
            print(f"{i}. {r['accession']} -- {r['title'][:80]}")
    else:
        print("No results found or API error occurred.")


if __name__ == "__main__":
    main()
