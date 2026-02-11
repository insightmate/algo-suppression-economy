"""
App Store Review Scraper
========================
Usage:
    python scrape_reviews.py
    python scrape_reviews.py --reviews 1000 --country gb --output uk_reviews.csv
    python scrape_reviews.py --apps "Claude:6473753684,ChatGPT:6448311069"
"""

import argparse
import pandas as pd
from app_store_web_scraper import AppStoreEntry

# ──────────────────────────────────────────────────────────────
# CONFIGURATION — edit these defaults or override via CLI flags
# ──────────────────────────────────────────────────────────────

DEFAULT_APPS = {
    # "App Name": app_id  (from the App Store URL)
    "Claude by Anthropic": 6473753684,
    "ChatGPT": 6448311069,
    "Google Gemini": 6477489729,
    "Perplexity AI": 1668000334,
    "Grok": 6670324846,
    "Manus AI": 6740909540,
}

DEFAULT_REVIEWS_PER_APP = 500
DEFAULT_COUNTRY = "us"
DEFAULT_OUTPUT = "app_store_reviews.csv"


def parse_apps_string(apps_str):
    """Parse 'Name1:id1,Name2:id2' into a dict."""
    apps = {}
    for entry in apps_str.split(","):
        name, app_id = entry.rsplit(":", 1)
        apps[name.strip()] = int(app_id.strip())
    return apps


def scrape_reviews(apps, reviews_per_app, country, output_file):
    all_reviews = []

    for app_name, app_id in apps.items():
        print(f"\n{'='*60}")
        print(f"Scraping: {app_name} (ID: {app_id}, country: {country})")
        print(f"{'='*60}")

        try:
            app = AppStoreEntry(app_id=app_id, country=country)
            count = 0

            for review in app.reviews(limit=reviews_per_app):
                all_reviews.append({
                    "app_name": app_name,
                    "app_id": app_id,
                    "country": country,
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

            print(f"  Done — {count} reviews collected")

        except Exception as e:
            print(f"  ERROR: {e}")

    print(f"\n{'='*60}")
    print(f"Total reviews: {len(all_reviews)}")

    if all_reviews:
        df = pd.DataFrame(all_reviews)
        print(df.groupby("app_name").size())
        df.to_csv(output_file, index=False)
        print(f"\nSaved to {output_file}")
    else:
        print("No reviews collected — nothing to save.")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Scrape App Store reviews")
    parser.add_argument(
        "--apps",
        type=str,
        default=None,
        help='Apps to scrape as "Name1:id1,Name2:id2". '
             "Defaults to the 6 AI apps defined in the script.",
    )
    parser.add_argument(
        "--reviews",
        type=int,
        default=DEFAULT_REVIEWS_PER_APP,
        help=f"Number of reviews per app (default: {DEFAULT_REVIEWS_PER_APP})",
    )
    parser.add_argument(
        "--country",
        type=str,
        default=DEFAULT_COUNTRY,
        help=f'App Store country code (default: "{DEFAULT_COUNTRY}")',
    )
    parser.add_argument(
        "--output",
        type=str,
        default=DEFAULT_OUTPUT,
        help=f'Output CSV filename (default: "{DEFAULT_OUTPUT}")',
    )

    args = parser.parse_args()
    apps = parse_apps_string(args.apps) if args.apps else DEFAULT_APPS

    scrape_reviews(apps, args.reviews, args.country, args.output)
