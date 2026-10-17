#!/usr/bin/env bash
# Protein-ligand H-bond analysis

set -e
cd ~/Desktop/Bioinfo-Proteomics/05-md-docking/04-md-setup/solvate_v2

echo "=== H-bonds (Protein + UNL) ==="
printf "Protein\nOther\n" | gmx hbond \
    -s md.tpr \
    -f md.xtc \
    -num ../../06-md-analysis/data/hbonds_number.xvg

echo "Done."
