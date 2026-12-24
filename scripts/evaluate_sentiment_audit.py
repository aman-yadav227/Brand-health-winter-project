"""Compare completed review sentiment labels with model labels."""

import argparse
import csv
from collections import Counter
from pathlib import Path

from tag_review_themes import SENTIMENTS, write_csv


def read_csv(path):
    with path.open(encoding="utf-8-sig", newline="") as source:
        return list(csv.DictReader(source))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--sample", type=Path, required=True)
    parser.add_argument("--key", type=Path, required=True)
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    key = {row["sample_id"]: row for row in read_csv(args.key)}
    counts = Counter()
    for row in read_csv(args.sample):
        label = row["manual_sentiment"].strip().lower()
        if not label or label == "unclear":
            continue
        if label not in SENTIMENTS:
            raise SystemExit(f"Unknown sentiment for {row['sample_id']}")
        if row["sample_id"] not in key:
            raise SystemExit(f"Missing key for {row['sample_id']}")
        model = key[row["sample_id"]]["model_sentiment"]
        if model in SENTIMENTS:
            counts[(label, model)] += 1
    total = sum(counts.values())
    if not total:
        raise SystemExit("No completed labels with model predictions to compare.")
    rows = [{"reviewer_label": a, "model_label": b, "count": counts[(a, b)]}
            for a in SENTIMENTS for b in SENTIMENTS]
    write_csv(args.output, list(rows[0]), rows)
    agreement = sum(counts[(label, label)] for label in SENTIMENTS)
    print(f"Agreement: {agreement}/{total} ({100*agreement/total:.1f}%). Saved {args.output}")


if __name__ == "__main__":
    main()
