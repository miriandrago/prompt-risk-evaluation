"""Plot simple descriptive metric averages from an experiment CSV."""
import argparse
import csv
from collections import defaultdict
from pathlib import Path

def main():
    p = argparse.ArgumentParser()
    p.add_argument("csv_file")
    p.add_argument("--out", default="outputs/summary.png")
    args = p.parse_args()
    with Path(args.csv_file).open(newline="", encoding="utf-8") as f:
        rows = list(csv.DictReader(f))
    if not rows:
        raise ValueError("No rows found")
    providers = {r["provider"] for r in rows}
    if len(providers) != 1:
        raise ValueError("Do not mix providers in one plot")
    provider = next(iter(providers))
    import matplotlib.pyplot as plt
    keys = ("category_recall", "hazard_phrase_recall", "mitigation_phrase_recall")
    grouped = defaultdict(list)
    for row in rows:
        grouped[row["method"]].append(row)
    methods = list(grouped)
    fig, ax = plt.subplots(figsize=(10, 5))
    x = list(range(len(methods)))
    width = .25
    for idx, key in enumerate(keys):
        values = [sum(float(r[key]) for r in grouped[m]) / len(grouped[m]) for m in methods]
        ax.bar([v + (idx - 1) * width for v in x], values, width, label=key.replace("_", " "))
    ax.set_xticks(x, methods, rotation=13)
    ax.set_ylim(0, 1.08)
    ax.set_ylabel("Mean descriptive coverage (0-1)")
    ax.legend(fontsize=8)
    ax.set_title("MOCK — NOT LLM MEASUREMENTS" if provider == "mock" else "MODEL OUTPUTS — heuristic scoring only")
    fig.tight_layout()
    Path(args.out).parent.mkdir(parents=True, exist_ok=True)
    fig.savefig(args.out, dpi=160)
    print(args.out)

if __name__ == "__main__":
    main()
