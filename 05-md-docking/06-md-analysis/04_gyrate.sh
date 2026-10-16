#!/usr/bin/env bash
# Radius of gyration (compactness)
# Run after production MD completes.

set -e
cd ~/Desktop/Bioinfo-Proteomics/05-md-docking/04-md-setup/solvate

echo "=== Radius of gyration ==="
echo "Protein" | gmx gyrate \
    -s md.tpr \
    -f md.xtc \
    -o ../06-md-analysis/data/gyrate.xvg

echo "Done."
