# OTT Brand Health review analysis

## Scope and method

This report compares Netflix with JioHotstar and Amazon Prime Video using 12,665 Google Play reviews from the India storefront, dated 2026-11-01 to 2026-11-30.
The sample contains people who posted reviews. Storefront country does not establish reviewer residence. Results describe review signals and cannot measure overall brand awareness or market share.

Ratings are summarized across all reviews. Text sentiment is a model prediction available for only part of the data. Topics are overlapping keyword matches, and each review can match multiple topics.

## Platform comparison

| Platform | Reviews | Average stars | Text labels | Positive text | Negative text |
| --- | ---: | ---: | ---: | ---: | ---: |
| Netflix | 7,188 | 4.18/5 | 5,201 | 69.22% | 21.53% |
| JioHotstar | 2,997 | 2.57/5 | 2,192 | 29.61% | 51.37% |
| Amazon Prime Video | 2,480 | 2.99/5 | 1,972 | 40.52% | 51.27% |

Text percentages use the number of text-labelled reviews for each platform. Reviews without a text label are excluded from these percentages.

## Topic mentions

Each cell shows the share of all reviews for that platform matching the topic. Topics overlap and percentages can sum to more than 100%.

| Topic | Netflix | JioHotstar | Amazon Prime Video |
| --- | ---: | ---: | ---: |
| Ads | 2.52% | 20.59% | 20.04% |
| Subscription and value | 7.42% | 15.45% | 22.18% |
| Content library | 10.70% | 6.47% | 12.30% |
| Stability and playback | 2.82% | 5.47% | 7.86% |
| Usability and discovery | 2.63% | 1.74% | 4.68% |
| Device compatibility | 0.36% | 0.30% | 0.85% |
| Account management | 2.06% | 1.23% | 2.22% |
| Entertainment | 7.54% | 10.54% | 2.82% |

## Findings

- **Netflix** has 4.18 average stars. Its most frequently matched topics are content library (769 reviews, 10.70%) and entertainment (542 reviews, 7.54%).
- **JioHotstar** has 2.57 average stars. Its most frequently matched topics are ads (617 reviews, 20.59%) and subscription and value (463 reviews, 15.45%).
- **Amazon Prime Video** has 2.99 average stars. Its most frequently matched topics are subscription and value (550 reviews, 22.18%) and ads (497 reviews, 20.04%).

## Suggested follow-up

- **Netflix** should review examples about subscription value and account access, then verify recurring pain points before prioritizing changes.
- **JioHotstar** should investigate ad frequency and playback reliability in the matching reviews, including whether the complaints occur during live viewing.
- **Amazon Prime Video** should review comments on paid access, ads and rental restrictions to understand which experiences drive dissatisfaction.
- Compare the same dates and use rates alongside counts. Confirm the subject of each complaint with a human review before making product decisions.

## Quality and limitations

The pipeline integrity checks passed for 12,665 reviews. See [data_quality.json](data_quality.json) for the checks.
An AI-assisted development review was compared with model sentiment on 45 labelled entries, with 38 matching labels. This is an in-sample diagnostic and the reviewer is not an independent human annotator.
The same development sample informed the keyword rules, so its theme metrics cannot establish general accuracy. A separate blind human holdout is available in [human_holdout_sample.csv](human_holdout_sample.csv).
A negative overall review can mention a theme positively. The dashboard's negative plus topic measure is a co-occurrence signal, and cannot establish theme-specific complaint counts. Keyword rules can miss languages and context or match unrelated text.
The sample covers one storefront and one month. App Store reviews were unavailable for the selected period in the attempted feed. Review volume and selection differ across apps.

## Explore

Open [the interactive dashboard](../dashboard/index.html) to change dates, platforms, topics, measure and chart type.
