#!/usr/bin/env python
"""
03_prepare_ligand.py -- Prepare Erlotinib ligand in PDBQT format.

Uses the correct SMILES string from PubChem (CID 176870) and builds
the 3D structure with RDKit ETKDG, then writes PDBQT via meeko.

Input:  none (uses hardcoded SMILES)
Output: 05-md-docking/03-docking/erlotinib_ligand.pdbqt
        05-md-docking/03-docking/erlotinib_ligand.sdf (reference)

Usage:
    conda activate docking
    python 05-md-docking/03-docking/03_prepare_ligand.py
"""
from pathlib import Path
import sys

try:
    from rdkit import Chem
    from rdkit.Chem import AllChem
    from meeko import MoleculePreparation, PDBQTWriterLegacy
except ImportError as e:
    print(f"ERROR: missing library -- {e}")
    sys.exit(1)

# Correct Erlotinib SMILES from PubChem CID 176870
ERLOTINIB_SMILES = "COCCOc1cc2c(cc1OCCOC)ncnc2Nc1cccc(c1)C#C"

OUTDIR = Path("05-md-docking/03-docking")
OUTDIR.mkdir(parents=True, exist_ok=True)
OUTPUT_PDBQT = OUTDIR / "erlotinib_ligand.pdbqt"
OUTPUT_SDF   = OUTDIR / "erlotinib_ligand.sdf"


def main():
    print("=" * 60)
    print(" Prepare Erlotinib ligand from SMILES")
    print("=" * 60)

    print(f"\n  SMILES: {ERLOTINIB_SMILES}")

    # 1. Build from SMILES
    mol = Chem.MolFromSmiles(ERLOTINIB_SMILES)
    if mol is None:
        print("  ERROR: RDKit could not parse SMILES.")
        sys.exit(1)

    print(f"\n  Heavy atoms  : {mol.GetNumHeavyAtoms()}")

    # 2. Add hydrogens
    mol_h = Chem.AddHs(mol)
    print(f"  After AddHs  : {mol_h.GetNumAtoms()} atoms")

    # 3. Generate 3D coordinates with ETKDG
    print("\n  Generating 3D coordinates (ETKDG)...")
    params = AllChem.ETKDGv3()
    params.randomSeed = 42
    status = AllChem.EmbedMolecule(mol_h, params)
    if status != 0:
        print("  ERROR: 3D embedding failed.")
        sys.exit(1)

    # 4. Optimize geometry with MMFF94
    print("  Optimizing geometry (MMFF94)...")
    try:
        AllChem.MMFFOptimizeMolecule(mol_h, maxIters=500)
    except Exception as e:
        print(f"  Warning: MMFF optimization failed ({e}), continuing.")

    # 5. Compute Gasteiger charges
    print("  Computing Gasteiger charges...")
    AllChem.ComputeGasteigerCharges(mol_h)

    # 6. Prepare with meeko
    print("  Running meeko preparation...")
    preparator = MoleculePreparation()
    mol_setups = preparator.prepare(mol_h)

    if not mol_setups:
        print("  ERROR: meeko produced no setups.")
        sys.exit(1)

    # 7. Write PDBQT
    pdbqt_string, is_ok, err = PDBQTWriterLegacy.write_string(mol_setups[0])
    if not is_ok:
        print(f"  ERROR: meeko writer failed -- {err}")
        sys.exit(1)

    # Remove REMARK lines for Vina compatibility
    clean_lines = [
        line for line in pdbqt_string.split("\n")
        if not line.startswith("REMARK")
    ]
    OUTPUT_PDBQT.write_text("\n".join(clean_lines))

    # Also save SDF for reference
    writer = Chem.SDWriter(str(OUTPUT_SDF))
    writer.write(mol_h)
    writer.close()

    # Stats
    size_kb = OUTPUT_PDBQT.stat().st_size / 1024
    n_atoms = sum(1 for line in OUTPUT_PDBQT.open()
                  if line.startswith(("ATOM", "HETATM")))

    torsdof = None
    for line in OUTPUT_PDBQT.open():
        if line.startswith("TORSDOF"):
            torsdof = line.strip().split()[-1]
            break

    print(f"\n  Output PDBQT : {OUTPUT_PDBQT}")
    print(f"  Output SDF   : {OUTPUT_SDF}")
    print(f"  Size         : {size_kb:.1f} KB")
    print(f"  ATOM lines   : {n_atoms}")
    if torsdof:
        print(f"  Rotatable b. : {torsdof}")

    # Verify SMILES round-trip
    print(f"\n  Round-trip SMILES check:")
    mol_back = Chem.MolFromPDBBlock(Chem.MolToPDBBlock(mol_h), sanitize=True)
    if mol_back is not None:
        smiles_back = Chem.MolToSmiles(mol_back)
        print(f"    Original : {ERLOTINIB_SMILES}")
        print(f"    Round-trip: {smiles_back}")

    print("\nDone.")


if __name__ == "__main__":
    main()
