#!/usr/bin/env bash
set -euo pipefail

# Region-only download: chromosome X FASTA plus one genomic GTF (~60 MB).
# Typical total cost is under ~150 MB. No full Felis catus genome is downloaded.

FTP_BASE="https://ftp.ncbi.nlm.nih.gov/genomes/all"
REQUESTED_ASSEMBLY="GCF_043724275.1"
FALLBACK_ASSEMBLY="GCF_018350175.1"
FALLBACK_ASMDIR="GCF/018/350/175"
ASSEMBLY_NAME="F.catus_Fca126_mat1.0"
RAW_DIR="data/raw"
PROCESSED_DIR="data/processed"

usage() {
  cat <<'EOF'
Usage: bash scripts/01_download_region.sh [--help]

Downloads only chromosome X FASTA and the genomic GTF for the available cat assembly,
preferring GCF_043724275.1 and using verified GCF_018350175.1 as a fallback,
filters the GTF to chromosome X, and caches existing outputs.
Estimated download: under 150 MB. The script never downloads the full genome.
EOF
}

if [[ "${1:-}" == "--help" || "${1:-}" == "-h" ]]; then
  usage
  exit 0
fi

mkdir -p "${RAW_DIR}" "${PROCESSED_DIR}"

echo "[1/4] Preparing assembly report..."
if [[ -f "${RAW_DIR}/assembly_report.txt" ]]; then
  echo "  Skipping existing assembly_report.txt"
  if [[ -f "${RAW_DIR}/assembly_accession.txt" ]]; then
    ASSEMBLY=$(cat "${RAW_DIR}/assembly_accession.txt")
  else
    ASSEMBLY="${FALLBACK_ASSEMBLY}"
  fi
  if [[ "${ASSEMBLY}" == "${REQUESTED_ASSEMBLY}" ]]; then
    ASSEMBLY_NAME="Felis_catus_Fca126_mat1.0"
    ASSEMBLY_DIR="${FTP_BASE}/GCF/043/724/275/${ASSEMBLY}_${ASSEMBLY_NAME}"
  else
    ASSEMBLY_NAME="${ASSEMBLY_NAME}"
    ASSEMBLY_DIR="${FTP_BASE}/${FALLBACK_ASMDIR}/${ASSEMBLY}_${ASSEMBLY_NAME}"
  fi
else
  REPORT_FOUND=false
  for assembly_candidate in "${REQUESTED_ASSEMBLY}" "${FALLBACK_ASSEMBLY}"; do
    if [[ "${assembly_candidate}" == "${REQUESTED_ASSEMBLY}" ]]; then
      assembly_name="Felis_catus_Fca126_mat1.0"
      candidate="${FTP_BASE}/GCF/043/724/275/${assembly_candidate}_${assembly_name}/${assembly_candidate}_${assembly_name}_assembly_report.txt"
    else
      assembly_name="${ASSEMBLY_NAME}"
      candidate="${FTP_BASE}/${FALLBACK_ASMDIR}/${assembly_candidate}_${assembly_name}/${assembly_candidate}_${assembly_name}_assembly_report.txt"
    fi
    if curl --fail --location --silent --show-error --retry 3 \
      --output "${RAW_DIR}/assembly_report.txt" "${candidate}"; then
      REPORT_FOUND=true
      ASSEMBLY="${assembly_candidate}"
      ASSEMBLY_DIR="${candidate%/*}"
      ASSEMBLY_NAME="${assembly_name}"
      printf "%s\n" "${ASSEMBLY}" > "${RAW_DIR}/assembly_accession.txt"
      if [[ "${ASSEMBLY}" == "${REQUESTED_ASSEMBLY}" ]]; then
        echo "  Using requested assembly ${ASSEMBLY}"
      else
        echo "  WARNING: requested assembly ${REQUESTED_ASSEMBLY} is not currently available on NCBI FTP."
        echo "  Using verified fallback assembly ${ASSEMBLY} (${ASSEMBLY_NAME})."
      fi
      break
    fi
  done
  if [[ "${REPORT_FOUND}" != "true" ]]; then
    rm -f "${RAW_DIR}/assembly_report.txt"
    echo "ERROR: Neither ${REQUESTED_ASSEMBLY} nor verified fallback ${FALLBACK_ASSEMBLY} has an assembly report." >&2
    echo "No data download will continue." >&2
    exit 1
  fi
fi

echo "[2/4] Finding RefSeq accession for chromosome X..."
CHR_X=$(awk -F '\t' '!/^#/ {
  molecule=$3
  refseq=$7
  if (molecule ~ /^X$/ || $1 ~ /^chrX$/ || molecule ~ /^chromosome X$/) {
    print refseq; exit
  }
}' "${RAW_DIR}/assembly_report.txt")
if [[ -z "${CHR_X}" ]]; then
  echo "ERROR: Could not find chromosome X in the assembly report." >&2
  exit 1
fi
echo "  Chromosome X RefSeq accession: ${CHR_X}"

echo "[3/4] Downloading chromosome X FASTA (gzipped)..."
if [[ -f "${RAW_DIR}/chrX.fna.gz" ]]; then
  echo "  Skipping existing chrX.fna.gz"
else
  curl --fail --location --retry 3 \
    "https://eutils.ncbi.nlm.nih.gov/entrez/eutils/efetch.fcgi?db=nuccore&id=${CHR_X}&rettype=fasta&retmode=text" |
    gzip -n > "${RAW_DIR}/chrX.fna.gz"
fi

echo "[4/4] Downloading and filtering genomic GTF..."
if [[ -f "${RAW_DIR}/feline.gtf.gz" ]]; then
  echo "  Skipping existing feline.gtf.gz"
else
  GTF_URL="${ASSEMBLY_DIR}/${ASSEMBLY}_${ASSEMBLY_NAME}_genomic.gtf.gz"
  curl --fail --location --retry 3 --output "${RAW_DIR}/feline.gtf.gz" "${GTF_URL}"
fi
if [[ -f "${PROCESSED_DIR}/chrX.gtf" ]]; then
  echo "  Skipping existing chrX.gtf"
else
  gzip -dc "${RAW_DIR}/feline.gtf.gz" |
    awk -F '\t' -v x="${CHR_X}" '$1 == x || $1 == "chrX" || $1 == "X" {print}' \
    > "${PROCESSED_DIR}/chrX.gtf"
fi

echo "Final file sizes:"
du -h "${RAW_DIR}/assembly_report.txt" "${RAW_DIR}/chrX.fna.gz" "${RAW_DIR}/feline.gtf.gz" \
  "${PROCESSED_DIR}/chrX.gtf"
