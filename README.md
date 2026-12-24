# OTT Brand Health

A review-based comparison of Netflix, the focal brand, with JioHotstar and Amazon Prime Video. The project turns Google Play reviews into sentiment and topic summaries and an interactive dashboard.

## Scope

- Google Play India storefront, November 1–30, 2026
- 12,665 reviews across the three apps
- Netflix 7,188 · JioHotstar 2,997 · Amazon Prime Video 2,480
- The attempted Apple public feed returned no reviews for this period. The dataset contains Google Play reviews only.

Storefront country does not establish the reviewer's residence. Reviews reflect people who posted and cannot measure awareness or market share.

## Explore the results

- [Analysis report](analysis/BRAND_HEALTH_REPORT.md) contains comparisons, suggested follow-up and limitations.
- Open [dashboard/index.html](dashboard/index.html) locally in a browser. It works offline and offers date windows, custom dates, platform and topic filters, bar charts, daily trends, counts and percentages.
- [Brand summary](analysis/brand_summary.csv) and [theme summary](analysis/theme_summary.csv) contain the figures behind the report.
- [Data quality checks](analysis/data_quality.json) record pipeline integrity checks.

The dashboard covers the dates in the dataset. Its negative plus topic measure counts negative overall text labels that co-occur with a topic. Mixed reviews can criticize a different topic, so this measure cannot establish topic-specific complaint counts.

## Data and code

- DATA/raw contains the collected CSV.
- DATA/processed contains rating-labelled, text-labelled and themed CSVs.
- scripts contains collection, labelling, tagging, audit, dashboard and report builders.
- analysis contains summaries, review samples and audit outputs.
- dashboard contains the generated offline page and its editable template.

Rating labels use 4–5 stars for positive, 3 for neutral and 1–2 for negative. The text model labelled 9,365 reviews identified as English, Hindi or Hinglish. The remaining 3,300 have no text sentiment label. Language detection and topic tagging use heuristics that can miss context.

For reproducibility details, see [technical notes](analysis/REPRODUCIBILITY.md).

## Review quality

The 150 earlier annotations were guided practice. A separate 60-review AI-assisted development review informed the keyword rules. Its [theme metrics](analysis/theme_audit_ai_metrics.csv) and [sentiment comparison](analysis/sentiment_ai_diagnostic.csv) are diagnostic results from the development sample. They do not establish independent human accuracy.

For a future independent check, [human_holdout_sample.csv](analysis/human_holdout_sample.csv) contains 60 reviews excluded from the earlier samples. Have a reviewer fill the manual columns before opening the key. See [the audit guide](analysis/THEME_TAGGING.md) for commands and limitations.
