#!/usr/bin/env bash
# 01_acpype.sh -- Generate GROMACS parameters for Erlotinib using acpype.
#
# Method: AM1-BCC charges + GAFF2 atom types
# Net charge: 0 (neutral Erlotinib)

set -e

REPO_ROOT="$HOME/Desktop/Bioinfo-Proteomics"
INPUT="${REPO_ROOT}/05-md-docking/03-docking/erlotinib_ligand.pdb"
OUTPUT_DIR="erlotinib_acpype"

echo "=================================================="
echo " Step 2: Ligand parameters (acpype)"
echo "=================================================="
echo " Input : $INPUT"
echo " Output: $OUTPUT_DIR"
echo ""

if [ ! -f "$INPUT" ]; then
    echo "ERROR: Input not found."
    echo "Expected: $INPUT"
    exit 1
fi

rm -rf "${OUTPUT_DIR}"

echo " Running acpype (20-30 minutes)..."
echo ""

acpype \
    -i "$INPUT" \
    -b ERL \
    -c bcc \
    -a gaff2 \
    -n 0 \
    -o gmx

echo ""
echo " Output files:"
ls -lh "${OUTPUT_DIR}/" 2>/dev/null
