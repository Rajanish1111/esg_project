import json
import os

# --- Configuration ---
COMPANY_ESG_PROFILES_DIR = "company_esg_profiles"

# --- Function to get user preferences ---
def get_user_esg_preferences():
    print("\n--- Define Your Personal ESG Investment Preferences ---")
    print("Please rate the importance of Environmental, Social, and Governance factors to you.")
    print("Enter a number from 0 (not important) to 10 (extremely important) for each factor.")

    while True:
        try:
            env_weight = float(input("Environmental (E) Importance [0-10]: "))
            soc_weight = float(input("Social (S) Importance [0-10]: "))
            gov_weight = float(input("Governance (G) Importance [0-10]: "))

            if not all(0 <= w <= 10 for w in [env_weight, soc_weight, gov_weight]):
                print("Error: Please enter values between 0 and 10.")
                continue

            total_weight = env_weight + soc_weight + gov_weight
            if total_weight == 0:
                print("Error: At least one ESG factor must have some importance. Please try again.")
                continue

            # Normalize weights to sum to 1
            normalized_preferences = {
                "environmental": env_weight / total_weight,
                "social": soc_weight / total_weight,
                "governance": gov_weight / total_weight
            }
            print("\nYour normalized ESG preferences:")
            for k, v in normalized_preferences.items():
                print(f"- {k.capitalize()}: {v:.2f}")
            return normalized_preferences

        except ValueError:
            print("Invalid input. Please enter numbers only.")
        except Exception as e:
            print(f"An unexpected error occurred: {e}")

# --- Main Personalization Logic ---
if __name__ == "__main__":
    user_preferences = get_user_esg_preferences()

    all_company_personalized_scores = []

    for filename in os.listdir(COMPANY_ESG_PROFILES_DIR):
        if filename.endswith("_esg_profile.json"):
            filepath = os.path.join(COMPANY_ESG_PROFILES_DIR, filename)
            
            with open(filepath, 'r', encoding='utf-8') as f:
                company_profile = json.load(f)
            
            ticker = company_profile["ticker"]
            personalized_score = 0.0
            
            # Calculate personalized score based on user preferences and company's thematic scores
            for theme, weight in user_preferences.items():
                if theme in company_profile["esg_breakdown"]:
                    # Multiply the user's weight for a theme by the company's calculated thematic score
                    personalized_score += (weight * company_profile["esg_breakdown"][theme]["thematic_score"])
            
            all_company_personalized_scores.append({
                "ticker": ticker,
                "personalized_esg_score": personalized_score,
                "original_esg_score": company_profile["final_esg_score"] # For comparison
            })
    
    # Sort companies by their personalized ESG score in descending order
    ranked_companies = sorted(all_company_personalized_scores, key=lambda x: x["personalized_esg_score"], reverse=True)

    print("\n--- Personalized ESG Investment Recommendations ---")
    if not ranked_companies:
        print("No company profiles found to rank.")
    else:
        for i, company in enumerate(ranked_companies):
            print(f"{i+1}. {company['ticker']}: Personalized ESG Score = {company['personalized_esg_score']:.4f} "
                  f"(Base ESG Score = {company['original_esg_score']:.4f})")
    
    print("\n--- Recommendation complete ---")