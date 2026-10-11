#!/usr/bin/env python
"""
01_load_and_map.py -- Load SomaScan raw data and map aptamer IDs to genes.

Input:
    04-real-data/GBS/data/GBS_Proteomics_Raw_Github.csv
    04-real-data/GBS/data/SomaScan_Protein_Dictionary_Github.csv

Output:
    04-real-data/GBS/results/tables/GBS_mapped.csv
        Sample metadata + protein columns (renamed to gene symbols)

Usage:
    python 04-real-data/GBS/scripts/01_load_and_map.py
"""
import pandas as pd
from pathlib import Path

DATA = Path("04-real-data/GBS/data")
OUT  = Path("04-real-data/GBS/results/tables")
OUT.mkdir(parents=True, exist_ok=True)


def main():
    print("=" * 60)
    print(" Load SomaScan data + map aptamer IDs to gene symbols")
    print("=" * 60)

    # 1. Load raw data
    raw = pd.read_csv(DATA / "GBS_Proteomics_Raw_Github.csv")
    print(f"\n[1/4] Raw data loaded")
    print(f"      Shape  : {raw.shape[0]} samples x {raw.shape[1]} columns")

    # 2. Identify metadata vs protein columns
    meta_cols = ["SampleId", "Age", "Sex", "Group", "matching_ID"]
    protein_cols = [c for c in raw.columns if c not in meta_cols]
    print(f"\n[2/4] Column split")
    print(f"      Metadata columns: {len(meta_cols)} -> {meta_cols}")
    print(f"      Protein columns : {len(protein_cols)}")
    print(f"      First 3 aptamers: {protein_cols[:3]}")

    # 3. Load dictionary and build mapping
    dic = pd.read_csv(DATA / "SomaScan_Protein_Dictionary_Github.csv")
    print(f"\n[3/4] Dictionary loaded")
    print(f"      Shape   : {dic.shape}")
    print(f"      Columns : {list(dic.columns)}")

    # Map: AptName -> EntrezGeneSymbol
    id_to_gene = dict(zip(dic["AptName"], dic["EntrezGeneSymbol"]))
    print(f"      Mapping : {len(id_to_gene)} aptamer -> gene pairs")

    # Check coverage
    mapped = [p for p in protein_cols if p in id_to_gene]
    unmapped = [p for p in protein_cols if p not in id_to_gene]
    print(f"\n      Mapped   : {len(mapped)} / {len(protein_cols)}")
    print(f"      Unmapped : {len(unmapped)}")
    if unmapped[:3]:
        print(f"      Unmapped examples: {unmapped[:3]}")

    # 4. Build output: metadata + renamed protein columns
    print(f"\n[4/4] Building output dataframe")
    out = raw[meta_cols].copy()

    # Keep original aptamer IDs as column names to avoid duplicates
    # (multiple aptamers can map to the same gene)
    out = pd.concat([out, raw[protein_cols]], axis=1)

    # Save a separate lookup table for gene symbols
    lookup = pd.DataFrame({
        "AptName": protein_cols,
        "GeneSymbol": [id_to_gene.get(p, "") for p in protein_cols],
        "UniProt": [dict(zip(dic["AptName"], dic["UniProt"])).get(p, "")
                    for p in protein_cols],
    })
    lookup_path = OUT / "aptamer_to_gene_lookup.csv"
    lookup.to_csv(lookup_path, index=False)
    print(f"      Saved lookup: {lookup_path}")

    # Save main data
    out_path = OUT / "GBS_mapped.csv"
    out.to_csv(out_path, index=False)
    print(f"      Saved data  : {out_path}")

    # Preview
    print(f"\nMetadata preview (first 3 samples):")
    print(out[meta_cols].head(3).to_string(index=False))

    print(f"\nGroup counts:")
    print(out["Group"].value_counts().to_string())

    print("\nDone.")


if __name__ == "__main__":
    main()
