# Cat Orange Genetics

**An educational bioinformatics project exploring the genetics of orange coat color in cats and why orange cats are predominantly male.**

## Inspiration

This project started after learning that my own pet ginger cat is a male British cat. I wanted to understand the genetics behind orange coat color and why it is more commonly observed in male cats.

## Main Question

Why are orange cats mostly male? The orange locus is X-linked. Male cats have XY sex chromosomes, so one copy of the O allele is enough to produce an orange phenotype. Female cats have XX sex chromosomes and require two copies (O/O) for a uniformly orange coat, while heterozygous O/o females are typically tortoiseshell or calico.



## Scientific Hypothesis

- Males are XY: O/Y is orange and o/Y is non-orange.
- Females are XX: O/O is orange, O/o is tortoiseshell/calico, and o/o is non-orange.
- Two 2024 studies in *Current Biology* identified a 5-kb deletion in a non-coding regulatory region of **ARHGAP36** on the X chromosome as the causal orange-coat variant.
- The deletion causes ectopic ARHGAP36 expression in melanocytes, inhibits the Mc1r-cAMP-PKA pathway, and reduces dark eumelanin production.

## Project Structure

```text
.
├── README.md
├── LICENSE
├── environment.yml
├── .devcontainer/devcontainer.json
├── data/
│   ├── raw/
│   ├── processed/
│   └── metadata/sample_phenotypes.csv
├── scripts/
│   ├── 01_download_region.sh
│   ├── 02_extract_ARHGAP36_locus.py
│   ├── 03_simulate_inheritance.py
│   └── 04_visualize.py
├── notebooks/01_orange_genetics_explained.ipynb
├── results/{figures,tables}/
└── docs/{methodology.md,scientific_background.md}
```

## Installation and Execution

```bash
conda env create -f environment.yml
conda init bash
source ~/.bashrc
conda activate cat-orange

bash scripts/01_download_region.sh
python scripts/02_extract_ARHGAP36_locus.py
python scripts/03_simulate_inheritance.py
python scripts/04_visualize.py
```

The first script downloads only chromosome X and annotation data. It does not download the complete cat genome (approximately 2.5 GB). The expected download size is below approximately 150 MB.

## Data Sources

- Reference genome: **Felis catus Fca126_mat1.0**
- Assembly target: **GCF_043724275.1**
- Verified NCBI fallback: **GCF_018350175.1**
- NCBI BioProject: **PRJNA1227987**
- Phenotype records in this repository are synthetic and must not be interpreted as real sample data.

See [methodology](docs/methodology.md) and [scientific background](docs/scientific_background.md) for the pipeline and literature details.

## Limitations

This project is designed for a resource-limited Codespace. The genomic analysis is restricted to chromosome X and a narrow ARHGAP36 window. The simulated and synthetic phenotype data do not replace population or experimental evidence.

## License

This project is released under the MIT License. See [LICENSE](LICENSE) for details.