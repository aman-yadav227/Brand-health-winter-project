"""Check the review pipeline and generate the working analysis report."""

import csv
import json
import re
from collections import Counter, defaultdict
from datetime import date
from pathlib import Path

from tag_review_themes import APPS, RULES, SENTIMENTS, tag_themes, write_csv

ROOT = Path(__file__).resolve().parents[1]
DATA = ROOT / "DATA"
ANALYSIS = ROOT / "analysis"
RAW = DATA / "raw" / "reviews_november_2026.csv"
RATED = DATA / "processed" / "reviews_november_2026_labeled.csv"
PROCESSED = DATA / "processed" / "reviews_november_2026_processed.csv"
THEMED = DATA / "processed" / "reviews_november_2026_themed.csv"
DASHBOARD = ROOT / "dashboard" / "index.html"
THEME_NAMES = {
    "content_library": "Content library", "entertainment": "Entertainment",
    "subscription_value": "Subscription and value", "ads": "Ads",
    "usability_discovery": "Usability and discovery", "device_compatibility": "Device compatibility",
    "account_management": "Account management", "stability_playback": "Stability and playback",
}


def read_csv(path):
    with path.open(encoding="utf-8-sig", newline="") as source:
        reader = csv.DictReader(source)
        return list(reader.fieldnames or []), list(reader)


def index(rows, label):
    result = {}
    for row in rows:
        key = (row["app"], row["review_id"])
        if not all(key) or key in result:
            raise ValueError(f"{label}: missing or duplicate app/review_id")
        result[key] = row
    return result


def percent(n, d):
    return f"{100*n/d:.2f}" if d else "—"


def main():
    raw_fields, raw_rows = read_csv(RAW)
    raw_index = index(raw_rows, "raw")
    previous_fields, previous = raw_fields, raw_index
    for path in (RATED, PROCESSED, THEMED):
        fields, rows = read_csv(path)
        current = index(rows, path.name)
        if current.keys() != previous.keys():
            raise ValueError(f"{path.name}: review IDs differ from the previous stage")
        for key, row in current.items():
            if any(row.get(field) != previous[key].get(field) for field in previous_fields):
                raise ValueError(f"{path.name}: existing fields changed for {key}")
        previous_fields, previous = fields, current

    counts = defaultdict(Counter)
    themes = defaultdict(Counter)
    daily = Counter()
    dates = []
    for row in previous.values():
        app = row["app"]
        if app not in APPS:
            raise ValueError(f"Unexpected app {app}")
        day = date.fromisoformat(row["date"]).isoformat()
        dates.append(day)
        rating = int(row["rating"])
        if not 1 <= rating <= 5:
            raise ValueError("Rating outside 1–5")
        expected = "positive" if rating >= 4 else "neutral" if rating == 3 else "negative"
        if row["rating_sentiment"] != expected:
            raise ValueError("Rating sentiment does not match the rating")
        sentiment = row["text_sentiment"]
        if sentiment and sentiment not in SENTIMENTS:
            raise ValueError("Unknown text sentiment")
        if sentiment:
            score = float(row["text_sentiment_score"])
            if not 0 <= score <= 1:
                raise ValueError("Text sentiment score outside 0–1")
        tags = list(filter(None, row["auto_themes"].split(";")))
        if tags != tag_themes(row["review_text"]) or len(tags) != len(set(tags)):
            raise ValueError("Stored themes differ from current rules")
        status = "matched" if tags else ("no_match" if row["review_text"].strip() else "empty")
        if row["theme_tag_status"] != status:
            raise ValueError("Theme status does not match tags")
        c = counts[app]
        c["total"] += 1
        c["stars"] += rating
        c["tagged"] += bool(tags)
        if sentiment:
            c["labelled"] += 1
            c[sentiment] += 1
        daily[(day, app)] += 1
        for tag in tags:
            t = themes[(app, tag)]
            t["mentions"] += 1
            if sentiment == "negative":
                t["negative"] += 1

    html = DASHBOARD.read_text(encoding="utf-8")
    match = re.search(r"const DATA = (.*?);\nconst APPS", html, re.S)
    if not match:
        raise ValueError("Dashboard data missing")
    embedded = json.loads(match.group(1))
    dashboard_daily = Counter({(r["date"], r["app"]): r["total"] for r in embedded})
    if dashboard_daily != daily:
        raise ValueError("Dashboard totals differ from the themed CSV")

    _, brand_rows = read_csv(ANALYSIS / "brand_summary.csv")
    _, theme_rows = read_csv(ANALYSIS / "theme_summary.csv")
    for row in brand_rows:
        if int(row["reviews"]) != counts[row["app"]]["total"]:
            raise ValueError("Brand summary is stale")
    for row in theme_rows:
        actual = themes[(row["app"], row["theme"])]
        if int(row["reviews_with_theme"]) != actual["mentions"] or int(row["negative_text_with_theme"]) != actual["negative"]:
            raise ValueError("Theme summary is stale")

    quality = {
        "checks": "passed",
        "review_count": len(previous),
        "date_start": min(dates), "date_end": max(dates),
        "reviews_by_app": {app: counts[app]["total"] for app in APPS},
        "text_labelled": sum(c["labelled"] for c in counts.values()),
        "theme_matched": sum(c["tagged"] for c in counts.values()),
        "checked": ["unique app and review IDs", "unchanged fields across pipeline stages",
                    "ratings and rating labels", "text labels and scores", "current theme rules",
                    "summary counts", "dashboard daily totals"],
        "limitations": ["Automated labels are heuristic and require independent human review.",
                        "Review IDs do not establish whether reviews are authentic.",
                        "Dashboard visual interactions were not browser verified in this environment."],
    }
    (ANALYSIS / "data_quality.json").write_text(json.dumps(quality, indent=2) + "\n", encoding="utf-8")

    # The AI review was used to refine rules. Agreement is diagnostic only.
    _, ai = read_csv(ANALYSIS / "theme_audit_ai_review.csv")
    _, key = read_csv(ANALYSIS / "theme_audit_key.csv")
    key = {r["sample_id"]: r for r in key}
    confusion = Counter()
    for row in ai:
        human_like = row["manual_sentiment"]
        model = key[row["sample_id"]]["model_sentiment"]
        if human_like in SENTIMENTS and model in SENTIMENTS:
            confusion[(human_like, model)] += 1
    diagnostic = [{"ai_assisted_label": a, "model_label": b, "count": confusion[(a, b)]}
                  for a in SENTIMENTS for b in SENTIMENTS]
    write_csv(ANALYSIS / "sentiment_ai_diagnostic.csv", list(diagnostic[0]), diagnostic)
    compared = sum(confusion.values())
    agreed = sum(confusion[(s, s)] for s in SENTIMENTS)

    lines = [
        "# OTT Brand Health review analysis", "",
        "## Scope and method", "",
        f"This report compares Netflix with JioHotstar and Amazon Prime Video using {len(previous):,} Google Play reviews from the India storefront, dated {min(dates)} to {max(dates)}.",
        "The sample contains people who posted reviews. Storefront country does not establish reviewer residence. Results describe review signals and cannot measure overall brand awareness or market share.",
        "", "Ratings are summarized across all reviews. Text sentiment is a model prediction available for only part of the data. Topics are overlapping keyword matches, and each review can match multiple topics.",
        "", "## Platform comparison", "",
        "| Platform | Reviews | Average stars | Text labels | Positive text | Negative text |",
        "| --- | ---: | ---: | ---: | ---: | ---: |",
    ]
    for app in APPS:
        c = counts[app]
        lines.append(f"| {app} | {c['total']:,} | {c['stars']/c['total']:.2f}/5 | {c['labelled']:,} | {percent(c['positive'],c['labelled'])}% | {percent(c['negative'],c['labelled'])}% |")
    lines += ["", "Text percentages use the number of text-labelled reviews for each platform. Reviews without a text label are excluded from these percentages.",
              "", "## Topic mentions", "",
              "Each cell shows the share of all reviews for that platform matching the topic. Topics overlap and percentages can sum to more than 100%.",
              "", "| Topic | Netflix | JioHotstar | Amazon Prime Video |",
              "| --- | ---: | ---: | ---: |"]
    for theme in ("ads", "subscription_value", "content_library", "stability_playback",
                  "usability_discovery", "device_compatibility", "account_management", "entertainment"):
        cells = [f"{percent(themes[(app,theme)]['mentions'],counts[app]['total'])}%" for app in APPS]
        lines.append(f"| {THEME_NAMES[theme]} | {' | '.join(cells)} |")
    lines += ["", "## Findings", ""]
    for app in APPS:
        c = counts[app]
        top = sorted(RULES, key=lambda t: themes[(app,t)]["mentions"], reverse=True)[:2]
        descriptions = [f"{THEME_NAMES[t].lower()} ({themes[(app,t)]['mentions']:,} reviews, {percent(themes[(app,t)]['mentions'],c['total'])}%)" for t in top]
        lines.append(f"- **{app}** has {c['stars']/c['total']:.2f} average stars. Its most frequently matched topics are {descriptions[0]} and {descriptions[1]}.")
    lines += ["", "## Suggested follow-up", "",
              "- **Netflix** should review examples about subscription value and account access, then verify recurring pain points before prioritizing changes.",
              "- **JioHotstar** should investigate ad frequency and playback reliability in the matching reviews, including whether the complaints occur during live viewing.",
              "- **Amazon Prime Video** should review comments on paid access, ads and rental restrictions to understand which experiences drive dissatisfaction.",
              "- Compare the same dates and use rates alongside counts. Confirm the subject of each complaint with a human review before making product decisions.",
              "", "## Quality and limitations", "",
              f"The pipeline integrity checks passed for {len(previous):,} reviews. See [data_quality.json](data_quality.json) for the checks.",
              f"An AI-assisted development review was compared with model sentiment on {compared} labelled entries, with {agreed} matching labels. This is an in-sample diagnostic and the reviewer is not an independent human annotator.",
              "The same development sample informed the keyword rules, so its theme metrics cannot establish general accuracy. A separate blind human holdout is available in [human_holdout_sample.csv](human_holdout_sample.csv).",
              "A negative overall review can mention a theme positively. The dashboard's negative plus topic measure is a co-occurrence signal, and cannot establish theme-specific complaint counts. Keyword rules can miss languages and context or match unrelated text.",
              "The sample covers one storefront and one month. App Store reviews were unavailable for the selected period in the attempted feed. Review volume and selection differ across apps.",
              "", "## Explore", "", "Open [the interactive dashboard](../dashboard/index.html) to change dates, platforms, topics, measure and chart type.", ""]
    (ANALYSIS / "BRAND_HEALTH_REPORT.md").write_text("\n".join(lines), encoding="utf-8")
    print(f"Data integrity passed for {len(previous)} reviews. Report saved to {ANALYSIS / 'BRAND_HEALTH_REPORT.md'}")


if __name__ == "__main__":
    main()
