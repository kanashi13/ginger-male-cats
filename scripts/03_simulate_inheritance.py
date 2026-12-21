#!/usr/bin/env python3
"""X-linked inheritance model and Monte Carlo simulation for cat orange color."""

import argparse
import random
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import pandas as pd

MALES = ("O/Y", "o/Y")
FEMALES = ("O/O", "O/o", "o/o")


def phenotype(genotype):
    if genotype in ("O/Y", "O/O"):
        return "orange"
    if genotype == "O/o":
        return "tortie"
    return "black"


def female_genotype(paternal, maternal):
    if paternal == maternal:
        return f"{paternal}/{maternal}"
    return "O/o"


def cross_offspring(male, female):
    """Return offspring probabilities keyed by (sex, genotype)."""
    maternal = female.split("/")
    paternal = male.split("/")[0]
    counts = {}
    maternal_unique = list(dict.fromkeys(maternal))
    maternal_prob = 1.0 / len(maternal_unique)
    for allele in maternal_unique:
        son_gt = f"{allele}/Y"
        counts.setdefault(("male", son_gt), 0)
        counts[("male", son_gt)] += 0.5 * maternal_prob
    for allele in maternal_unique:
        daughter_gt = female_genotype(paternal, allele)
        counts.setdefault(("female", daughter_gt), 0)
        counts[("female", daughter_gt)] += 0.5 * maternal_prob
    return {key: value for key, value in counts.items()}


def build_cross_table():
    rows = []
    for male in MALES:
        for female in FEMALES:
            parts = []
            for (sex, genotype), probability in cross_offspring(male, female).items():
                parts.append(f"{sex}:{genotype}={probability:.2f}")
            rows.append({"male": male, "female": female, "offspring": "; ".join(parts)})
    return pd.DataFrame(rows)


def monte_carlo(male, female, n=10000, seed=42):
    rng = random.Random(seed)
    maternal = female.split("/")
    paternal = male.split("/")[0]
    outcomes = []
    for _ in range(n):
        maternal_allele = rng.choice(maternal)
        sex = "male" if rng.random() < 0.5 else "female"
        if sex == "male":
            genotype = f"{maternal_allele}/Y"
        else:
            genotype = female_genotype(paternal, maternal_allele)
        outcomes.append({"sex": sex, "genotype": genotype, "phenotype": phenotype(genotype)})
    return pd.DataFrame(outcomes)


def write_simulation(male, female, n, seed):
    df = monte_carlo(male, female, n, seed)
    summary = (df.groupby(["sex", "genotype", "phenotype"], as_index=False)
               .size().rename(columns={"size": "count"}))
    summary["cross"] = f"{male} × {female}"
    summary["frequency"] = summary["count"] / n
    summary = summary[["cross", "sex", "genotype", "phenotype", "count", "frequency"]]

    table_path = Path("results/tables/inheritance_simulation.csv")
    table_path.parent.mkdir(parents=True, exist_ok=True)
    summary.to_csv(table_path, index=False)

    proportions = df.assign(orange=df["phenotype"].eq("orange")).groupby("sex")["orange"].mean()
    fig, ax = plt.subplots(figsize=(6, 4))
    ax.bar(proportions.index, proportions.values * 100, color=["#5b78a5", "#e89a46"])
    ax.set_ylabel("% orange offspring")
    ax.set_xlabel("Sex")
    ax.set_ylim(0, 100)
    ax.set_title(f"{male} × {female}")
    for x, value in enumerate(proportions.values):
        ax.text(x, value * 100 + 2, f"{value * 100:.1f}%", ha="center")
    fig.tight_layout()
    fig_path = Path("results/figures/orange_by_sex.png")
    fig_path.parent.mkdir(parents=True, exist_ok=True)
    fig.savefig(fig_path, dpi=150)
    plt.close(fig)

    print("\nMonte Carlo:", f"{male} × {female}", f"(N={n:,}, seed={seed})")
    print("% orange by sex:")
    print((proportions * 100).round(2).to_string())
    print(f"Wrote {table_path}")
    print(f"Wrote {fig_path}")


def main():
    parser = argparse.ArgumentParser(description="Simulate X-linked cat orange inheritance")
    parser.add_argument("--male", default="O/Y", choices=MALES)
    parser.add_argument("--female", default="O/o", choices=FEMALES)
    parser.add_argument("--n", type=int, default=10000)
    parser.add_argument("--seed", type=int, default=42)
    args = parser.parse_args()

    print("Offspring cross table:")
    table = build_cross_table()
    print(table.to_string(index=False))
    write_simulation(args.male, args.female, args.n, args.seed)


if __name__ == "__main__":
    main()
