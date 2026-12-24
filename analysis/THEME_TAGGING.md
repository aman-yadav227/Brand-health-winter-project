# Theme tagging and audit

The tagging script applies English and selected Hindi/Hinglish keyword rules to every review. A review can match several topics. A no-match result can mean a general opinion, another language or a missed topic.

## Reading the summaries

- Brand text percentages use only reviews with a text sentiment label.
- Theme percentages use all reviews for each platform in the selected period. Topics can overlap.
- Negative plus topic means a negative overall text label and a topic mention in the same review. It cannot establish which topic the reviewer criticized.

## Review samples

The 150 entries in validation_sample.csv were guided practice. The 60 entries in theme_audit_ai_review.csv were reviewed with AI assistance and used to refine the rules. The development metrics and sentiment comparison therefore provide an in-sample diagnostic, and the annotations are not independent human labels.

The separate human_holdout_sample.csv excludes both earlier samples. It contains 20 randomly selected reviews per app. Fill manual_themes and manual_sentiment before opening human_holdout_key.csv. Use the codes in README.md for themes, separated by semicolons. Use general for no specific theme and unclear for text you cannot interpret. Sentiment can be positive, neutral, negative or unclear.

After independent annotation, run

~~~bash
python scripts/evaluate_theme_audit.py --sample analysis/human_holdout_sample.csv --key analysis/human_holdout_key.csv --output analysis/human_theme_metrics.csv
python scripts/evaluate_sentiment_audit.py --sample analysis/human_holdout_sample.csv --key analysis/human_holdout_key.csv --output analysis/human_sentiment_matrix.csv
~~~

Theme precision is the share of automatic matches that agree with the reviewer. Recall is the share of reviewer-labelled mentions found by the rules. Sentiment agreement is calculated on entries with both labels. This balanced sample is useful for checking errors. It does not represent the platform mix in the full dataset.
