#!/usr/bin/env python
"""
01_pride_query.py -- Query PRIDE Archive by protein accession.

Uses the PRIDE Archive REST API v3:
  - /search/projects?keyword=<ACC>       -> find projects by keyword
  - /proteins/search?accession=<ACC>     -> all projects with this protein

Reference: https://www.ebi.ac.uk/pride/ws/archive/v3/swagger-ui.html

Usage:
    python scripts/01_pride_query.py P04637
    python scripts/01_pride_query.py P04637 --list-projects
    python scripts/01_pride_query.py P04637 --limit 20
"""
import argparse
import requests


PRIDE_API = "https://www.ebi.ac.uk/pride/ws/archive/v3"


def search_projects_by_keyword(keyword, max_results=10):
    """Search projects by free-text keyword."""
    url = f"{PRIDE_API}/search/projects"
    params = {"keyword": keyword, "pageSize": max_results, "page": 0}
    r = requests.get(url, params=params, timeout=30)
    r.raise_for_status()
    data = r.json()
    if isinstance(data, dict):
        return data.get("_embedded", {}).get("compactprojects", [])
    return data


def search_protein_by_accession(accession, max_results=5):
    """Return protein entry with list of projects (v3 endpoint)."""
    url = f"{PRIDE_API}/proteins/search"
    params = {"accession": accession, "pageSize": max_results, "page": 0}
    r = requests.get(url, params=params, timeout=30)
    r.raise_for_status()
    return r.json()


def get_project_details(project_accession):
    """Get project title (single API call)."""
    url = f"{PRIDE_API}/projects/{project_accession}"
    try:
        r = requests.get(url, timeout=15)
        r.raise_for_status()
        return r.json()
    except requests.exceptions.RequestException:
        return None


def main():
    parser = argparse.ArgumentParser(description="Query PRIDE Archive v3.")
    parser.add_argument("accession", help="UniProt accession (e.g., P04637)")
    parser.add_argument("--list-projects", action="store_true",
                        help="List all PRIDE projects for this protein")
    parser.add_argument("--limit", type=int, default=10,
                        help="Max projects to display (default: 10)")
    parser.add_argument("--titles", action="store_true",
                        help="Fetch project titles (slower, extra API calls)")
    args = parser.parse_args()

    # Always fetch protein entry first
    print(f"Searching PRIDE v3 for protein {args.accession}...\n")
    try:
        entries = search_protein_by_accession(args.accession)
    except requests.exceptions.RequestException as e:
        print(f"API error: {e}")
        return

    if not entries:
        print("No entry found.")
        return

    entry = entries[0]
    protein_id = entry.get("id", "N/A")
    protein_acc = entry.get("proteinAccession", "N/A")
    projects = entry.get("projects", [])

    print(f"Protein ID       : {protein_id}")
    print(f"Accession        : {protein_acc}")
    print(f"Projects found   : {len(projects)}\n")

    if args.list_projects:
        limit = min(args.limit, len(projects))
        print(f"First {limit} projects:\n")
        print(f"{'#':<4} {'Accession':<12} {'Title':<60}")
        print("-" * 80)
        for i, px in enumerate(projects[:limit], 1):
            title = ""
            if args.titles:
                details = get_project_details(px)
                if details:
                    title = details.get("title", "")[:60]
            print(f"{i:<4} {px:<12} {title}")
    else:
        # Short summary
        print(f"First 5 projects: {', '.join(projects[:5])}")
        print(f"\nRun with --list-projects to see more.")


if __name__ == "__main__":
    main()
