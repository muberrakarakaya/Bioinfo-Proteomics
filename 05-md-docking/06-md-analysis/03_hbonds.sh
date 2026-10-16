#!/usr/bin/env bash
# Protein-ligand H-bond analysis
# Run after production MD completes.

set -e
cd ~/Desktop/Bioinfo-Proteomics/05-md-docking/04-md-setup/solvate

echo "=== H-bonds (protein-ligand) ==="
gmx hbond \
    -s md.tpr \
    -f md.xtc \
    -n index.ndx \
    -num ../06-md-analysis/data/hbonds_number.xvg

echo "Done."
