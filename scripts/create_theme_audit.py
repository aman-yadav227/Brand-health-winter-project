"""Create a fresh, blind sample for checking automatic theme tags."""

import argparse
import csv
import random
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SOURCE = ROOT / "DATA" / "processed" / "reviews_november_2026_themed.csv"
GUIDED_KEY = ROOT / "analysis" / "validation_key.csv"
SAMPLE = ROOT / "analysis" / "theme_audit_sample.csv"
KEY = ROOT / "analysis" / "theme_audit_key.csv"
APPS = ("Netflix", "JioHotstar", "Amazon Prime Video")


def write_csv(path, fields, rows):
    with path.open("w", encoding="utf-8-sig", newline="") as destination:
        writer = csv.DictWriter(destination, fieldnames=fields)
        writer.writeheader()
        writer.writerows(rows)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--force", action="store_true", help="Replace the audit files and erase manual entries")
    args = parser.parse_args()
    if not args.force and (SAMPLE.exists() or KEY.exists()):
        parser.error("Audit files already exist. Use --force only to replace them.")

    with SOURCE.open(encoding="utf-8-sig", newline="") as source:
        rows = list(csv.DictReader(source))
    with GUIDED_KEY.open(encoding="utf-8-sig", newline="") as source:
        guided = {(row["app"], row["review_id"]) for row in csv.DictReader(source)}

    rng = random.Random(43)
    selected = []
    for app in APPS:
        for status in ("matched", "no_match"):
            pool = [row for row in rows if row["app"] == app and row["theme_tag_status"] == status
                    and row["review_text"].strip() and (app, row["review_id"]) not in guided]
            if len(pool) < 10:
                raise ValueError(f"Not enough reviews for {app} / {status}")
            selected.extend(rng.sample(pool, 10))
    rng.shuffle(selected)

    sample, key = [], []
    for index, row in enumerate(selected, 1):
        sample_id = f"A{index:03d}"
        sample.append({"sample_id": sample_id, "app": row["app"], "review_text": row["review_text"],
                       "manual_themes": "", "manual_sentiment": "", "notes": ""})
        key.append({"sample_id": sample_id, "review_id": row["review_id"], "app": row["app"],
                    "auto_themes": row["auto_themes"], "theme_tag_status": row["theme_tag_status"],
                    "text_language": row["text_language"], "model_sentiment": row["text_sentiment"]})
    SAMPLE.parent.mkdir(parents=True, exist_ok=True)
    write_csv(SAMPLE, ["sample_id", "app", "review_text", "manual_themes", "manual_sentiment", "notes"], sample)
    write_csv(KEY, ["sample_id", "review_id", "app", "auto_themes", "theme_tag_status", "text_language", "model_sentiment"], key)
    print(f"Created {len(sample)} audit reviews in {SAMPLE}")


if __name__ == "__main__":
    main()
