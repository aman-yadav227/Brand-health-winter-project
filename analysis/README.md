# Review validation sample

`validation_sample.csv` contains 150 reviews, sampled at random from the text-labelled data, with 50 per app. The fixed seed is 42. This sample covers model-labelled reviews only and may contain few Hindi or Hinglish reviews.

## How to annotate

1. Open `validation_sample.csv` and read `review_text`.
2. Fill `manual_sentiment` with `positive`, `neutral`, `negative`, or `unclear`, based on the words in the review. Use `notes` for mixed opinions or uncertainty.
3. Fill `manual_themes` with one or more codes from the table below, separated by `;`. Use `general` for a clear opinion without a specific theme and `unclear` for irrelevant or unintelligible text.
4. After annotating, compare the entries with `validation_key.csv` using `sample_id`. The key contains the model prediction and keyword suggestions. Suggestions can miss context and should be reviewed by a person.

| Code | Use when the review mentions |
| --- | --- |
| `content_library` | Available titles, genres, seasons, or variety |
| `entertainment` | Enjoyment, engagement, or boredom |
| `subscription_value` | Price, plans, payments, or value for money |
| `ads` | Advertisements or interruptions from ads |
| `usability_discovery` | Navigation, search, recommendations, or interface |
| `device_compatibility` | Devices, casting, or compatibility |
| `account_management` | Login, account, password, or profiles |
| `stability_playback` | Crashes, errors, loading, buffering, or playback |
| `general` | A clear opinion with no specific theme |
| `unclear` | Meaning is unclear or the review is irrelevant |

A review can have multiple themes. For example, a complaint about ads after paying for a plan can use `ads;subscription_value`.

To regenerate the files, run `python scripts/create_validation_sample.py`. Existing files are protected from replacement. The `--force` option replaces them and erases any manual entries.
