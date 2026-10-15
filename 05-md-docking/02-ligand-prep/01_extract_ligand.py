#!/usr/bin/env python
"""
01_extract_ligand.py -- Extract Erlotinib (AQ4) from 1M17.

Input:  05-md-docking/01-protein-prep/raw/1M17.pdb
Output: 05-md-docking/02-ligand-prep/erlotinib_raw.pdb

Usage:
    python 05-md-docking/02-ligand-prep/01_extract_ligand.py
"""
from pathlib import Path

INPUT  = Path("05-md-docking/01-protein-prep/raw/1M17.pdb")
OUTDIR = Path("05-md-docking/02-ligand-prep")
OUTDIR.mkdir(parents=True, exist_ok=True)
OUTPUT = OUTDIR / "erlotinib_raw.pdb"

LIGAND_CODE = "AQ4"   # Erlotinib in 1M17
CHAIN = "A"


def main():
    print("=" * 60)
    print(" Extract Erlotinib (AQ4) from 1M17")
    print("=" * 60)

    if not INPUT.exists():
        print(f"ERROR: {INPUT} not found.")
        return

    atoms = 0
    lines_out = []
    header_written = False

    with INPUT.open() as f:
        for line in f:
            # Keep ligand atoms only
            if line.startswith("HETATM") and line[17:20].strip() == LIGAND_CODE:
                # Convert HETATM to ATOM for cleaner processing downstream
                # (AutoDock tools treat ligand as ATOM)
                new_line = "ATOM  " + line[6:]
                lines_out.append(new_line)
                atoms += 1

    # Write with minimal header
    header = [
        f"HEADER    LIGAND - ERLOTINIB (AQ4)\n",
        f"REMARK    Extracted from PDB 1M17, chain {CHAIN}\n",
        f"REMARK    Atoms: {atoms}\n",
    ]

    OUTPUT.write_text("".join(header + lines_out + ["END\n"]))

    print(f"\n  Input   : {INPUT}")
    print(f"  Output  : {OUTPUT}")
    print(f"  Ligand  : {LIGAND_CODE}")
    print(f"  Atoms   : {atoms}")

    # Preview
    print(f"\n  First 5 atoms:")
    for line in lines_out[:5]:
        print(f"    {line.rstrip()}")

    print("\nDone.")


if __name__ == "__main__":
    main()
