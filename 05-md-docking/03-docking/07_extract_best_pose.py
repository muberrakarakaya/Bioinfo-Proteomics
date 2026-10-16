#!/usr/bin/env python
"""
07_extract_best_pose.py -- Extract Model 1 (best pose) from docked poses.

Input:  05-md-docking/03-docking/docked_poses.pdbqt
Output: 05-md-docking/03-docking/best_pose.pdbqt
        05-md-docking/03-docking/best_pose.pdb

Usage:
    python 05-md-docking/03-docking/07_extract_best_pose.py
"""
from pathlib import Path

INPUT     = Path("05-md-docking/03-docking/docked_poses.pdbqt")
OUT_DIR   = Path("05-md-docking/03-docking")
OUT_PDBQT = OUT_DIR / "best_pose.pdbqt"
OUT_PDB   = OUT_DIR / "best_pose.pdb"


def main():
    print("=" * 60)
    print(" Extract best pose (Model 1)")
    print("=" * 60)

    if not INPUT.exists():
        print(f"ERROR: {INPUT} not found.")
        return

    lines_out = []
    in_model_1 = False
    affinity = None
    atoms = 0

    with INPUT.open() as f:
        for line in f:
            if line.startswith("MODEL"):
                model_num = int(line.split()[1])
                if model_num == 1:
                    in_model_1 = True
                else:
                    break
            elif line.startswith("REMARK VINA RESULT:") and in_model_1:
                affinity = float(line.split()[3])
            elif in_model_1 and line.startswith(("ATOM", "HETATM")):
                lines_out.append(line)
                atoms += 1

    # Write PDBQT
    OUT_PDBQT.write_text("".join(lines_out + ["END\n"]))

    # Write PDB (strip charges and autoDock types)
    pdb_lines = []
    for line in lines_out:
        # Keep only ATOM/HETATM through element column
        pdb_lines.append(line[:66] + "\n")
    OUT_PDB.write_text("".join(pdb_lines + ["END\n"]))

    print(f"\n  Input          : {INPUT}")
    print(f"  Best affinity  : {affinity} kcal/mol")
    print(f"  Atoms          : {atoms}")
    print(f"  Output (pdbqt) : {OUT_PDBQT}")
    print(f"  Output (pdb)   : {OUT_PDB}")
    print("\nDone.")


if __name__ == "__main__":
    main()
