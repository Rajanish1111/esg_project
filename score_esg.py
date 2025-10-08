import json
import os
import spacy

# Load spaCy model for advanced text processing (e.g., identifying named entities later)
# We use the small model for efficiency.
nlp = spacy.load("en_core_web_sm")

# --- Configuration ---
PROCESSED_DATA_DIR = "processed_esg_data"
ESG_SCORED_DATA_DIR = "esg_scored_data" # New directory for ESG-scored data
os.makedirs(ESG_SCORED_DATA_DIR, exist_ok=True)

# Define ESG Keywords (This is a simplified example, can be greatly expanded)
# Each category has a list of keywords. We'll look for these in the cleaned text.
ESG_KEYWORDS = {
    "environmental": [
        "carbon emission", "climate change", "renewable energy", "sustainability", 
        "pollution", "waste management", "water usage", "deforestation", 
        "environmental impact", "greenhouse gas", "eco-friendly"
    ],
    "social": [
        "labor practice", "human rights", "diversity", "inclusion", 
        "employee welfare", "community engagement", "customer privacy", 
        "product safety", "supply chain ethics", "fair wage", "gender equality"
    ],
    "governance": [
        "executive compensation", "board diversity", "shareholder right", 
        "corporate ethics", "bribery", "corruption", "auditing", 
        "whistleblower", "transparency", "governance structure"
    ]
}

# --- Helper Function for Keyword Matching ---
def identify_esg_themes(text, keywords_dict):
    found_themes = {theme: False for theme in keywords_dict.keys()}
    theme_sentiment = {theme: {"positive_count": 0, "negative_count": 0, "neutral_count": 0} for theme in keywords_dict.keys()}
    
    # Use spaCy for better tokenization and matching, or simple string matching
    doc = nlp(text)
    
    for theme, keywords in keywords_dict.items():
        for keyword in keywords:
            if keyword in text: # Simple string matching
                found_themes[theme] = True
                break # Found one keyword, theme is identified for this article
    
    return found_themes

# --- Main Processing Logic ---
if __name__ == "__main__":
    for filename in os.listdir(PROCESSED_DATA_DIR):
        if filename.startswith("processed_") and filename.endswith(".json"):
            filepath = os.path.join(PROCESSED_DATA_DIR, filename)
            print(f"Applying ESG keyword analysis to {filename}...")
            
            with open(filepath, 'r', encoding='utf-8') as f:
                articles = json.load(f)
            
            esg_scored_articles = []
            for article in articles:
                cleaned_text = article.get("cleaned_text", "")
                sentiment_polarity = article.get("sentiment_polarity", 0.0)
                
                # Identify ESG themes
                esg_themes = identify_esg_themes(cleaned_text, ESG_KEYWORDS)
                
                # Combine original processed data with new ESG themes and sentiment for those themes
                article["esg_themes_identified"] = esg_themes
                
                # Example: If 'environmental' theme is identified and sentiment is negative
                # This is where we can start building more complex scoring
                if esg_themes.get("environmental") and sentiment_polarity < -0.2: # Threshold for 'negative'
                    article["environmental_sentiment_flag"] = "negative_event"
                elif esg_themes.get("environmental") and sentiment_polarity > 0.2:
                    article["environmental_sentiment_flag"] = "positive_event"
                else:
                    article["environmental_sentiment_flag"] = "neutral_or_no_event"

                # Repeat for Social and Governance themes
                if esg_themes.get("social") and sentiment_polarity < -0.2:
                    article["social_sentiment_flag"] = "negative_event"
                elif esg_themes.get("social") and sentiment_polarity > 0.2:
                    article["social_sentiment_flag"] = "positive_event"
                else:
                    article["social_sentiment_flag"] = "neutral_or_no_event"

                if esg_themes.get("governance") and sentiment_polarity < -0.2:
                    article["governance_sentiment_flag"] = "negative_event"
                elif esg_themes.get("governance") and sentiment_polarity > 0.2:
                    article["governance_sentiment_flag"] = "positive_event"
                else:
                    article["governance_sentiment_flag"] = "neutral_or_no_event"

                esg_scored_articles.append(article)
            
            # Save the ESG-scored data to a new JSON file
            output_filename = filename.replace("processed_", "esg_scored_")
            output_filepath = os.path.join(ESG_SCORED_DATA_DIR, output_filename)
            with open(output_filepath, 'w', encoding='utf-8') as f:
                json.dump(esg_scored_articles, f, ensure_ascii=False, indent=4)
            print(f"Saved ESG-scored data to {output_filename}")
            
    print("\n--- All processed news data has been analyzed for ESG themes ---")