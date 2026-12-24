"""Tag review topics with transparent keyword rules and summarize by app."""

import csv
import re
import unicodedata
from collections import Counter, defaultdict
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SOURCE = ROOT / "DATA" / "processed" / "reviews_november_2026_processed.csv"
OUTPUT = ROOT / "DATA" / "processed" / "reviews_november_2026_themed.csv"
SUMMARY_DIR = ROOT / "analysis"
APPS = ("Netflix", "JioHotstar", "Amazon Prime Video")
SENTIMENTS = ("positive", "neutral", "negative")

# Topic mentions can overlap. English patterns use word boundaries to avoid
# matching fragments such as "ad" inside "add". Hindi terms match word roots.
THEME_PATTERNS = {
    "content_library": (
        r"\b(?:content|catalog(?:ue)?|library|selection|genres?|anime|k[ -]?dramas?)\b",
        r"\b(?:more|new|missing|fewer|lack(?:s|ing)?)\s+(?:\w+\s+){0,2}(?:movies?|films?|shows?|series|seasons?|episodes?)\b",
        r"\b(?:movies?|films?|shows?|series|seasons?|episodes?|titles?)\s+(?:\w+\s+){0,3}(?:missing|unavailable|not available|available|locked)\b",
        r"\b(?:hindi|tamil|telugu|english)\s+(?:audio|dub(?:bed|bing)?|subtitles?)\b",
        r"कंटेंट|कन्टेन्ट|फिल्म|फ़िल्म|सीरीज|सीरीज़|शो की|डबिंग|डब किए",
    ),
    "entertainment": (
        r"\b(?:entertainment|entertaining|enjoy(?:ed|ing|able)?|boring|bored|fun|binge(?:d|ing)?|engaging)\b",
        r"\b(?:love|loved|favorite|favourite)\s+(?:(?:this|the|that|a|an)\s+)?(?:movie|film|show|series|episode)\b",
        r"\b(?:movie|film|show|series|episode)\s+(?:is|was|were)\s+(?:so |really |very )?(?:good|great|amazing|wonderful|boring|funny|fun)\b",
        r"मज़ेदार|मजेदार|मनोरंज|आनंद|बोरिंग",
    ),
    "subscription_value": (
        r"\b(?:subscription(?:s)?|subscribe(?:d|r|rs|s)?|membership|prices?|pricing|costs?|expensive|cheap|fees?|paid|pay(?:ing|ment|ments)?|money|refund(?:s|ed)?|charges?|charged|rent(?:al|ing)?|purchas(?:e|ed|ing)|plans?)\b",
        r"महंग|महँग|मंहग|पैस[ेाो]|सब्सक्रिप्शन|सबस्क्रिप्शन|सदस्यता|भुगतान|कीमत|रिफंड|रिफ़ंड",
        r"\b(?:mehenga|mahanga|paise|paisa|paisa|subscription)\b",
    ),
    "ads": (
        r"\b(?:ad|ads|advert(?:s|isement|isements|ising)?|commercials?|adverts)\b",
        r"विज्ञापन|विग्यापन|ऐड्स|एड्स|ऐड आ|एड आ",
    ),
    "usability_discovery": (
        r"\b(?:interface|ui|navigation|navigate|settings?|menus?|search(?:ing)?|recommendations?|recommend(?:ed|ing)?|full[ -]?screen|volume slider|skip intro|skip intros|night mode)\b",
        r"\b(?:find|finding|locate)\s+(?:what|the|a|an|my|any|some)\b",
        r"इंटरफेस|इंटरफ़ेस|सर्च|खोज|सेटिंग|फुल स्क्रीन",
    ),
    "device_compatibility": (
        r"\b(?:compatib(?:le|ility)|incompatible|unsupported|chromecast|airplay|casting)\b",
        r"\bcast\s+(?:to|on|screen|the tv)\b",
        r"\b(?:add|link|connect|switch|register)\s+(?:\w+\s+){0,3}(?:devices?|tv|television)\b",
        r"\b(?:tv|television|phone|mobile|tablet|laptop|honor)\b.{0,55}\b(?:unsupported|incompatible|not supported|different colou?rs?|screen colou?r|no option)\b",
        r"\b(?:on|for)\s+(?:my |the |this )?(?:smart ?tv|android ?tv|tv)\b.{0,45}\b(?:no option|not available|not supported)\b",
        r"टीवी पर|डिवाइस सपोर्ट|कनेक्ट नहीं|कास्टिंग",
    ),
    "account_management": (
        r"\b(?:log[ -]?in|sign[ -]?in|log[ -]?out|accounts?|profiles?|passwords?|sign[ -]?up)\b",
        r"लॉगिन|लॉग इन|अकाउंट|खाता|पासवर्ड|प्रोफाइल|प्रोफ़ाइल",
    ),
    "stability_playback": (
        r"\b(?:crash(?:es|ed|ing)?|buffer(?:s|ed|ing)?|lag(?:s|ged|ging)?|freez(?:e|es|ing)|frozen|playback|loading|loads? slowly|not loading|network error|download errors?|corrupts? downloads?)\b",
        r"\b(?:app|video|screen|stream)\s+(?:keeps?\s+)?(?:clos(?:e|es|ing)|stopp?(?:ed|ing|s)?|won't|cannot|can't|not working|doesn't load|is black)\b",
        r"\b(?:download(?:s|ed|ing)?|offline)\b.{0,45}\b(?:error|fail(?:s|ed|ure)?|corrupt(?:ed|s)?|not work|won't play|network|data)\b",
        r"बफर|बफ़र|लैग|क्रैश|लोड नहीं|चलता ही नहीं|चल नहीं|डाउनलोड.{0,35}(?:नेटवर्क|डेटा|नहीं चलता|एरर)",
    ),
}
# Common phrasing and spelling found in app reviews.
THEME_PATTERNS["content_library"] += (
    r"\b(?:another|next|new|older|old)\s+(?:seasons?|shows?|series|movies?)\b",
    r"\b(?:bring back|continue|add|watch|love|like)\s+(?:some |the |this |more |nice |fav(?:ou?rite)? )?(?:shows?|series|movies?|films?)\b",
    r"\b(?:movies?|shows?|series)\s+(?:and|or)\s+(?:movies?|shows?|series)\b",
    r"\b(?:koi film|aur movies|naye movies|nayi movies|aur shows)\b",
)
THEME_PATTERNS["entertainment"] += (r"\b(?:reality show|screen time|binge[ -]?worthy|edge of my seat)\b",)
THEME_PATTERNS["subscription_value"] += (
    r"\b(?:auto[ -]?pay|free trial|for free|not free|subscri?p?tion|subscrip?tion|subscribed)\b",
    r"\b(?:monthly mangte|paise|paisa|mahange|mehngi)\b",
)
THEME_PATTERNS["ads"] += (
    r"\b(?:too many|too much|more|showing|watch|forced|unskippable)\s+adds\b",
    r"\badds\s+(?:every|playing|appear|increase|increases)\b",
)
THEME_PATTERNS["usability_discovery"] += (
    r"\b(?:ux|watchlist|filter|skip credits|automatically skip|customer support)\b",
)
THEME_PATTERNS["device_compatibility"] += (
    r"\b(?:samsung|honor|xiaomi|redmi|oneplus|iphone|pixel)\b.{0,45}\b(?:not working|unsupported|incompatible|screen colou?r|not supported)\b",
    r"\b(?:not working|unsupported|incompatible|not supported)\b.{0,35}\b(?:samsung|honor|xiaomi|redmi|oneplus|iphone|pixel)\b",
)
THEME_PATTERNS["stability_playback"] += (
    r"\b(?:not work(?:ing)?|doesn't work|isn't working|unable to (?:open|play|load|download)|won't (?:open|play|load)|keeps? (?:closing|pausing)|reinstall(?:ed|ing)?)\b",
    r"\b(?:blurry|blur image|low quality|picture quality|video quality|screen colou?r)\b",
    r"\b(?:not loaded|not opening|auto(?:matically)? clos(?:e|es|ing)|chal nahi|nahi chal|band ho)\b",
    r"डाउनलोड|नेटवर्क|वीडियो नहीं चल",
)
# Additional phrasing from the development audit.
THEME_PATTERNS["content_library"] += (
    r"\b(?:wide variety|choices|channels?|cricket matches?|wwe|sports content)\b",
    r"\b(?:cricket|matches?)\b.{0,35}\b(?:nahi|nahin|missing|available|dete)\b",
    r"\b(?:no|missing|without|not include|didn't include)\s+(?:\w+\s+){0,2}(?:seasons?|episodes?|matches?|shows?)\b",
    r"\b(?:new stuff|latest movies|older shows|kids? channel)\b",
    r"क्रिकेट|चैनल|नए शो|नई फिल्म",
)
THEME_PATTERNS["entertainment"] += (
    r"\b(?:great acting|feel[ -]?good movie|biased show|baised show|bigg? boss|bb20|screen time)\b",
    r"\b(?:wonderful|amazing|great|beautiful|excellent)\s+(?:\w+\s+){0,2}(?:movie|film|show|series)\b",
)
THEME_PATTERNS["subscription_value"] += (
    r"\b(?:overpriced|price(?:s)?|expensive|premium subscription|after paying|after payment)\b",
    r"प्रीमियम|महंगे|महँगे",
)
THEME_PATTERNS["ads"] += (
    r"\b(?:lots of|lot of|too many|too much|still|also)\s+adds?\b",
    r"\b(?:overpriced|paid|paying|payment)\b.{0,35}\badd\b",
)
THEME_PATTERNS["usability_discovery"] += (
    r"\b(?:algorithm|recommendations?|screenshots?|country code|cast information|sign[ -]?in options?)\b",
    r"\b(?:no|missing)\s+(?:option|button|way)\b",
)
THEME_PATTERNS["device_compatibility"] += (
    r"\b(?:on my phone|on my mobile)\b.{0,90}\b(?:smart tv|on (?:the |my )?tv)\b",
    r"\b(?:smart tv|on (?:the |my )?tv)\b.{0,70}\b(?:phone|mobile|not supported)\b",
)
THEME_PATTERNS["stability_playback"] += (
    r"\b(?:not downloading|cannot download|can't download|failed to download|something went wrong)\b",
    r"\b(?:movies?|videos?|episodes?)\b.{0,30}\b(?:not working|don't work|won't play)\b",
)
RULES = {theme: [re.compile(pattern, re.IGNORECASE) for pattern in patterns]
         for theme, patterns in THEME_PATTERNS.items()}


def tag_themes(text):
    normalized = unicodedata.normalize("NFKC", text or "").replace("’", "'")
    return [theme for theme, patterns in RULES.items() if any(pattern.search(normalized) for pattern in patterns)]


def percent(numerator, denominator):
    return f"{100 * numerator / denominator:.2f}" if denominator else ""


def write_csv(path, fields, rows):
    path.parent.mkdir(parents=True, exist_ok=True)
    temporary = path.with_suffix(".tmp")
    with temporary.open("w", encoding="utf-8-sig", newline="") as destination:
        writer = csv.DictWriter(destination, fieldnames=fields)
        writer.writeheader()
        writer.writerows(rows)
    temporary.replace(path)


def main():
    with SOURCE.open(encoding="utf-8-sig", newline="") as source:
        reader = csv.DictReader(source)
        fields = list(reader.fieldnames or [])
        rows = list(reader)
    for field in ("auto_themes", "theme_tag_status"):
        if field not in fields:
            fields.append(field)

    app_counts = defaultdict(Counter)
    theme_counts = defaultdict(Counter)
    for row in rows:
        app = row["app"]
        text = row.get("review_text", "") or ""
        themes = tag_themes(text) if text.strip() else []
        status = "matched" if themes else ("no_match" if text.strip() else "empty")
        row["auto_themes"] = ";".join(themes)
        row["theme_tag_status"] = status
        counts = app_counts[app]
        counts["total"] += 1
        counts[status] += 1
        try:
            rating = int(row.get("rating", ""))
            if 1 <= rating <= 5:
                counts["rating_count"] += 1
                counts["rating_sum"] += rating
        except (TypeError, ValueError):
            pass
        sentiment = row.get("text_sentiment", "")
        if sentiment in SENTIMENTS:
            counts["text_labelled"] += 1
            counts[sentiment] += 1
        for theme in themes:
            detail = theme_counts[(app, theme)]
            detail["mentions"] += 1
            if sentiment in SENTIMENTS:
                detail["text_labelled"] += 1
                detail[sentiment] += 1

    brand_rows = []
    for app in APPS:
        c = app_counts[app]
        brand_rows.append({
            "app": app, "reviews": c["total"], "average_stars": f'{c["rating_sum"] / c["rating_count"]:.2f}' if c["rating_count"] else "",
            "text_labelled_reviews": c["text_labelled"], "text_positive": c["positive"], "text_neutral": c["neutral"],
            "text_negative": c["negative"], "text_positive_pct": percent(c["positive"], c["text_labelled"]),
            "text_negative_pct": percent(c["negative"], c["text_labelled"]), "theme_matched": c["matched"],
            "theme_no_match": c["no_match"], "empty_text": c["empty"],
        })
    theme_rows = []
    for app in APPS:
        for theme in RULES:
            c = theme_counts[(app, theme)]
            theme_rows.append({
                "app": app, "theme": theme, "reviews_with_theme": c["mentions"],
                "pct_of_all_app_reviews": percent(c["mentions"], app_counts[app]["total"]),
                "text_labelled_with_theme": c["text_labelled"], "positive_text_with_theme": c["positive"],
                "neutral_text_with_theme": c["neutral"], "negative_text_with_theme": c["negative"],
                "negative_pct_of_labelled_theme_reviews": percent(c["negative"], c["text_labelled"]),
            })

    write_csv(OUTPUT, fields, rows)
    write_csv(SUMMARY_DIR / "brand_summary.csv", list(brand_rows[0]), brand_rows)
    write_csv(SUMMARY_DIR / "theme_summary.csv", list(theme_rows[0]), theme_rows)
    print(f"Tagged {len(rows)} reviews: {OUTPUT}")
    print(f"Summaries: {SUMMARY_DIR / 'brand_summary.csv'} and {SUMMARY_DIR / 'theme_summary.csv'}")
    for app in APPS:
        print(f'{app}: {app_counts[app]["matched"]} matched, {app_counts[app]["no_match"]} no match, {app_counts[app]["empty"]} empty')


if __name__ == "__main__":
    main()
