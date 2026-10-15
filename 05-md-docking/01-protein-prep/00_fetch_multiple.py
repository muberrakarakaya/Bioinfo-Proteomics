#!/usr/bin/env python
"""
00_fetch_multiple.py -- Download multiple PDB structures from RCSB.

Downloads PDB + CIF for a curated list of EGFR-related structures.

Input:  none
Output: 05-md-docking/01-protein-prep/raw/*.pdb, *.cif

Usage:
    python 05-md-docking/01-protein-prep/00_fetch_multiple.py
"""
import requests
import time
from pathlib import Path

OUTDIR = Path("05-md-docking/01-protein-prep/raw")
OUTDIR.mkdir(parents=True, exist_ok=True)

# Target list
STRUCTURES = {
    # EGFR (main target)
    "1M17": "EGFR kinase + Erlotinib (main target)",
    "4HJO": "EGFR kinase + Erlotinib (second)",
    "1M14": "EGFR kinase + AMP-PNP (active state)",
    "2ITY": "EGFR T790M mutant + Erlotinib",
    "4WKQ": "EGFR mutant + WZ4002 (3rd gen inhibitor)",
    # Comparison
    "1IEP": "ABL kinase + Imatinib (comparison)",
    "3POZ": "EGFR + Erlotinib (third)",
}

RCSB = "https://files.rcsb.org/download/{pdb}.{fmt}"


def download_one(pdb_id, formats=("pdb", "cif")):
    """Download one PDB entry. Returns True if any file was downloaded."""
    downloaded = False
    for fmt in formats:
        out = OUTDIR / f"{pdb_id}.{fmt}"
        if out.exists():
            print(f"  [{pdb_id}] Skipped ({fmt} exists)")
            continue
        url = RCSB.format(pdb=pdb_id, fmt=fmt)
        try:
            r = requests.get(url, timeout=60)
            r.raise_for_status()
            out.write_bytes(r.content)
            size_kb = out.stat().st_size / 1024
            print(f"  [{pdb_id}] Downloaded {fmt} ({size_kb:.1f} KB)")
            downloaded = True
            time.sleep(0.3)  # polite pause
        except requests.exceptions.RequestException as e:
            print(f"  [{pdb_id}] ERROR ({fmt}): {e}")
    return downloaded


def main():
    print("=" * 65)
    print(" Fetch multiple PDB structures for EGFR project")
    print("=" * 65)

    ok, fail = 0, 0
    for pdb_id, desc in STRUCTURES.items():
        print(f"\n[{pdb_id}] {desc}")
        if download_one(pdb_id):
            ok += 1
        else:
            # If nothing new, check existence
            exists = (OUTDIR / f"{pdb_id}.pdb").exists()
            if exists:
                ok += 1
            else:
                fail += 1

    print("\n" + "=" * 65)
    print(f" Summary: {ok} OK, {fail} failed")
    print(f" Location: {OUTDIR.resolve()}")
    print("=" * 65)

    # List all files
    files = sorted(OUTDIR.glob("*"))
    print(f"\n Total files: {len(files)}")
    for f in files:
        size = f.stat().st_size / 1024
        print(f"   {f.name:<15} {size:>8.1f} KB")


if __name__ == "__main__":
    main()
