#!/usr/bin/env python
"""
04_find_pocket.py -- Find binding site from Erlotinib coordinates in 1M17.

Computes the geometric center of the original ligand (Erlotinib AQ4)
and defines a docking box around it.

Input:  05-md-docking/02-ligand-prep/erlotinib_raw.pdb
Output: 05-md-docking/03-docking/pocket.txt
        05-md-docking/03-docking/vina_config.txt

Usage:
    conda activate docking
    python 05-md-docking/03-docking/04_find_pocket.py
"""
from pathlib import Path
import numpy as np

INPUT  = Path("05-md-docking/02-ligand-prep/erlotinib_raw.pdb")
OUTDIR = Path("05-md-docking/03-docking")
POCKET = OUTDIR / "pocket.txt"
CONFIG = OUTDIR / "vina_config.txt"

BOX_SIZE = 22.0


def main():
    print("=" * 60)
    print(" Find binding pocket from 1M17 Erlotinib")
    print("=" * 60)

    coords = []
    with INPUT.open() as f:
        for line in f:
            if line.startswith(("ATOM", "HETATM")):
                try:
                    coords.append([float(line[30:38]),
                                   float(line[38:46]),
                                   float(line[46:54])])
                except ValueError:
                    continue

    if not coords:
        print("ERROR: no atoms found.")
        return

    coords = np.array(coords)
    center = coords.mean(axis=0)
    extent = coords.max(axis=0) - coords.min(axis=0)

    print(f"\n  Ligand atoms     : {len(coords)}")
    print(f"  Center (x, y, z) : {center[0]:.3f}, {center[1]:.3f}, {center[2]:.3f}")
    print(f"  Box size         : {BOX_SIZE} Å")
    print(f"  Ligand extent    : {extent[0]:.1f}, {extent[1]:.1f}, {extent[2]:.1f} Å")

    with POCKET.open("w") as f:
        f.write("# Binding pocket for EGFR (from 1M17 Erlotinib)\n")
        f.write(f"center_x = {center[0]:.3f}\n")
        f.write(f"center_y = {center[1]:.3f}\n")
        f.write(f"center_z = {center[2]:.3f}\n")
        f.write(f"size_x = {BOX_SIZE}\n")
        f.write(f"size_y = {BOX_SIZE}\n")
        f.write(f"size_z = {BOX_SIZE}\n")

    with CONFIG.open("w") as f:
        f.write("receptor = 05-md-docking/03-docking/egfr_receptor.pdbqt\n")
        f.write("ligand = 05-md-docking/03-docking/erlotinib_ligand.pdbqt\n")
        f.write("\n")
        f.write(f"center_x = {center[0]:.3f}\n")
        f.write(f"center_y = {center[1]:.3f}\n")
        f.write(f"center_z = {center[2]:.3f}\n")
        f.write("\n")
        f.write(f"size_x = {BOX_SIZE}\n")
        f.write(f"size_y = {BOX_SIZE}\n")
        f.write(f"size_z = {BOX_SIZE}\n")
        f.write("\n")
        f.write("exhaustiveness = 16\n")
        f.write("num_modes = 9\n")
        f.write("energy_range = 4\n")

    print(f"\n  Saved: {POCKET}")
    print(f"  Saved: {CONFIG}")
    print("\nDone.")


if __name__ == "__main__":
    main()
