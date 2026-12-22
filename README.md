# OTT Brand Health

A review-based comparison of Netflix, JioHotstar, and Amazon Prime Video. This project uses public Google Play reviews to explore what people say about each app and its service.

## Project question

How do Google Play reviewers in India compare Netflix, JioHotstar, and Amazon Prime Video on content and app experience?

## Current scope

- **Apps:** Netflix, JioHotstar, Amazon Prime Video
- **Store:** Google Play only
- **Country:** India
- **Review dates:** November 1–30, 2026
- **Dataset:** 12,665 reviews: Netflix 7,188; JioHotstar 2,997; Amazon Prime Video 2,480

Apple's public review feed did not return reviews from this period, so App Store data is not included. Reviews reflect people who chose to post; they do not measure brand awareness among non-users.

## Project structure

```text
DATA/
├── raw/
│   └── reviews_november_2026.csv
└── processed/
    ├── reviews_november_2026_labeled.csv
    └── reviews_november_2026_processed.csv
scripts/
├── collect_reviews.py
├── label_rating_sentiment.py
├── label_text_sentiment.py
└── preview_sentiment_sample.py
requirements.txt
README.md
```

## What the data files contain

- **Raw CSV:** collected review fields, including app, store, country, date, rating, review text, and app version.
- **Rating-labelled CSV:** raw fields plus `rating_sentiment`, assigned from stars: 4–5 positive, 3 neutral, 1–2 negative.
- **Processed CSV:** rating-labelled data plus `text_language`, `text_sentiment`, and `text_sentiment_score`.

The text model labelled 9,365 English, Hindi, and Hinglish reviews (9,039 English, 285 Hinglish, and 41 Hindi). The remaining 3,300 reviews were classified as other or uncertain language and have blank text sentiment. These model predictions are preliminary: review a sample before treating them as confirmed findings.

## Run the pipeline

The sentiment model setup below is for the project's Intel Mac environment with Python 3.12. From the project folder, run:

```bash
python3.12 -m venv .venv-sentiment
source .venv-sentiment/bin/activate
python -m pip install -r requirements.txt
python scripts/label_rating_sentiment.py
python scripts/label_text_sentiment.py
```

The text script saves checkpoints in `DATA/processed/reviews_november_2026_processed.csv` as it works, and can reuse completed labels after an interruption. The model files are cached under `.cache/` and are not part of GitHub.

To preview a small sample of model predictions, run `python scripts/preview_sentiment_sample.py`. To collect the November review data again, run `python scripts/collect_reviews.py`; this refreshes the raw CSV from the available store feeds.

## Themes to examine

- Content library, variety, and discovery
- Entertainment and viewing experience
- Subscription and value for money
- Ease of use and navigation
- Device compatibility and account management
- App stability, loading, and playback

## Next analysis steps

1. Manually review a sample of text sentiment labels, especially Hindi and Hinglish.
2. Group review text into the themes above.
3. Compare themes and sentiment across the three apps.
4. Present the findings with charts and clear limitations.
