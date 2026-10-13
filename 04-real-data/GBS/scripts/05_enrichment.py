#!/usr/bin/env python
"""
05_enrichment.py -- ORA pathway enrichment for GBS limma results.

For each contrast (Acute vs Recovery, Acute vs Healthy,
Recovery vs Healthy):
  1. Extract significant proteins (FDR<0.05 & |logFC|>1)
  2. Map aptamer IDs to gene symbols
  3. Run ORA with Enrichr (GO BP, KEGG, Reactome)
  4. Save enrichment tables
  5. Generate bar plots

Input:
    04-real-data/GBS/results/tables/limma_*_own.csv
    04-real-data/GBS/results/tables/aptamer_to_gene_lookup.csv

Output:
    04-real-data/GBS/results/tables/enrich_*.csv
    04-real-data/GBS/results/figures/enrich_*.png

Usage:
    python 04-real-data/GBS/scripts/05_enrichment.py
"""
import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
from pathlib import Path

import gseapy as gp

TABLES  = Path("04-real-data/GBS/results/tables")
FIGURES = Path("04-real-data/GBS/results/figures")

GENE_SETS = [
    "GO_Biological_Process_2023",
    "KEGG_2021_Human",
    "Reactome_2022",
]


def get_sig_genes(df, lookup, direction="both"):
    """Return gene symbols of significant proteins."""
    sig = df[(df["adj.P.Val"] < 0.05) & (abs(df["logFC"]) > 1)].copy()
    if direction == "up":
        sig = sig[sig["logFC"] > 0]
    elif direction == "down":
        sig = sig[sig["logFC"] < 0]

    merged = sig.merge(lookup, on="AptName", how="left")
    genes = merged["GeneSymbol"].dropna().unique().tolist()
    genes = [g for g in genes if g and g != ""]
    return genes


def run_enrichment(genes, label):
    """Run Enrichr ORA and save tables."""
    if len(genes) < 5:
        print(f"  SKIP: {label} -- only {len(genes)} genes (need >= 5)")
        return None

    print(f"  Running enrichment on {len(genes)} genes...")
    try:
        enr = gp.enrichr(
            gene_list=genes,
            gene_sets=GENE_SETS,
            organism="Human",
            outdir=None,
            no_plot=True,
        )
        df = enr.results.copy()
        df["contrast"] = label
        return df
    except Exception as e:
        print(f"  ERROR: {e}")
        return None


def plot_top_terms(df, label, out_path, top_n=15):
    """Bar plot of top enriched terms."""
    if df is None or len(df) == 0:
        return

    # Filter significant and take top per gene set
    df = df[df["Adjusted P-value"] < 0.05].copy()
    if len(df) == 0:
        print(f"  No significant terms for {label}")
        return

    for gs in df["Gene_set"].unique():
        sub = df[df["Gene_set"] == gs].nsmallest(top_n, "Adjusted P-value")
        if len(sub) == 0:
            continue

        # Clean term names
        terms = sub["Term"].str.split(" \\(").str[0].str[:55]
        values = -np.log10(sub["Adjusted P-value"])

        fig, ax = plt.subplots(figsize=(10, max(4, 0.4 * len(sub))))
        y_pos = np.arange(len(sub))
        colors = ["#d62728" if v > 5 else "#ff7f0e" if v > 3 else "#1f77b4"
                  for v in values]
        ax.barh(y_pos, values, color=colors, edgecolor="black", linewidth=0.3)
        ax.set_yticks(y_pos)
        ax.set_yticklabels(terms, fontsize=9)
        ax.invert_yaxis()
        ax.set_xlabel("-log10(adj. p-value)")
        ax.set_title(f"{label} -- {gs}")
        ax.grid(alpha=0.3, axis="x")
        plt.tight_layout()

        gs_clean = gs.lower().replace(" ", "_").replace("_2023", "").replace("_2021", "").replace("_2022", "")
        out = FIGURES / f"enrich_{label}_{gs_clean}.png"
        plt.savefig(out, dpi=150)
        plt.close()
        print(f"    Saved: {out}")


def main():
    print("=" * 60)
    print(" ORA Pathway Enrichment -- GBS")
    print("=" * 60)

    lookup = pd.read_csv(TABLES / "aptamer_to_gene_lookup.csv")

    contrasts = [
        ("acute_vs_recovery",   "Acute_vs_Recovery"),
        ("acute_vs_healthy",    "Acute_vs_Healthy"),
        ("recovery_vs_healthy", "Recovery_vs_Healthy"),
    ]

    all_results = []

    for fname, label in contrasts:
        f = TABLES / f"limma_{fname}_own.csv"
        if not f.exists():
            print(f"\n[{label}] SKIP -- file not found")
            continue

        print(f"\n[{label}]")
        df = pd.read_csv(f)
        genes = get_sig_genes(df, lookup)
        print(f"  Significant genes: {len(genes)}")

        res = run_enrichment(genes, label)
        if res is not None:
            out_csv = TABLES / f"enrich_{fname}.csv"
            res.to_csv(out_csv, index=False)
            print(f"  Saved: {out_csv}")
            all_results.append(res)
            plot_top_terms(res, fname, FIGURES)

    if all_results:
        combined = pd.concat(all_results, ignore_index=True)
        combined.to_csv(TABLES / "enrich_all_contrasts.csv", index=False)
        print(f"\nCombined results saved: {TABLES / 'enrich_all_contrasts.csv'}")


if __name__ == "__main__":
    main()
