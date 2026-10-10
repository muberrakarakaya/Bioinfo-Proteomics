#!/usr/bin/env python
"""
03_pyopenms_intro.py -- Basic MS data processing with pyOpenMS.

This script downloads the BSA (Bovine Serum Albumin) protein,
performs in-silico digestion with trypsin, and calculates peptide masses.

Usage:
    python scripts/03_pyopenms_intro.py
"""
from urllib.request import urlretrieve

import pyopenms as oms


def main():
    print("=" * 45)
    print(" pyOpenMS -- Basic Digestion Example")
    print("=" * 45)

    # 1. Download FASTA
    print("\n[1/5] Downloading FASTA file...")
    gh = "https://raw.githubusercontent.com/OpenMS/OpenMS/develop/doc/pyopenms"
    fasta_path = "bsa.fasta"
    urlretrieve(gh + "/src/data/P02769.fasta", fasta_path)

    # 2. Read protein sequence
    print("[2/5] Reading protein sequence...")
    with open(fasta_path) as f:
        lines = f.readlines()
        seq = "".join([l.strip() for l in lines[1:]])
        bsa = oms.AASequence.fromString(seq)
    print(f"      Length: {len(seq)} amino acids")

    # 3. Trypsin digestion
    print("[3/5] Performing trypsin digestion...")
    dig = oms.ProteaseDigestion()
    print(f"      Enzyme: {dig.getEnzymeName()}")

    all_peptides = []
    dig.digest(bsa, all_peptides)
    print(f"      Total peptides: {len(all_peptides)}")

    # 4. Filter (7-40 aa)
    print("[4/5] Filtering peptides (7-40 aa)...")
    filtered = []
    dig.digest(bsa, filtered, 7, 40)
    print(f"      Filtered: {len(filtered)}")

    # 5. Calculate masses of first 5 peptides
    print("[5/5] Calculating masses of first 5 peptides...\n")
    print(f"{'#':<3} {'Peptide':<35} {'Length':<8} {'Mass (Da)':<12}")
    print("-" * 60)
    for i, pep in enumerate(filtered[:5], 1):
        p_str = pep.toString()
        p_len = len(p_str)
        p_mass = pep.getMonoWeight()
        print(f"{i:<3} {p_str:<35} {p_len:<8} {p_mass:<12.4f}")

    print("\n" + "=" * 45)
    print(" Done.")
    print("=" * 45)


if __name__ == "__main__":
    main()
