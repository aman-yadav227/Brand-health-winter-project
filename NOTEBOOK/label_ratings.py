import csv

input_file = "DATA/raw/reviews_november_2026.csv"
output_file = "DATA/reviews_november_2026_labeled.csv"

with open(input_file, encoding="utf-8-sig") as source:
    reader = csv.DictReader(source)
    columns = reader.fieldnames + ["rating_sentiment"]

    with open(output_file, "w", newline="", encoding="utf-8-sig") as destination:
        writer = csv.DictWriter(destination, fieldnames=columns)
        writer.writeheader()

        count = 0

        for row in reader:
            rating = int(row["rating"])

            if rating >= 4:
                sentiment = "positive"
            elif rating == 3:
                sentiment = "neutral"
            else:
                sentiment = "negative"

            row["rating_sentiment"] = sentiment
            writer.writerow(row)
            count += 1

print("Reviews labelled:", count)
print("Saved to:", output_file)