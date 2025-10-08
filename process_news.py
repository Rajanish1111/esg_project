import json
import os
import re
from textblob import TextBlob
from nltk.corpus import stopwords
from nltk.tokenize import word_tokenize

# --- Configuration ---
RAW_DATA_DIR = "raw_news_data"
PROCESSED_DATA_DIR = "processed_esg_data" # New directory for processed data
os.makedirs(PROCESSED_DATA_DIR, exist_ok=True)

# List of common stop words (can be extended)
stop_words = set(stopwords.words('english'))

# --- Helper Functions ---
def clean_text(text):
    if not isinstance(text, str): # Handle cases where text might not be a string
        return ""
    # Remove HTML tags
    text = re.sub(r'<.*?>', '', text)
    # Remove special characters and numbers, keeping only letters and spaces
    text = re.sub(r'[^a-zA-Z\s]', '', text)
    # Convert to lowercase
    text = text.lower()
    # Remove extra spaces
    text = re.sub(r'\s+', ' ', text).strip()
    
    # Tokenize and remove stop words (optional for sentiment, but good for general cleaning)
    words = word_tokenize(text)
    words = [word for word in words if word not in stop_words]
    
    return " ".join(words)

def analyze_sentiment(text):
    analysis = TextBlob(text)
    # Return polarity score (-1 to 1)
    return analysis.sentiment.polarity

# --- Main Processing Logic ---
if __name__ == "__main__":
    for filename in os.listdir(RAW_DATA_DIR):
        if filename.endswith(".json"):
            filepath = os.path.join(RAW_DATA_DIR, filename)
            print(f"Processing {filename}...")
            
            with open(filepath, 'r', encoding='utf-8') as f:
                articles = json.load(f)
            
            processed_articles = []
            for article in articles:
                # Combine title and description/content for analysis
                # Prioritize 'content' if available and sufficiently long, otherwise use 'description'
                full_text = ""
                if article.get('content') and len(article['content']) > 50: # Check for content and minimum length
                    full_text = article['title'] + ". " + article['content']
                elif article.get('description'):
                    full_text = article['title'] + ". " + article['description']
                else: # Fallback to just title if neither description nor content is robust
                    full_text = article['title']
                
                cleaned_full_text = clean_text(full_text)
                sentiment_score = analyze_sentiment(cleaned_full_text)
                
                # Store original article along with new processed data
                processed_article = {
                    "source": article.get('source', {}).get('name'),
                    "author": article.get('author'),
                    "title": article.get('title'),
                    "description": article.get('description'),
                    "url": article.get('url'),
                    "publishedAt": article.get('publishedAt'),
                    "cleaned_text": cleaned_full_text,
                    "sentiment_polarity": sentiment_score
                }
                processed_articles.append(processed_article)
            
            # Save the processed data to a new JSON file
            output_filename = f"processed_{filename}"
            output_filepath = os.path.join(PROCESSED_DATA_DIR, output_filename)
            with open(output_filepath, 'w', encoding='utf-8') as f:
                json.dump(processed_articles, f, ensure_ascii=False, indent=4)
            print(f"Saved processed data to {output_filename}")
            
    print("\n--- All raw news data processed with NLP ---")