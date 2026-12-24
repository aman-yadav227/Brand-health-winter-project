# Reproducibility notes

The existing processed data can be used without reinstalling the sentiment model. From the project folder, run

~~~bash
python3 scripts/tag_review_themes.py
python3 scripts/build_dashboard.py
python3 scripts/finalize_analysis.py
~~~

These commands regenerate the themed CSV, summaries, offline dashboard, quality checks and analysis report. The final report checks that the pipeline stages and dashboard totals agree.

To rebuild sentiment from the included raw data, the project used Python 3.12 on an Intel Mac

~~~bash
python3.12 -m venv .venv-sentiment
source .venv-sentiment/bin/activate
python -m pip install -r requirements.txt
python scripts/label_rating_sentiment.py
python scripts/label_text_sentiment.py
~~~

Then run the three working-output commands above. Model downloads and inference may take time. The environment and model cache are local and excluded from Git.

The collection script can refresh the raw CSV from available store feeds. Running it can change the dataset. Preserve a copy of the original data before collecting again.

The development audit and holdout files refer to the included dataset. If the source changes, create new audit samples and annotations before interpreting audit metrics.
