#!/usr/bin/env python
"""
08_contact_residues.py -- Find receptor residues in contact with ligand.

Loads receptor and best pose, finds all residues within a cutoff
distance (default 4.0 A) of any ligand atom.

Input:  05-md-docking/03-docking/egfr_receptor.pdbqt
        05-md-docking/03-docking/best_pose.pdbqt
Output: 05-md-docking/03-docking/contacts.csv
        05-md-docking/03-docking/contacts.txt

Usage:
    python 05-md-docking/03-docking/08_contact_residues.py
"""
from pathlib import Path
import numpy as np

RECEPTOR = Path("05-md-docking/03-docking/egfr_receptor.pdbqt")
LIGAND   = Path("05-md-docking/03-docking/best_pose.pdbqt")
OUT_CSV  = Path("05-md-docking/03-docking/contacts.csv")
OUT_TXT  = Path("05-md-docking/03-docking/contacts.txt")

CUTOFF = 4.0  # Angstrom


def parse_atoms(path):
    """Return list of (resnum, resname, chain, atomname, x, y, z)."""
    atoms = []
    with path.open() as f:
        for line in f:
            if line.startswith(("ATOM", "HETATM")):
                try:
                    atoms.append({
                        "resnum":  line[22:26].strip(),
                        "resname": line[17:20].strip(),
                        "chain":   line[21],
                        "atomname": line[12:16].strip(),
                        "x": float(line[30:38]),
                        "y": float(line[38:46]),
                        "z": float(line[46:54]),
                    })
                except ValueError:
                    continue
    return atoms


def main():
    print("=" * 60)
    print(f" Contact residues (cutoff {CUTOFF} A)")
    print("=" * 60)

    if not RECEPTOR.exists() or not LIGAND.exists():
        print("ERROR: receptor or ligand not found.")
        return

    receptor = parse_atoms(RECEPTOR)
    ligand = parse_atoms(LIGAND)

    print(f"\n  Receptor atoms : {len(receptor)}")
    print(f"  Ligand atoms   : {len(ligand)}")

    # Build residue -> atom coordinates
    receptor_by_res = {}
    for a in receptor:
        key = (a["chain"], a["resnum"], a["resname"])
        receptor_by_res.setdefault(key, []).append(a)

    lig_xyz = np.array([[a["x"], a["y"], a["z"]] for a in ligand])

    # For each receptor residue, compute min distance to any ligand atom
    contacts = []
    for (chain, resnum, resname), atoms in receptor_by_res.items():
        # Skip hydrogens for speed
        heavy = [a for a in atoms if not a["atomname"].startswith("H")]
        if not heavy:
            continue
        rec_xyz = np.array([[a["x"], a["y"], a["z"]] for a in heavy])

        # Min distance between all pairs
        dists = np.linalg.norm(
            rec_xyz[:, None, :] - lig_xyz[None, :, :], axis=2
        )
        min_dist = dists.min()

        if min_dist <= CUTOFF:
            contacts.append({
                "chain": chain,
                "resnum": int(resnum),
                "resname": resname,
                "min_dist": min_dist,
                "num_atoms": len(heavy),
            })

    contacts.sort(key=lambda x: x["min_dist"])

    # Print
    print(f"\n  Residues within {CUTOFF} A: {len(contacts)}\n")
    print(f"  {'Chain':<6} {'Res':<6} {'Name':<6} {'Min dist (A)':<14} {'Atoms':<6}")
    print("  " + "-" * 45)
    for c in contacts:
        print(f"  {c['chain']:<6} {c['resnum']:<6} {c['resname']:<6} "
              f"{c['min_dist']:<14.3f} {c['num_atoms']:<6}")

    # Save CSV
    with OUT_CSV.open("w") as f:
        f.write("chain,resnum,resname,min_dist,num_atoms\n")
        for c in contacts:
            f.write(f"{c['chain']},{c['resnum']},{c['resname']},"
                    f"{c['min_dist']:.3f},{c['num_atoms']}\n")

    # Save TXT (human-readable)
    with OUT_TXT.open("w") as f:
        f.write(f"Contact residues (cutoff {CUTOFF} A)\n")
        f.write(f"Receptor: {RECEPTOR}\n")
        f.write(f"Ligand  : {LIGAND}\n")
        f.write(f"Total contacts: {len(contacts)}\n\n")
        for c in contacts:
            f.write(f"{c['chain']} {c['resname']}{c['resnum']:>4}  "
                    f"min_dist={c['min_dist']:.3f} A\n")

    print(f"\n  Saved CSV: {OUT_CSV}")
    print(f"  Saved TXT: {OUT_TXT}")
    print("\nDone.")


if __name__ == "__main__":
    main()
