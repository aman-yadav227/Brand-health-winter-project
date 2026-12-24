"""Build a self-contained interactive dashboard from the themed review CSV."""

import csv
import json
from collections import defaultdict
from datetime import date
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SOURCE = ROOT / "DATA" / "processed" / "reviews_november_2026_themed.csv"
TEMPLATE = ROOT / "dashboard" / "template.html"
OUTPUT = ROOT / "dashboard" / "index.html"
APPS = {"Netflix", "JioHotstar", "Amazon Prime Video"}
THEMES = {"content_library", "entertainment", "subscription_value", "ads", "usability_discovery",
          "device_compatibility", "account_management", "stability_playback"}


def main():
    daily = {}
    with SOURCE.open(encoding="utf-8-sig", newline="") as source:
        for row in csv.DictReader(source):
            app = row["app"]
            if app not in APPS:
                raise ValueError(f"Unexpected app: {app}")
            day = date.fromisoformat(row["date"]).isoformat()
            key = (day, app)
            entry = daily.setdefault(key, {"date": day, "app": app, "total": 0, "labeled": 0,
                                           "negative": 0, "topics": {}})
            entry["total"] += 1
            sentiment = row["text_sentiment"]
            if sentiment in {"positive", "neutral", "negative"}:
                entry["labeled"] += 1
            if sentiment == "negative":
                entry["negative"] += 1
            tags = set(filter(None, row["auto_themes"].split(";")))
            if tags - THEMES:
                raise ValueError(f"Unexpected themes: {sorted(tags - THEMES)}")
            for theme in tags:
                counts = entry["topics"].setdefault(theme, [0, 0])
                counts[0] += 1
                counts[1] += int(sentiment == "negative")
    if not daily:
        raise ValueError("No reviews found")
    data = [daily[key] for key in sorted(daily)]
    encoded = json.dumps(data, ensure_ascii=True, separators=(",", ":")).replace("<", "\\u003c")
    template = TEMPLATE.read_text(encoding="utf-8")
    if template.count("__DASHBOARD_DATA__") != 1:
        raise ValueError("Dashboard template must contain one data placeholder")
    OUTPUT.write_text(template.replace("__DASHBOARD_DATA__", encoded), encoding="utf-8")
    print(f"Built {OUTPUT} from {sum(row['total'] for row in data)} reviews across {len(data)} daily platform groups")


if __name__ == "__main__":
    main()
