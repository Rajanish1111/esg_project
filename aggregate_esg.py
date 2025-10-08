import json
import os
from collections import defaultdict

# --- Configuration ---
ESG_SCORED_DATA_DIR = "esg_scored_data"
COMPANY_ESG_PROFILES_DIR = "company_esg_profiles" # New directory for aggregated profiles
os.makedirs(COMPANY_ESG_PROFILES_DIR, exist_ok=True)

# Define the ESG themes we are tracking
ESG_THEMES = ["environmental", "social", "governance"]

# --- Main Aggregation Logic ---
if __name__ == "__main__":
    company_data = defaultdict(lambda: {
        "total_articles": 0,
        "overall_sentiment_sum": 0.0,
        "esg_events": {theme: {"positive": 0, "negative": 0, "neutral": 0, "sentiment_sum": 0.0, "count": 0} for theme in ESG_THEMES},
        "esg_score_components": {theme: 0.0 for theme in ESG_THEMES}, # This will hold a calculated score per theme
        "last_updated": None
    })

    for filename in os.listdir(ESG_SCORED_DATA_DIR):
        if filename.startswith("esg_scored_") and filename.endswith(".json"):
            filepath = os.path.join(ESG_SCORED_DATA_DIR, filename)
            ticker = filename.split('_')[2] # Extract ticker like 'AAPL' from 'esg_scored_AAPL_news_...'
            print(f"Aggregating ESG data for {ticker} from {filename}...")
            
            with open(filepath, 'r', encoding='utf-8') as f:
                articles = json.load(f)
            
            # Update last_updated timestamp
            company_data[ticker]["last_updated"] = articles[0]['publishedAt'] if articles else None # Taking first article's date as proxy

            for article in articles:
                company_data[ticker]["total_articles"] += 1
                company_data[ticker]["overall_sentiment_sum"] += article.get("sentiment_polarity", 0.0)

                for theme in ESG_THEMES:
                    flag = article.get(f"{theme}_sentiment_flag")
                    if flag:
                        if "positive_event" in flag:
                            company_data[ticker]["esg_events"][theme]["positive"] += 1
                        elif "negative_event" in flag:
                            company_data[ticker]["esg_events"][theme]["negative"] += 1
                        elif "neutral_or_no_event" not in flag: # Count true neutrals if we have them
                            company_data[ticker]["esg_events"][theme]["neutral"] += 1 # This counts themes identified but not strongly positive/negative

                        # Aggregate sentiment for specific themes only when an event is identified
                        if "neutral_or_no_event" not in flag: # Only consider articles where a strong flag was set
                            company_data[ticker]["esg_events"][theme]["sentiment_sum"] += article.get("sentiment_polarity", 0.0)
                            company_data[ticker]["esg_events"][theme]["count"] += 1

    # Now, calculate company-level ESG scores
    final_company_profiles = {}
    for ticker, data in company_data.items():
        profile = {
            "ticker": ticker,
            "total_analyzed_articles": data["total_articles"],
            "average_overall_sentiment": data["overall_sentiment_sum"] / data["total_articles"] if data["total_articles"] > 0 else 0.0,
            "esg_breakdown": {},
            "final_esg_score": 0.0, # Placeholder, will be calculated below
            "last_updated": data["last_updated"]
        }

        total_esg_score_sum = 0.0
        for theme in ESG_THEMES:
            theme_data = data["esg_events"][theme]
            
            # Basic calculation: (pos - neg) / (pos + neg + neutral) for events
            total_theme_events = theme_data["positive"] + theme_data["negative"] + theme_data["neutral"]
            if total_theme_events > 0:
                theme_score_from_events = (theme_data["positive"] - theme_data["negative"]) / total_theme_events
            else:
                theme_score_from_events = 0.0

            # Average sentiment for identified events in that theme
            avg_theme_sentiment = theme_data["sentiment_sum"] / theme_data["count"] if theme_data["count"] > 0 else 0.0
            
            # Combine these into a single thematic score (this is a simplified approach, can be more complex)
            # For now, let's use a weighted average: 70% from event counts, 30% from average sentiment
            theme_final_score = (0.7 * theme_score_from_events) + (0.3 * avg_theme_sentiment)
            
            profile["esg_breakdown"][theme] = {
                "positive_events": theme_data["positive"],
                "negative_events": theme_data["negative"],
                "neutral_events": theme_data["neutral"],
                "average_sentiment_for_events": avg_theme_sentiment,
                "thematic_score": theme_final_score # Score for this specific theme
            }
            total_esg_score_sum += theme_final_score

        # Overall ESG score is a simple average of thematic scores (before personalization)
        profile["final_esg_score"] = total_esg_score_sum / len(ESG_THEMES) if ESG_THEMES else 0.0
        
        final_company_profiles[ticker] = profile
        
        # Save each company's profile to a separate JSON file
        output_filename = f"{ticker}_esg_profile.json"
        output_filepath = os.path.join(COMPANY_ESG_PROFILES_DIR, output_filename)
        with open(output_filepath, 'w', encoding='utf-8') as f:
            json.dump(profile, f, ensure_ascii=False, indent=4)
        print(f"Generated ESG profile for {ticker} and saved to {output_filename}")

    print("\n--- All company ESG profiles aggregated and saved ---")