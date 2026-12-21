# Methodology

## Pipeline

The project uses a region-only workflow based on the NCBI reference assembly
**Felis catus Fca126_mat1.0**. The script targets GCF_043724275.1 and falls back to the
verified public NCBI assembly GCF_018350175.1 if the target has not been published:

1. `01_download_region.sh` obtains the small assembly report, resolves the
   RefSeq accession for chromosome X, downloads only that chromosome through
   NCBI E-utilities, and downloads the genomic GTF.
2. The GTF is filtered to chromosome X and ARHGAP36 is identified in
   `02_extract_ARHGAP36_locus.py`.
3. Pysam extracts a one-megabase window on each side of ARHGAP36. Samtools
   faidx is the fallback when pysam cannot open or index the FASTA.
4. `03_simulate_inheritance.py` provides an X-linked Mendelian model and
   Monte Carlo offspring simulation.
5. `04_visualize.py` summarizes the simulated data and creates figures.

## Region-only strategy

The full cat genome is roughly 2.5 GB and is intentionally never downloaded.
NCBI E-utilities fetch chromosome X, while the GTF is filtered locally. The
intended download is under approximately 150 MB, keeping the project usable in
Codespaces free-tier limits (2 vCPU, 8 GB RAM, 15 GB storage).

## Reproducibility

Create and activate the environment:

```bash
conda env create -f environment.yml
conda activate cat-orange
```

Then run scripts 01 through 04 in numerical order. Script 01 is idempotent:
existing assembly, FASTA, GTF, and processed GTF outputs are reused. Script 02
clearly reports when 01 has not been run.

## Tools

- Conda/Conda-forge and Bioconda for the environment
- curl and NCBI E-utilities for chromosome X retrieval
- pysam and samtools for FASTA indexing and coordinate extraction
- pandas, NumPy, matplotlib, and seaborn for simulation and visualization

## Limitations

The phenotype data are synthetic, the locus coordinates for the 5-kb deletion
remain an explicit TODO until exact literature coordinates are added, and the
Mendelian model omits penetrance, recombination, population structure, selection,
and experimental measurement error.
