#!/usr/bin/env bash
# Radius of gyration

set -e
cd ~/Desktop/Bioinfo-Proteomics/05-md-docking/04-md-setup/solvate_v2

echo "=== Radius of gyration ==="
printf "Protein\n" | gmx gyrate \
    -s md.tpr \
    -f md.xtc \
    -o ../../06-md-analysis/data/gyrate.xvg

echo "Done."
