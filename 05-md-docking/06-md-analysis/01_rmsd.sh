#!/usr/bin/env bash
# RMSD analysis (production MD)

set -e
cd ~/Desktop/Bioinfo-Proteomics/05-md-docking/04-md-setup/solvate_v2

echo "=== Backbone RMSD ==="
printf "Backbone\nBackbone\n" | gmx rms \
    -s md.tpr \
    -f md.xtc \
    -o ../../06-md-analysis/data/rmsd_backbone.xvg \
    -tu ns

echo "=== Ligand RMSD (fit Backbone, calc UNL) ==="
printf "Backbone\nOther\n" | gmx rms \
    -s md.tpr \
    -f md.xtc \
    -o ../../06-md-analysis/data/rmsd_ligand.xvg \
    -tu ns

echo "Done."
