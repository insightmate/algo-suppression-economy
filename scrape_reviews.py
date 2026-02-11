import pandas as pd
from app_store_web_scraper import AppStoreEntry

# Define all apps to scrape
apps = {
    "Claude by Anthropic": 6473753684,
    "ChatGPT": 6448311069,
    "Google Gemini": 6477489729,
    "Perplexity AI": 1668000334,
    "Grok": 6670324846,
    "Manus AI": 6740909540,
}

REVIEWS_PER_APP = 500
all_reviews = []

for app_name, app_id in apps.items():
    print(f"\n{'='*60}")
    print(f"Scraping reviews for: {app_name} (ID: {app_id})")
    print(f"{'='*60}")

    try:
        app = AppStoreEntry(app_id=app_id, country="us")
        count = 0

        for review in app.reviews(limit=REVIEWS_PER_APP):
            all_reviews.append({
                "app_name": app_name,
                "app_id": app_id,
                "id": review.id,
                "rating": review.rating,
                "title": review.title,
                "review": review.content,
                "user": review.user_name,
                "date": review.date,
            })
            count += 1
            if count % 100 == 0:
                print(f"  Fetched {count} reviews...")

        print(f"  Total fetched for {app_name}: {count}")

    except Exception as e:
        print(f"  ERROR scraping {app_name}: {e}")

print(f"\n{'='*60}")
print(f"Total reviews across all apps: {len(all_reviews)}")

df = pd.DataFrame(all_reviews)
print(df.groupby("app_name").size())

output_file = "app_store_reviews.csv"
df.to_csv(output_file, index=False)
print(f"\nSaved to {output_file}")
