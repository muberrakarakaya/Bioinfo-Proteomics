#!/usr/bin/env bash
# 00_setup.sh -- Conda environment setup and verification
# Usage: bash scripts/00_setup.sh

set -e

echo "======================================"
echo " Setting up proteomics environment"
echo "======================================"

if ! command -v conda &> /dev/null; then
    echo "ERROR: conda not found. Install Miniconda:"
    echo "https://docs.conda.io/en/latest/miniconda.html"
    exit 1
fi

echo -e "\n[1/3] Creating conda environment..."
conda create -y -n proteomics -c bioconda -c conda-forge \
  python=3.11 pandas numpy matplotlib seaborn scipy \
  pyteomics pyopenms requests \
  r-base r-essentials \
  bioconductor-msnbase bioconductor-limma \
  bioconductor-msstats bioconductor-qfeatures

echo -e "\n[2/3] Verifying Python packages..."
conda run -n proteomics python -c "import pandas, pyteomics, pyopenms, requests; print('  Python OK')"

echo -e "\n[3/3] Verifying R packages..."
conda run -n proteomics R -e "suppressMessages(library(MSnbase)); suppressMessages(library(limma)); cat('  R OK\n')"

echo -e "\n======================================"
echo " Setup complete!"
echo " Activate with: conda activate proteomics"
echo "======================================"
