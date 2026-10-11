#!/usr/bin/env python
"""
02_log2_qc.py -- Log2 transform + QC plots for GBS data.

Follows the paper: only log2 transform, no median normalization.

Input:
    04-real-data/GBS/results/tables/GBS_mapped.csv

Output:
    04-real-data/GBS/results/tables/GBS_log2.csv
    04-real-data/GBS/results/figures/pca_gbs.png
    04-real-data/GBS/results/figures/correlation_gbs.png

Usage:
    python 04-real-data/GBS/scripts/02_log2_qc.py
"""
import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
import seaborn as sns
from pathlib import Path
from sklearn.decomposition import PCA

INPUT = Path("04-real-data/GBS/results/tables/GBS_mapped.csv")
TABLES = Path("04-real-data/GBS/results/tables")
FIGURES = Path("04-real-data/GBS/results/figures")
FIGURES.mkdir(parents=True, exist_ok=True)


def main():
    print("=" * 60)
    print(" Log2 transform + QC plots")
    print("=" * 60)

    # 1. Load
    df = pd.read_csv(INPUT)
    meta_cols = ["SampleId", "Age", "Sex", "Group", "matching_ID"]
    protein_cols = [c for c in df.columns if c not in meta_cols]

    print(f"\n[1/4] Loaded data")
    print(f"      Shape       : {df.shape}")
    print(f"      Proteins    : {len(protein_cols)}")
    print(f"      Samples     : {len(df)}")

    # 2. Check for non-positive values (log2 is undefined for <= 0)
    print(f"\n[2/4] Checking value range before log2")
    mat_raw = df[protein_cols].values
    print(f"      Min         : {np.nanmin(mat_raw):.2f}")
    print(f"      Max         : {np.nanmax(mat_raw):.2f}")
    print(f"      Zeros       : {(mat_raw == 0).sum()}")
    print(f"      Negative    : {(mat_raw < 0).sum()}")
    print(f"      NaN         : {np.isnan(mat_raw).sum()}")

    # 3. Log2 transform (paper method: log2 only)
    print(f"\n[3/4] Log2 transform")
    mat_log2 = np.log2(df[protein_cols].values)
    df_log2 = df.copy()
    df_log2[protein_cols] = mat_log2
    print(f"      Range after : {np.nanmin(mat_log2):.3f} - {np.nanmax(mat_log2):.3f}")

    # Save log2 matrix
    out_csv = TABLES / "GBS_log2.csv"
    df_log2.to_csv(out_csv, index=False)
    print(f"      Saved       : {out_csv}")

    # 4. PCA + correlation
    print(f"\n[4/4] QC plots")

    # Transpose: PCA expects samples as rows
    X = mat_log2  # already samples x proteins

    # Fill NaN with row mean just for QC visualization
    X_imp = np.where(np.isnan(X), np.nanmean(X, axis=0), X)

    pca = PCA(n_components=2)
    coords = pca.fit_transform(X_imp)
    var = pca.explained_variance_ratio_ * 100

    # --- PCA plot ---
    colors = {
        "GBS_Acute":       "#d62728",   # red
        "GBS_Recovery":    "#ff7f0e",   # orange
        "Healthy_Control": "#1f77b4",   # blue
    }

    fig, ax = plt.subplots(figsize=(7, 6))
    for (x, y), grp in zip(coords, df["Group"]):
        ax.scatter(x, y, c=colors.get(grp, "grey"), s=70,
                   edgecolors="black", linewidth=0.5, alpha=0.85)
    ax.set_xlabel(f"PC1 ({var[0]:.1f}%)")
    ax.set_ylabel(f"PC2 ({var[1]:.1f}%)")
    ax.set_title("PCA of GBS SomaScan data (log2)")
    for g, c in colors.items():
        ax.scatter([], [], c=c, label=g, s=70, edgecolors="black")
    ax.legend(loc="best")
    ax.grid(alpha=0.3)
    plt.tight_layout()
    pca_path = FIGURES / "pca_gbs.png"
    plt.savefig(pca_path, dpi=150)
    plt.close()
    print(f"      Saved PCA   : {pca_path}")

    # --- Correlation heatmap ---
    df_mat = pd.DataFrame(X_imp, columns=protein_cols)
    df_mat.index = df["SampleId"].values
    corr = df_mat.T.corr(method="spearman")

    # Order samples by group for better visualization
    order = df.sort_values("Group")["SampleId"].values
    corr = corr.loc[order, order]

    fig, ax = plt.subplots(figsize=(10, 9))
    sns.heatmap(corr, cmap="RdYlBu_r", vmin=0.8, vmax=1.0,
                square=True, linewidths=0,
                cbar_kws={"label": "Spearman r", "shrink": 0.7},
                ax=ax)
    ax.set_title("Sample correlation (Spearman, ordered by group)")
    ax.set_xticklabels([])
    ax.set_yticklabels([])
    plt.tight_layout()
    corr_path = FIGURES / "correlation_gbs.png"
    plt.savefig(corr_path, dpi=150)
    plt.close()
    print(f"      Saved corr  : {corr_path}")

    # Summary stats
    print(f"\nSummary:")
    print(f"      log2 range    : {mat_log2.min():.3f} - {mat_log2.max():.3f}")
    print(f"      PC1 var       : {var[0]:.1f}%")
    print(f"      PC2 var       : {var[1]:.1f}%")

    # Group-mean correlation
    print(f"\nMean within-group correlation:")
    for grp in sorted(df["Group"].unique()):
        idx = df["Group"] == grp
        sub_corr = corr.loc[df.loc[idx, "SampleId"], df.loc[idx, "SampleId"]]
        # Exclude diagonal
        vals = sub_corr.values[np.triu_indices_from(sub_corr.values, k=1)]
        print(f"      {grp:20s} {vals.mean():.3f}  (n={idx.sum()})")

    print("\nDone.")


if __name__ == "__main__":
    main()
