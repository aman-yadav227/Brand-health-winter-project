"""Create a reproducible review sample and a separate answer key for validation."""

import argparse
import csv
import random
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SOURCE = ROOT / "DATA" / "processed" / "reviews_november_2026_processed.csv"
OUTPUT = ROOT / "analysis"
APPS = ("Netflix", "JioHotstar", "Amazon Prime Video")
PER_APP = 50
SEED = 42

# These are suggestions for review. A missing match requires a human decision.
THEME_TERMS = {
    "content_library": ("content", "catalog", "catalogue", "library", "movies", "shows", "anime", "series", "season", "episodes", "कंटेंट", "फिल्म", "सीरीज"),
    "entertainment": ("entertaining", "enjoyed", "enjoy", "boring", "binge", "entertainment", "मज़ेदार", "मजेदार"),
    "subscription_value": ("subscription", "subscribe", "price", "expensive", "payment", "pay", "plan", "cost", "value for money", "महंगा", "पैसे", "पैसा", "mehenga"),
    "ads": ("ad", "ads", "advertisement", "advertisements", "विज्ञापन"),
    "usability_discovery": ("interface", "navigation", "navigate", "search", "recommendations", "recommendation", "user interface", "खोज"),
    "device_compatibility": ("device", "devices", "compatible", "compatibility", "smart tv", "android tv", "cast", "casting"),
    "account_management": ("login", "log in", "sign in", "account", "profile", "password", "लॉगिन"),
    "stability_playback": ("crash", "crashes", "crashing", "buffering", "loading", "playback", "error", "lag", "slow", "not working", "लोड"),
}


def suggest_themes(text):
    text = text.casefold()
    return ";".join(
        theme for theme, terms in THEME_TERMS.items()
        if any(re.search(r"(?<!\w)" + re.escape(term.casefold()) + r"(?!\w)", text) for term in terms)
    )


def write_csv(path, fields, rows):
    with path.open("w", encoding="utf-8-sig", newline="") as destination:
        writer = csv.DictWriter(destination, fieldnames=fields)
        writer.writeheader()
        writer.writerows(rows)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--force", action="store_true", help="Replace existing sample files, including manual entries")
    args = parser.parse_args()
    sample_file = OUTPUT / "validation_sample.csv"
    key_file = OUTPUT / "validation_key.csv"
    if not args.force and (sample_file.exists() or key_file.exists()):
        parser.error("Sample files already exist. Use --force only if you intend to replace them.")

    with SOURCE.open(encoding="utf-8-sig", newline="") as source:
        rows = list(csv.DictReader(source))
    rng = random.Random(SEED)
    selected = []
    for app in APPS:
        eligible = [row for row in rows if row["app"] == app and row["text_sentiment"] and row["review_text"].strip()]
        if len(eligible) < PER_APP:
            raise ValueError(f"Not enough labelled reviews for {app}")
        selected.extend(rng.sample(eligible, PER_APP))
    rng.shuffle(selected)

    sample, key = [], []
    for index, row in enumerate(selected, 1):
        sample_id = f"R{index:03d}"
        sample.append({"sample_id": sample_id, "app": row["app"], "review_text": row["review_text"],
                       "manual_sentiment": "", "manual_themes": "", "notes": ""})
        key.append({"sample_id": sample_id, "review_id": row["review_id"], "app": row["app"],
                    "rating": row["rating"], "text_language": row["text_language"],
                    "model_sentiment": row["text_sentiment"], "model_score": row["text_sentiment_score"],
                    "suggested_themes": suggest_themes(row["review_text"])})
    OUTPUT.mkdir(parents=True, exist_ok=True)
    write_csv(sample_file, ["sample_id", "app", "review_text", "manual_sentiment", "manual_themes", "notes"], sample)
    write_csv(key_file, ["sample_id", "review_id", "app", "rating", "text_language", "model_sentiment", "model_score", "suggested_themes"], key)
    print(f"Created {len(sample)} reviews in {sample_file} and {key_file}")


if __name__ == "__main__":
    main()
