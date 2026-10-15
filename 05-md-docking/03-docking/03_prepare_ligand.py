#!/usr/bin/env python
"""
03_prepare_ligand.py -- Prepare Erlotinib ligand in PDBQT format.

Uses OpenBabel to:
  1. Add hydrogens
  2. Assign Gasteiger charges
  3. Detect rotatable bonds (TORSDOF) for AutoDock Vina

Input:  05-md-docking/02-ligand-prep/erlotinib_raw.pdb
Output: 05-md-docking/03-docking/erlotinib_ligand.pdbqt

Usage:
    conda activate docking
    python 05-md-docking/03-docking/03_prepare_ligand.py
"""
from pathlib import Path
import subprocess
import sys

INPUT  = Path("05-md-docking/02-ligand-prep/erlotinib_raw.pdb")
OUTDIR = Path("05-md-docking/03-docking")
OUTDIR.mkdir(parents=True, exist_ok=True)
OUTPUT = OUTDIR / "erlotinib_ligand.pdbqt"


def run(cmd):
    print(f"  $ {' '.join(cmd)}")
    result = subprocess.run(cmd, capture_output=True, text=True)
    if result.returncode != 0:
        print(f"  STDERR: {result.stderr[-500:]}")
        return False
    return True


def main():
    print("=" * 60)
    print(" Prepare Erlotinib ligand for docking")
    print("=" * 60)

    if not INPUT.exists():
        print(f"ERROR: {INPUT} not found.")
        sys.exit(1)

    print("\n  Converting to PDBQT with OpenBabel...")
    cmd = [
        "obabel",
        "-ipdb", str(INPUT),
        "-opdbqt",
        "-O", str(OUTPUT),
        "-h",
        "--partialcharge", "gasteiger",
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

    torsdof = None
    for line in OUTPUT.open():
        if line.startswith("TORSDOF"):
            torsdof = line.strip().split()[-1]
            break

    print(f"\n  Input  : {INPUT}")
    print(f"  Output : {OUTPUT}")
    print(f"  Size   : {size_kb:.1f} KB")
    print(f"  Atoms  : {n_atoms}")
    if torsdof:
        print(f"  Rotatable bonds (TORSDOF): {torsdof}")
    print("\nDone.")


if __name__ == "__main__":
    main()
