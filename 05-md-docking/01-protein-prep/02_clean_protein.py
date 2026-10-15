#!/usr/bin/env python
"""
02_clean_protein.py -- Clean EGFR structure from 1M17.

Steps:
  1. Read raw 1M17.pdb
  2. Keep only chain A (EGFR kinase domain)
  3. Remove water (HOH) and other hetero atoms
  4. Save cleaned protein as egfr_clean.pdb
  5. Report stats (residues, atoms)

Input:  05-md-docking/01-protein-prep/raw/1M17.pdb
Output: 05-md-docking/01-protein-prep/clean/egfr_clean.pdb

Usage:
    python 05-md-docking/01-protein-prep/02_clean_protein.py
"""
from pathlib import Path

INPUT  = Path("05-md-docking/01-protein-prep/raw/1M17.pdb")
OUTDIR = Path("05-md-docking/01-protein-prep/clean")
OUTDIR.mkdir(parents=True, exist_ok=True)
OUTPUT = OUTDIR / "egfr_clean.pdb"

CHAIN = "A"  # EGFR is chain A in 1M17


def main():
    print("=" * 60)
    print(" Clean EGFR structure (1M17)")
    print("=" * 60)

    if not INPUT.exists():
        print(f"ERROR: {INPUT} not found.")
        print("Run 00_fetch_multiple.py or 01_fetch_pdb.py first.")
        return

    atoms_kept = 0
    atoms_total = 0
    hetatm_count = 0
    other_chain_count = 0
    lines_out = []

    with INPUT.open() as f:
        for line in f:
            if line.startswith("ATOM"):
                atoms_total += 1
                # Keep only chain A
                if line[21] == CHAIN:
                    lines_out.append(line)
                    atoms_kept += 1
                else:
                    other_chain_count += 1
            elif line.startswith("HETATM"):
                hetatm_count += 1
                # Skip all HETATM (water, ligand, ions)
                continue
            elif line.startswith("TER"):
                lines_out.append(line)

    # Add END
    lines_out.append("END\n")

    OUTPUT.write_text("".join(lines_out))

    print(f"\n  Input   : {INPUT}")
    print(f"  Output  : {OUTPUT}")
    print(f"\n  Total ATOM records in input : {atoms_total}")
    print(f"  Chain {CHAIN} ATOM records kept  : {atoms_kept}")
    print(f"  Removed other chains        : {other_chain_count}")
    print(f"  Removed HETATM (ligand+HOH) : {hetatm_count}")

    # Analyze residues
    residues = set()
    for line in lines_out:
        if line.startswith("ATOM"):
            res_name = line[17:20].strip()
            res_num = line[22:27].strip()
            residues.add((res_num, res_name))

    res_list = sorted(residues, key=lambda x: int(x[0]))
    print(f"\n  Residues in cleaned file: {len(res_list)}")
    if res_list:
        print(f"  First residue: {res_list[0][1]} {res_list[0][0]}")
        print(f"  Last  residue: {res_list[-1][1]} {res_list[-1][0]}")

    # Report atom types
    atom_types = {"C": 0, "N": 0, "O": 0, "S": 0, "other": 0}
    for line in lines_out:
        if line.startswith("ATOM"):
            element = line[76:78].strip() if len(line) >= 78 else line[12:16].strip()[0]
            if element in atom_types:
                atom_types[element] += 1
            else:
                atom_types["other"] += 1

    print(f"\n  Atom composition:")
    for k, v in atom_types.items():
        if v > 0:
            print(f"    {k:<6}: {v}")

    print("\nDone.")


if __name__ == "__main__":
    main()
