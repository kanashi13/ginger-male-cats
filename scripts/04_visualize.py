#!/usr/bin/env python3
"""Create publication-friendly visualizations from inheritance simulation results."""

from pathlib import Path
import sys
import importlib.util

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import pandas as pd
import seaborn as sns

SCRIPT_PATH = Path(__file__).resolve().parent / "03_simulate_inheritance.py"
spec = importlib.util.spec_from_file_location("cat_inheritance", SCRIPT_PATH)
inheritance = importlib.util.module_from_spec(spec)
spec.loader.exec_module(inheritance)

sns.set_theme(style="whitegrid", context="notebook")
TABLE = Path("results/tables/inheritance_simulation.csv")
FIGURES = Path("results/figures")


def make_heatmap():
    cross_rows = []
    for male in inheritance.MALES:
        for female in inheritance.FEMALES:
            probabilities = inheritance.cross_offspring(male, female)
            for (sex, genotype), probability in probabilities.items():
                cross_rows.append({
                    "male": male,
                    "female": female,
                    "offspring": f"{sex}: {genotype}",
                    "phenotype": inheritance.phenotype(genotype),
                    "probability": probability,
                })
    frame = pd.DataFrame(cross_rows)
    pivot = frame.pivot_table(
        index=["male", "female"],
        columns=["offspring"],
        values="probability",
        aggfunc="sum",
        fill_value=0,
    )
    fig, ax = plt.subplots(figsize=(12, 7))
    sns.heatmap(pivot, annot=True, fmt=".2f", cmap="YlOrBr", vmin=0, vmax=0.5,
                cbar_kws={"label": "Probability"}, ax=ax)
    ax.set_xlabel("Offspring sex and genotype")
    ax.set_ylabel("Parental cross")
    ax.set_title("Punnett-style offspring genotype probabilities")
    fig.tight_layout()
    fig.savefig(FIGURES / "inheritance_heatmap.png", dpi=150)
    plt.close(fig)


def make_sex_summary():
    frame = pd.read_csv(TABLE)
    frame["orange_frequency"] = frame["phenotype"].eq("orange").mul(frame["frequency"])
    summary = frame.groupby(["cross", "sex"], as_index=False)["orange_frequency"].sum()
    summary["orange_percent"] = summary["orange_frequency"] * 100
    fig, ax = plt.subplots(figsize=(8, 5))
    sns.barplot(data=summary, x="cross", y="orange_percent", hue="sex", ax=ax)
    ax.set_ylim(0, 100)
    ax.set_ylabel("% orange offspring")
    ax.set_xlabel("Parental cross")
    ax.set_title("Orange phenotype frequency by sex")
    ax.tick_params(axis="x", rotation=20)
    fig.tight_layout()
    fig.savefig(FIGURES / "sex_bias_summary.png", dpi=150)
    plt.close(fig)


def main():
    if not TABLE.exists():
        print(f"ERROR: Missing {TABLE}. Run python scripts/03_simulate_inheritance.py first.")
        return 1
    FIGURES.mkdir(parents=True, exist_ok=True)
    make_heatmap()
    make_sex_summary()
    print(f"Wrote {FIGURES / 'inheritance_heatmap.png'}")
    print(f"Wrote {FIGURES / 'sex_bias_summary.png'}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
