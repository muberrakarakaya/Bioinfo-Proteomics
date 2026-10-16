#!/usr/bin/env bash
# 01_pdb2gmx.sh -- Generate GROMACS topology for EGFR.
#
# Force field: AMBER99SB-ILDN, water: TIP3P
# Histidine protonation: all HID (neutral default)

set -e

# --- Configuration ---
REPO_ROOT="$HOME/Desktop/Bioinfo-Proteomics"
INPUT="${REPO_ROOT}/05-md-docking/01-protein-prep/clean/egfr_clean.pdb"
OUTPUT="egfr"

echo "=================================================="
echo " Step 1: Protein topology (pdb2gmx)"
echo "=================================================="
echo " Repo root : $REPO_ROOT"
echo " Input     : $INPUT"
echo ""

if [ ! -f "$INPUT" ]; then
    echo "ERROR: Input not found."
    echo ""
    echo "Check if the file exists:"
    ls -la "$INPUT" 2>/dev/null || echo "  (file does not exist)"
    exit 1
fi

# Count histidines
N_HIS=$(grep -c "HIS A" "$INPUT" 2>/dev/null || echo 0)
echo " Histidine residues found: $N_HIS"
echo " All will be assigned HID (neutral)"
echo ""

# Build automated answers:
#   "0" per HIS (HID)
#   "1" for any other prompts (termini defaults)
ANSWERS=""
for i in $(seq 1 $N_HIS); do
    ANSWERS="${ANSWERS}0\n"
done
ANSWERS="${ANSWERS}1\n1\n"

echo " Running gmx pdb2gmx..."
echo ""

printf "$ANSWERS" | gmx pdb2gmx \
    -f "$INPUT" \
    -o "${OUTPUT}.gro" \
    -p "${OUTPUT}.top" \
    -i posre.itp \
    -ff amber99sb-ildn \
    -water tip3p \
    -ignh

echo ""
echo "=================================================="
echo " Output files:"
ls -lh "${OUTPUT}.gro" "${OUTPUT}.top" posre.itp 2>/dev/null
echo ""
echo " Topology includes:"
grep "include" "${OUTPUT}.top" 2>/dev/null
echo "=================================================="
