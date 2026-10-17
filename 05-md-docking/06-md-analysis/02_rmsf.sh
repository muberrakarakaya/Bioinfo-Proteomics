#!/usr/bin/env bash
# RMSF analysis (per-residue flexibility)

set -e
cd ~/Desktop/Bioinfo-Proteomics/05-md-docking/04-md-setup/solvate

echo "=== Protein RMSF ==="
printf "Protein\n" | gmx rmsf \
    -s md.tpr \
    -f md.xtc \
    -o ../06-md-analysis/data/rmsf_protein.xvg \
    -res

echo "Done."
