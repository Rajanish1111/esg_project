import requests
import json
import os
from datetime import datetime, timedelta

# --- Configuration ---
NEWS_API_KEY = "02809c93bb2a4ee99617c09c7c4b6518" 
COMPANIES = [
    {"name": "Apple Inc.", "ticker": "AAPL"},
    {"name": "Microsoft Corp.", "ticker": "MSFT"},
    {"name": "Tesla Inc.", "ticker": "TSLA"},
    {"name": "Johnson & Johnson", "ticker": "JNJ"},
    {"name": "General Electric", "ticker": "GE"},
    {"name": "Starbucks Corp.", "ticker": "SBUX"},
]
OUTPUT_DIR = "raw_news_data"
os.makedirs(OUTPUT_DIR, exist_ok=True)

# --- Function to fetch news ---
def fetch_company_news(company_name, api_key, days_back=7):
    print(f"Fetching news for {company_name}...")
    
    # Calculate date range for recent news
    to_date = datetime.now()
    from_date = to_date - timedelta(days=days_back)
    
    url = f"https://newsapi.org/v2/everything?q={company_name}&from={from_date.strftime('%Y-%m-%dT%H:%M:%S')}&to={to_date.strftime('%Y-%m-%dT%H:%M:%S')}&sortBy=relevancy&language=en&apiKey={api_key}"
    
    try:
        response = requests.get(url)
        response.raise_for_status() # Raise HTTPError for bad responses (4xx or 5xx)
        articles = response.json().get('articles', [])
        print(f"Found {len(articles)} articles for {company_name}")
        return articles
    except requests.exceptions.RequestException as e:
        print(f"Error fetching news for {company_name}: {e}")
        return []

# --- Main execution ---
if __name__ == "__main__":
    all_company_news = {}
    for company in COMPANIES:
        news_articles = fetch_company_news(company["name"], NEWS_API_KEY)
        if news_articles:
            # Store articles in a dictionary keyed by company ticker
            all_company_news[company["ticker"]] = news_articles
            
            # Save to a JSON file for local persistence
            filename = os.path.join(OUTPUT_DIR, f"{company['ticker']}_news_{datetime.now().strftime('%Y%m%d')}.json")
            with open(filename, 'w', encoding='utf-8') as f:
                json.dump(news_articles, f, ensure_ascii=False, indent=4)
            print(f"Saved news for {company['ticker']} to {filename}")
        else:
            print(f"No news found or error for {company['ticker']}")

    print("\n--- All news fetched and saved locally ---")
    # You can now process 'all_company_news' dictionary or read from the saved files