#!/usr/bin/env python
"""
04_volcano.py -- Volcano plots for the three GBS contrasts.

Input:
    04-real-data/GBS/results/tables/limma_*_own.csv

Output:
    04-real-data/GBS/results/figures/volcano_*.png

Usage:
    python 04-real-data/GBS/scripts/04_volcano.py
"""
import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
from pathlib import Path

TABLES  = Path("04-real-data/GBS/results/tables")
FIGURES = Path("04-real-data/GBS/results/figures")
LOOKUP  = TABLES / "aptamer_to_gene_lookup.csv"

# Load aptamer -> gene lookup
lookup = pd.read_csv(LOOKUP)
apt2gene = dict(zip(lookup["AptName"], lookup["GeneSymbol"]))


def volcano(df, title, out_path, fdr_cut=0.05, lfc_cut=1):
    """Draw volcano plot for one contrast."""
    # Gene symbols
    df = df.copy()
    df["Gene"] = df["AptName"].map(apt2gene).fillna(df["AptName"])

    # Significance categories
    sig_up   = (df["adj.P.Val"] < fdr_cut) & (df["logFC"] >  lfc_cut)
    sig_down = (df["adj.P.Val"] < fdr_cut) & (df["logFC"] < -lfc_cut)
    not_sig  = ~(sig_up | sig_down)

    # -log10 p
    df["neglog10p"] = -np.log10(df["adj.P.Val"].clip(lower=1e-300))

    fig, ax = plt.subplots(figsize=(8, 6))

    # Points
    ax.scatter(df.loc[not_sig,  "logFC"], df.loc[not_sig,  "neglog10p"],
               c="#b0b0b0", s=8, alpha=0.5, label="Not significant")
    ax.scatter(df.loc[sig_up,   "logFC"], df.loc[sig_up,   "neglog10p"],
               c="#d62728", s=15, alpha=0.8,
               label=f"Up in treatment (n={sig_up.sum()})")
    ax.scatter(df.loc[sig_down, "logFC"], df.loc[sig_down, "neglog10p"],
               c="#1f77b4", s=15, alpha=0.8,
               label=f"Down in treatment (n={sig_down.sum()})")

    # Thresholds
    ax.axhline(-np.log10(fdr_cut), color="grey", linestyle="--", linewidth=0.7)
    ax.axvline( lfc_cut,  color="grey", linestyle="--", linewidth=0.7)
    ax.axvline(-lfc_cut,  color="grey", linestyle="--", linewidth=0.7)

    # Labels for top hits
    top = df[sig_up | sig_down].nsmallest(10, "adj.P.Val")
    for _, row in top.iterrows():
        ax.annotate(row["Gene"],
                    (row["logFC"], row["neglog10p"]),
                    fontsize=7, alpha=0.9,
                    xytext=(3, 3), textcoords="offset points")

    ax.set_xlabel("log2 fold change")
    ax.set_ylabel("-log10 (adj. p-value)")
    ax.set_title(title)
    ax.legend(loc="lower right", fontsize=8, framealpha=0.9)
    ax.grid(alpha=0.2)
    plt.tight_layout()
    plt.savefig(out_path, dpi=150)
    plt.close()
    print(f"  Saved: {out_path}")


def main():
    print("=" * 60)
    print(" Volcano plots -- GBS")
    print("=" * 60)

    contrasts = [
        ("acute_vs_recovery",   "Acute vs Recovery (paired)"),
        ("acute_vs_healthy",    "Acute vs Healthy (adj.)"),
        ("recovery_vs_healthy", "Recovery vs Healthy (adj.)"),
    ]

    for name, title in contrasts:
        f = TABLES / f"limma_{name}_own.csv"
        if not f.exists():
            print(f"  SKIP (not found): {f}")
            continue
        df = pd.read_csv(f)
        print(f"\n[{name}]")
        volcano(df, title, FIGURES / f"volcano_{name}.png")


if __name__ == "__main__":
    main()
