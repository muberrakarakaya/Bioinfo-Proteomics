#!/usr/bin/env bash
# RMSD analysis (protein backbone vs starting structure)
# Run after production MD completes.

set -e
cd ~/Desktop/Bioinfo-Proteomics/05-md-docking/04-md-setup/solvate

echo "=== Backbone RMSD ==="
echo "Backbone" | gmx rms \
    -s md.tpr \
    -f md.xtc \
    -o ../06-md-analysis/data/rmsd_backbone.xvg \
    -tu ns

echo "=== Ligand RMSD ==="
echo "Other" | gmx rms \
    -s md.tpr \
    -f md.xtc \
    -o ../06-md-analysis/data/rmsd_ligand.xvg \
    -tu ns

echo "Done."
