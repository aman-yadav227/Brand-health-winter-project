"""Compare theme annotations with the automatic tags. Keep annotation provenance explicit."""

import argparse
import csv
from pathlib import Path

from tag_review_themes import RULES, write_csv

ROOT = Path(__file__).resolve().parents[1]
DEFAULT_SAMPLE = ROOT / "analysis" / "theme_audit_sample.csv"
KEY = ROOT / "analysis" / "theme_audit_key.csv"
DEFAULT_OUTPUT = ROOT / "analysis" / "theme_audit_metrics.csv"


def ratio(numerator, denominator):
    return f"{numerator / denominator:.4f}" if denominator else ""


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--sample", type=Path, default=DEFAULT_SAMPLE)
    parser.add_argument("--output", type=Path, default=DEFAULT_OUTPUT)
    parser.add_argument("--key", type=Path, default=KEY)
    args = parser.parse_args()
    with args.sample.open(encoding="utf-8-sig", newline="") as source:
        sample = list(csv.DictReader(source))
    with args.key.open(encoding="utf-8-sig", newline="") as source:
        key = {row["sample_id"]: row for row in csv.DictReader(source)}

    themes = set(RULES)
    pairs = []
    for row in sample:
        entry = row["manual_themes"].strip().lower()
        if not entry or entry == "unclear":
            continue
        labels = {part.strip() for part in entry.split(";") if part.strip()}
        if "general" in labels:
            if len(labels) != 1:
                raise SystemExit(f"Use general alone for {row['sample_id']}")
            labels = set()
        if labels - themes:
            raise SystemExit(f"Unknown theme in {row['sample_id']}: {sorted(labels - themes)}")
        if row["sample_id"] not in key:
            raise SystemExit(f"Missing key for {row['sample_id']}")
        predicted = set(filter(None, key[row["sample_id"]]["auto_themes"].split(";")))
        pairs.append((labels, predicted))

    if not pairs:
        raise SystemExit("No completed theme annotations yet.")
    metrics = []
    for theme in RULES:
        tp = sum(theme in human and theme in auto for human, auto in pairs)
        fp = sum(theme not in human and theme in auto for human, auto in pairs)
        fn = sum(theme in human and theme not in auto for human, auto in pairs)
        metrics.append({"theme": theme, "reviewed_rows": len(pairs), "true_positive": tp,
                        "false_positive": fp, "false_negative": fn,
                        "precision": ratio(tp, tp + fp), "recall": ratio(tp, tp + fn)})
    write_csv(args.output, list(metrics[0]), metrics)
    print(f"Compared {len(pairs)} annotated reviews. Saved {args.output}")


if __name__ == "__main__":
    main()
