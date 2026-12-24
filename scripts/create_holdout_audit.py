"""Create a blind holdout after excluding all earlier guided and development reviews."""

import argparse
import csv
import random
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SOURCE = ROOT / "DATA" / "processed" / "reviews_november_2026_themed.csv"
SAMPLE = ROOT / "analysis" / "human_holdout_sample.csv"
KEY = ROOT / "analysis" / "human_holdout_key.csv"
APPS = ("Netflix", "JioHotstar", "Amazon Prime Video")


def read_csv(path):
    with path.open(encoding="utf-8-sig", newline="") as source:
        return list(csv.DictReader(source))


def write_csv(path, fields, rows):
    with path.open("w", encoding="utf-8-sig", newline="") as destination:
        writer = csv.DictWriter(destination, fieldnames=fields)
        writer.writeheader()
        writer.writerows(rows)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--force", action="store_true", help="Replace the holdout and erase annotations")
    args = parser.parse_args()
    if not args.force and (SAMPLE.exists() or KEY.exists()):
        parser.error("Holdout files already exist. Use --force only to replace them.")
    excluded = set()
    for path in (ROOT / "analysis" / "validation_key.csv", ROOT / "analysis" / "theme_audit_key.csv"):
        excluded.update((row["app"], row["review_id"]) for row in read_csv(path))
    rows = read_csv(SOURCE)
    rng = random.Random(2027)
    selected = []
    for app in APPS:
        pool = [r for r in rows if r["app"] == app and r["review_text"].strip()
                and (app, r["review_id"]) not in excluded]
        if len(pool) < 20:
            raise ValueError(f"Not enough holdout reviews for {app}")
        selected.extend(rng.sample(pool, 20))
    rng.shuffle(selected)
    sample, key = [], []
    for i, row in enumerate(selected, 1):
        sid = f"H{i:03d}"
        sample.append({"sample_id": sid, "app": row["app"], "review_text": row["review_text"],
                       "manual_themes": "", "manual_sentiment": "", "notes": ""})
        key.append({"sample_id": sid, "app": row["app"], "review_id": row["review_id"],
                    "auto_themes": row["auto_themes"], "text_language": row["text_language"],
                    "model_sentiment": row["text_sentiment"]})
    write_csv(SAMPLE, ["sample_id", "app", "review_text", "manual_themes", "manual_sentiment", "notes"], sample)
    write_csv(KEY, ["sample_id", "app", "review_id", "auto_themes", "text_language", "model_sentiment"], key)
    print(f"Created {len(sample)} blind holdout entries in {SAMPLE}")


if __name__ == "__main__":
    main()
