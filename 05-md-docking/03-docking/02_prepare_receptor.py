#!/usr/bin/env python
"""
02_prepare_receptor.py -- Prepare EGFR receptor in PDBQT format.

Uses OpenBabel to:
  1. Add hydrogens (pH 7.4)
  2. Assign Gasteiger charges
  3. Convert to PDBQT (AutoDock format, rigid)

Input:  05-md-docking/01-protein-prep/clean/egfr_clean.pdb
Output: 05-md-docking/03-docking/egfr_receptor.pdbqt

Usage:
    conda activate docking
    python 05-md-docking/03-docking/02_prepare_receptor.py
"""
from pathlib import Path
import subprocess
import sys

INPUT  = Path("05-md-docking/01-protein-prep/clean/egfr_clean.pdb")
OUTDIR = Path("05-md-docking/03-docking")
OUTDIR.mkdir(parents=True, exist_ok=True)
OUTPUT = OUTDIR / "egfr_receptor.pdbqt"


def run(cmd):
    print(f"  $ {' '.join(cmd)}")
    result = subprocess.run(cmd, capture_output=True, text=True)
    if result.returncode != 0:
        print(f"  STDERR: {result.stderr[-500:]}")
        return False
    return True


def main():
    print("=" * 60)
    print(" Prepare EGFR receptor for docking")
    print("=" * 60)

    if not INPUT.exists():
        print(f"ERROR: {INPUT} not found.")
        print("Run 02_clean_protein.py first.")
        sys.exit(1)

    print("\n  Converting to PDBQT with OpenBabel...")
    cmd = [
        "obabel",
        "-ipdb", str(INPUT),
        "-opdbqt",
        "-O", str(OUTPUT),
        "-h",
        "--partialcharge", "gasteiger",
        "-xr",
    ]

    if not run(cmd):
        print("  ERROR: OpenBabel conversion failed.")
        sys.exit(1)

    if not OUTPUT.exists():
        print("  ERROR: Output not created.")
        sys.exit(1)

    size_kb = OUTPUT.stat().st_size / 1024
    n_atoms = sum(1 for line in OUTPUT.open()
                  if line.startswith(("ATOM", "HETATM")))

    print(f"\n  Input  : {INPUT}")
    print(f"  Output : {OUTPUT}")
    print(f"  Size   : {size_kb:.1f} KB")
    print(f"  Atoms  : {n_atoms}")
    print("\nDone.")


if __name__ == "__main__":
    main()
