"""Add a simple positive/neutral/negative label from each review rating."""

import csv
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parents[1]
INPUT_FILE = PROJECT_ROOT / "DATA" / "raw" / "reviews_november_2026.csv"
OUTPUT_FILE = PROJECT_ROOT / "DATA" / "processed" / "reviews_november_2026_labeled.csv"


def main():
    OUTPUT_FILE.parent.mkdir(parents=True, exist_ok=True)
    with INPUT_FILE.open(encoding="utf-8-sig", newline="") as source:
        reader = csv.DictReader(source)
        fieldnames = list(reader.fieldnames or [])
        if "rating_sentiment" not in fieldnames:
            fieldnames.append("rating_sentiment")
        rows = []
        for row in reader:
            rating = int(row["rating"])
            if rating >= 4:
                row["rating_sentiment"] = "positive"
            elif rating == 3:
                row["rating_sentiment"] = "neutral"
            else:
                row["rating_sentiment"] = "negative"
            rows.append(row)

    temporary_file = OUTPUT_FILE.with_suffix(".tmp")
    with temporary_file.open("w", encoding="utf-8-sig", newline="") as destination:
        writer = csv.DictWriter(destination, fieldnames=fieldnames)
        writer.writeheader()
        writer.writerows(rows)
    temporary_file.replace(OUTPUT_FILE)
    print(f"Rating-labelled {len(rows)} reviews")
    print(f"Saved to {OUTPUT_FILE}")


if __name__ == "__main__":
    main()
