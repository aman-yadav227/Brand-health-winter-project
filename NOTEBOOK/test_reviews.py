"""Collect November 2026 reviews from Google Play and Apple's public review feed."""

import csv
import json
from datetime import date, datetime, timezone
from pathlib import Path
from urllib.request import Request, urlopen

from google_play_scraper import Sort, reviews


APPS = {
    "Netflix": {"google_play": "com.netflix.mediaclient", "app_store": "363590051"},
    "JioHotstar": {"google_play": "in.startv.hotstar", "app_store": "934459219"},
    "Amazon Prime Video": {
        "google_play": "com.amazon.avod.thirdpartyclient",
        "app_store": "545519333",
    },
}
START_DATE = date(2026, 11, 1)
END_DATE = date(2026, 12, 1)  # exclusive
COUNTRY = "in"
LANGUAGE = "en"
OUTPUT = Path(__file__).resolve().parents[1] / "DATA" / "raw" / "reviews_november_2026.csv"


def in_period(review_date):
    return START_DATE <= review_date < END_DATE


def collect_google_play(app_name, app_id):
    rows = {}
    token = None
    while True:
        batch, token = reviews(
            app_id,
            lang=LANGUAGE,
            country=COUNTRY,
            sort=Sort.NEWEST,
            count=200,
            continuation_token=token,
        )
        if not batch:
            break
        dates = []
        for item in batch:
            review_date = item["at"].date()
            dates.append(review_date)
            if in_period(review_date):
                review_id = item.get("reviewId") or f"{review_date}-{item['content']}"
                rows[review_id] = {
                    "app": app_name,
                    "store": "Google Play",
                    "country": COUNTRY,
                    "review_id": item.get("reviewId", ""),
                    "date": review_date.isoformat(),
                    "rating": item.get("score", ""),
                    "title": "",
                    "review_text": item.get("content", ""),
                    "app_version": item.get("reviewCreatedVersion") or "",
                }
        if min(dates) < START_DATE or token is None:
            break
    return list(rows.values())


def apple_label(entry, key):
    return entry.get(key, {}).get("label", "")


def collect_app_store(app_name, app_id):
    rows = {}
    # Apple's public customer-review feed exposes a limited number of recent pages.
    for page in range(1, 11):
        url = (
            f"https://itunes.apple.com/{COUNTRY}/rss/customerreviews/"
            f"page={page}/id={app_id}/sortby=mostrecent/json"
        )
        request = Request(url, headers={"User-Agent": "Mozilla/5.0"})
        with urlopen(request, timeout=30) as response:
            feed = json.load(response)
        entries = feed.get("feed", {}).get("entry", [])
        if isinstance(entries, dict):
            entries = [entries]
        dates = []
        for item in entries:
            raw_date = apple_label(item, "updated")
            if not raw_date:
                continue
            review_date = datetime.fromisoformat(raw_date.replace("Z", "+00:00")).date()
            dates.append(review_date)
            if in_period(review_date):
                review_id = apple_label(item, "id")
                rows[review_id or f"{review_date}-{apple_label(item, 'content')}"] = {
                    "app": app_name,
                    "store": "Apple App Store",
                    "country": COUNTRY,
                    "review_id": review_id,
                    "date": review_date.isoformat(),
                    "rating": apple_label(item, "im:rating"),
                    "title": apple_label(item, "title"),
                    "review_text": apple_label(item, "content"),
                    "app_version": apple_label(item, "im:version"),
                }
        if not entries or (dates and min(dates) < START_DATE):
            break
    return list(rows.values())


def main():
    rows = []
    for app_name, ids in APPS.items():
        for store_name, collector in (
            ("Google Play", collect_google_play),
            ("Apple App Store", collect_app_store),
        ):
            try:
                found = collector(app_name, ids["google_play" if store_name == "Google Play" else "app_store"])
                rows.extend(found)
                print(f"{app_name} | {store_name}: {len(found)} November reviews", flush=True)
            except Exception as error:
                print(f"{app_name} | {store_name}: fetch failed ({error})", flush=True)

    OUTPUT.parent.mkdir(parents=True, exist_ok=True)
    columns = ["app", "store", "country", "review_id", "date", "rating", "title", "review_text", "app_version"]
    temporary_output = OUTPUT.with_suffix(".tmp")
    with temporary_output.open("w", newline="", encoding="utf-8-sig") as csv_file:
        writer = csv.DictWriter(csv_file, fieldnames=columns)
        writer.writeheader()
        writer.writerows(rows)
    temporary_output.replace(OUTPUT)
    print(f"Saved {len(rows)} reviews to {OUTPUT}", flush=True)


if __name__ == "__main__":
    main()
