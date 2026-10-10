#!/usr/bin/env bash
# 02_download.sh -- Download a dataset from PRIDE / ProteomeXchange via FTP
#
# Usage:
#   bash scripts/02_download.sh PXD000464 2014 01
#   bash scripts/02_download.sh PXD000001 2012 03
#
# Arguments:
#   $1 = Dataset accession (required)
#   $2 = Year of submission (required for FTP path)
#   $3 = Month of submission (required for FTP path)

set -e

DATASET="${1:?Usage: bash scripts/02_download.sh PXDxxxxxx YYYY MM}"
YEAR="${2:?Year required (e.g., 2014)}"
MONTH="${3:?Month required (e.g., 01)}"

BASE_URL="ftp://ftp.pride.ebi.ac.uk/pride/data/archive/${YEAR}/${MONTH}/${DATASET}"
OUTDIR="data/raw/${DATASET}"

mkdir -p "${OUTDIR}"

echo "======================================"
echo " PRIDE Dataset Download"
echo "======================================"
echo " Accession : ${DATASET}"
echo " Year/Month: ${YEAR}/${MONTH}"
echo " FTP URL   : ${BASE_URL}"
echo " Output    : ${OUTDIR}"
echo "======================================"

# Check if dataset exists
if ! wget --spider -q "${BASE_URL}/" 2>/dev/null; then
    echo -e "\nERROR: Dataset not found at:"
    echo "  ${BASE_URL}"
    echo -e "\nTips:"
    echo "  1. Check the year/month in the accession's submission date"
    echo "  2. Find it at: https://www.ebi.ac.uk/pride/archive/projects/${DATASET}"
    echo "  3. Or search: https://proteomecentral.proteomexchange.org"
    exit 1
fi

echo -e "\nDownloading files...\n"

wget -r -np -nH --cut-dirs=5 \
  "${BASE_URL}/" \
  -P "${OUTDIR}/" \
  --reject="index.html*" \
  --progress=bar:force 2>&1 | tail -5

echo -e "\n======================================"
echo " Download summary"
echo "======================================"

FILE_COUNT=$(find "${OUTDIR}" -type f | wc -l | tr -d ' ')
echo " Files downloaded: ${FILE_COUNT}"

echo -e "\n File list:"
find "${OUTDIR}" -type f -exec ls -lh {} \; | \
  awk '{printf "   %-10s %s\n", $5, $NF}' | head -20

TOTAL=$(du -sh "${OUTDIR}" | cut -f1)
echo -e "\n Total size: ${TOTAL}"

echo -e "\n======================================"
echo " Done."
echo "======================================"
