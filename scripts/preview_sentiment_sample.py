"""Preview multilingual text sentiment on a small, balanced review sample."""

import csv
import os
import random
import re
from pathlib import Path


PROJECT_ROOT = Path(__file__).resolve().parents[1]
os.environ.setdefault("HF_HOME", str(PROJECT_ROOT / ".cache" / "huggingface"))

from transformers import pipeline


INPUT_FILE = PROJECT_ROOT / "DATA" / "processed" / "reviews_november_2026_labeled.csv"
MODEL_NAME = "airzipm/sentiment-analysis-muril-v2"
DEVANAGARI = re.compile(r"[\u0900-\u097F]")


def main():
    with INPUT_FILE.open(encoding="utf-8-sig", newline="") as csv_file:
        rows = list(csv.DictReader(csv_file))

    rng = random.Random(42)
    sample = []
    for app_name in sorted({row["app"] for row in rows}):
        app_rows = [row for row in rows if row["app"] == app_name and row["review_text"].strip()]
        hindi_rows = [row for row in app_rows if DEVANAGARI.search(row["review_text"])]
        latin_rows = [row for row in app_rows if not DEVANAGARI.search(row["review_text"])]
        sample.extend(rng.sample(latin_rows, min(4, len(latin_rows))))
        sample.extend(rng.sample(hindi_rows, min(2, len(hindi_rows))))

    classifier = pipeline("text-classification", model=MODEL_NAME, tokenizer=MODEL_NAME, device=-1)
    for row in sample:
        prediction = classifier(row["review_text"][:1000], truncation=True, max_length=128)[0]
        print(
            f"{row['app']} | stars={row['rating']} | text={prediction['label']} "
            f"({prediction['score']:.2f}) | {row['review_text'][:120]}"
        )


if __name__ == "__main__":
    main()
