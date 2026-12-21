#!/usr/bin/env python3
"""Extract the ARHGAP36 region from chromosome X."""

from pathlib import Path
import json
import subprocess
import sys

GTF = Path("data/processed/chrX.gtf")
FASTA = Path("data/raw/chrX.fna.gz")
OUT_FA = Path("data/processed/arhgap36_window.fa")
OUT_JSON = Path("data/processed/arhgap36_locus.json")


def find_gene(gtf_path):
    gene_start = gene_end = None
    chromosome = None
    with gtf_path.open() as handle:
        for line in handle:
            if not line or line.startswith("#"):
                continue
            fields = line.rstrip().split("\t")
            if len(fields) < 9:
                continue
            attrs = fields[8]
            if 'gene_name "ARHGAP36"' not in attrs and 'gene_id "ARHGAP36"' not in attrs:
                continue
            chromosome = fields[0]
            start, end = int(fields[3]), int(fields[4])
            gene_start = start if gene_start is None else min(gene_start, start)
            gene_end = end if gene_end is None else max(gene_end, end)
    if gene_start is None:
        raise RuntimeError("ARHGAP36 was not found in the chromosome X GTF")
    return chromosome, gene_start, gene_end


def main():
    missing = [str(path) for path in (GTF, FASTA) if not path.exists()]
    if missing:
        print("ERROR: Missing required input:", ", ".join(missing))
        print("Run: bash scripts/01_download_region.sh")
        return 1

    try:
        chromosome, gene_start, gene_end = find_gene(GTF)
    except Exception as exc:
        print(f"ERROR: {exc}")
        return 1

    try:
        import pysam
        fasta = pysam.FastaFile(str(FASTA))
    except Exception:
        try:
            subprocess.run(["samtools", "faidx", str(FASTA)], check=True)
            import pysam
            fasta = pysam.FastaFile(str(FASTA))
        except Exception as exc:
            print(f"ERROR: Could not index/read chromosome X FASTA: {exc}")
            print("Ensure pysam or samtools is available, then run 01_download_region.sh.")
            return 1

    try:
        chromosome_length = fasta.get_reference_length(chromosome)
    except KeyError:
        candidates = [name for name in fasta.references if name == chromosome]
        if not candidates:
            print(f"ERROR: FASTA does not contain GTF chromosome {chromosome}")
            return 1
        chromosome = candidates[0]
        chromosome_length = fasta.get_reference_length(chromosome)

    window_start = max(0, gene_start - 1_000_000)
    window_end = min(chromosome_length, gene_end + 1_000_000)
    sequence = fasta.fetch(chromosome, window_start, window_end)
    fasta.close()

    OUT_FA.parent.mkdir(parents=True, exist_ok=True)
    with OUT_FA.open("w") as handle:
        handle.write(f">{chromosome}:{window_start}-{window_end}\n")
        for i in range(0, len(sequence), 80):
            handle.write(sequence[i:i + 80] + "\n")

    summary = {
        "chromosome": chromosome,
        "gene": "ARHGAP36",
        "gene_start": gene_start,
        "gene_end": gene_end,
        "window_start": window_start,
        "window_end": window_end,
        "chromosome_length": chromosome_length,
        "five_kb_deletion_region": None,
        "notes": "TODO: fill exact 5-kb deletion coordinates from the 2024 Current Biology paper."
    }
    OUT_JSON.write_text(json.dumps(summary, indent=2) + "\n")
    print(f"Wrote {OUT_FA}")
    print(f"Wrote {OUT_JSON}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
