"""Label English, Hindi, and Hinglish review text in a separate CSV."""

import csv
import os
import re
from pathlib import Path

from langdetect import DetectorFactory, detect_langs
from langdetect.lang_detect_exception import LangDetectException

PROJECT_ROOT = Path(__file__).resolve().parents[1]
os.environ.setdefault("HF_HOME", str(PROJECT_ROOT / ".cache" / "huggingface"))

from transformers import pipeline

INPUT_FILE = PROJECT_ROOT / "DATA" / "processed" / "reviews_november_2026_labeled.csv"
OUTPUT_FILE = PROJECT_ROOT / "DATA" / "processed" / "reviews_november_2026_processed.csv"
MODEL_NAME = "airzipm/sentiment-analysis-muril-v2"
BATCH_SIZE = 16
CHECKPOINT_EVERY = 256
DEVANAGARI = re.compile(r"[\u0900-\u097F]")
HINDI_MARKERS = {
    "acha", "achha", "accha", "achhi", "acchi", "bahut", "bohot", "bakwas",
    "bekar", "bekaar", "hai", "hain", "hona", "hota", "hoti", "kya", "kyu",
    "kyun", "mai", "mein", "mera", "meri", "mere", "mujhe", "nahi", "nahin",
    "nhi", "par", "toh", "tum", "yaar", "badiya",
}
SHORT_ENGLISH_TEXTS = {
    "bad", "bad app", "cool", "excellent", "good", "good app", "great", "great app",
    "love it", "nice", "nice app", "not good", "ok", "okay", "super", "very good",
}


def get_text_language(text):
    cleaned = text.strip()
    if not cleaned:
        return ""
    if DEVANAGARI.search(cleaned):
        return "Hindi"

    tokens = set(re.findall(r"[a-z]+", cleaned.lower()))
    if tokens & HINDI_MARKERS:
        return "Hinglish"
    if cleaned.lower().strip(" .!?,👍😊❤️") in SHORT_ENGLISH_TEXTS:
        return "English"

    try:
        predictions = detect_langs(cleaned[:1000])
    except LangDetectException:
        return "Other/uncertain"
    if predictions and predictions[0].lang == "en" and predictions[0].prob >= 0.75:
        return "English"
    return "Other/uncertain"


def save_checkpoint(rows, fieldnames):
    temporary_file = OUTPUT_FILE.with_suffix(".tmp")
    with temporary_file.open("w", encoding="utf-8-sig", newline="") as destination:
        writer = csv.DictWriter(destination, fieldnames=fieldnames)
        writer.writeheader()
        writer.writerows(rows)
    temporary_file.replace(OUTPUT_FILE)


def main():
    DetectorFactory.seed = 0
    with INPUT_FILE.open(encoding="utf-8-sig", newline="") as source:
        reader = csv.DictReader(source)
        rows = list(reader)
        fieldnames = list(reader.fieldnames or [])

    for column in ("text_language", "text_sentiment", "text_sentiment_score"):
        if column not in fieldnames:
            fieldnames.append(column)

    # Reuse earlier results if this script is restarted after an interruption.
    saved_by_id = {}
    if OUTPUT_FILE.exists():
        with OUTPUT_FILE.open(encoding="utf-8-sig", newline="") as previous:
            for saved_row in csv.DictReader(previous):
                key = saved_row.get("review_id", "")
                if key:
                    saved_by_id[key] = saved_row

    language_counts = {}
    for row in rows:
        old = saved_by_id.get(row.get("review_id", ""), {})
        language = old.get("text_language") or get_text_language(row.get("review_text", ""))
        row["text_language"] = language
        row["text_sentiment"] = old.get("text_sentiment", "")
        row["text_sentiment_score"] = old.get("text_sentiment_score", "")
        language_counts[language or "Empty"] = language_counts.get(language or "Empty", 0) + 1

    supported_rows = [
        row for row in rows
        if row["text_language"] in {"English", "Hindi", "Hinglish"}
    ]
    pending_rows = [row for row in supported_rows if not row["text_sentiment"]]
    print(
        f"Reviews: {len(rows)} total; {len(supported_rows)} supported; "
        f"{len(supported_rows) - len(pending_rows)} already done; {len(pending_rows)} remaining.",
        flush=True,
    )

    if pending_rows:
        classifier = pipeline("text-classification", model=MODEL_NAME, tokenizer=MODEL_NAME, device=-1)
        completed = len(supported_rows) - len(pending_rows)
        for start in range(0, len(pending_rows), BATCH_SIZE):
            batch = pending_rows[start:start + BATCH_SIZE]
            predictions = classifier(
                [row["review_text"][:1000] for row in batch],
                truncation=True,
                max_length=128,
            )
            for row, prediction in zip(batch, predictions):
                row["text_sentiment"] = prediction["label"].lower()
                row["text_sentiment_score"] = f"{prediction['score']:.4f}"
            completed += len(batch)
            if completed % CHECKPOINT_EVERY < len(batch) or completed == len(supported_rows):
                save_checkpoint(rows, fieldnames)
                print(f"Checkpoint saved: {completed}/{len(supported_rows)} supported reviews", flush=True)

    save_checkpoint(rows, fieldnames)
    print("Language counts:", language_counts)
    print(f"Saved {len(rows)} rows to {OUTPUT_FILE}")


if __name__ == "__main__":
    main()
