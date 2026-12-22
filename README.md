# OTT-Brand-health
made by- Aman Yadav 
# OTT Brand Health Project

## Platforms
- Focal brand: Netflix
- Competitors: JioHotstar and Amazon Prime Video

## Project question
How does Netflix compare with jio hotstar and Amazon Prime Video on brand health?

## Measures to explore
To be confirmed from the project brief and dataset.

## Dataset
The project contains 12,665 Google Play reviews from India dated November 1–30, 2026: Netflix (7,188), JioHotstar (2,997), and Amazon Prime Video (2,480). The raw reviews are in `DATA/raw/reviews_november_2026.csv`. Apple's public review feed did not return November reviews for these apps, so this analysis currently uses Google Play data only.

## Sentiment processing
`DATA/reviews_november_2026_labeled.csv` adds a rating-based sentiment label. `NOTEBOOK/label_text_sentiment.py` creates `DATA/reviews_november_2026_processed.csv` with language, text sentiment, and model confidence columns. Text sentiment was generated for 9,365 reviews identified as English, Hindi, or Hinglish; 3,300 reviews in other or uncertain languages are left without a text sentiment label. Model predictions are preliminary and should be checked on a sample before drawing conclusions.

To reproduce text sentiment processing on the project environment:

```bash
python3.12 -m venv .venv-sentiment
source .venv-sentiment/bin/activate
python -m pip install -r requirements-sentiment.txt
python NOTEBOOK/label_text_sentiment.py
```

## Project question

How do Google Play Store reviewers compare Netflix, JioHotstar, and Amazon Prime Video across key content, subscription, and app experience themes?

## Questions to explore in the reviews

1. **Content library:** What do reviewers say about the available shows and movies? Do they mention titles, episodes, or seasons they cannot find?

2. **Entertainment value:** What do reviewers say about how enjoyable or engaging the platform’s content is?

3. **Content variety:** Do reviewers think the platform offers enough variety in genres, languages, and types of content, including anime?

4. **Subscription value:** Do reviewers feel the features and benefits included in their subscription plan meet their needs?

5. **User interface:** What do reviewers say about how easy or difficult it is to use the app?

6. **Device compatibility:** Do reviewers report problems using the app on their devices or switching between devices?

7. **Account management:** What do reviewers say about signing in, managing profiles, changing plans, or handling their account?

8. **App stability:** Do reviewers report crashes, errors, slow loading, or playback interruptions?

9. **Value for money:** Do reviewers feel the subscription price is worth paying for the content and service they receive?

10. **Content discovery:** Can reviewers easily search for and discover shows or movies they want to watch?

## Scope note

This project analyzes opinions expressed in Play Store reviews. Reviews can show app and customer experience themes, but they do not directly measure every part of brand health, such as awareness among people who have not used the platform.
