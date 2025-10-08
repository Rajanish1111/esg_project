import streamlit as st
import json
import os
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go

# --- Configuration ---
COMPANY_ESG_PROFILES_DIR = "company_esg_profiles"
ESG_THEMES = ["environmental", "social", "governance"]

# --- Helper Function to load all company profiles ---
@st.cache_data
def load_company_profiles():
    all_profiles = {}
    for filename in os.listdir(COMPANY_ESG_PROFILES_DIR):
        if filename.endswith("_esg_profile.json"):
            filepath = os.path.join(COMPANY_ESG_PROFILES_DIR, filename)
            with open(filepath, 'r', encoding='utf-8') as f:
                profile = json.load(f)
                all_profiles[profile["ticker"]] = profile
    return all_profiles

# --- Helper Function to calculate personalized scores ---
def calculate_personalized_score(company_profile, user_preferences):
    personalized_score = 0.0
    for theme, weight in user_preferences.items():
        if theme in company_profile["esg_breakdown"]:
            personalized_score += (weight * company_profile["esg_breakdown"][theme]["thematic_score"])
    return personalized_score

# --- Streamlit App Layout ---
st.set_page_config(
    page_title="ESG Investing Platform",
    page_icon="🌱",
    layout="wide",
    initial_sidebar_state="expanded"
)

# --- Custom CSS for a more professional look, animation, and hiding deploy button ---
st.markdown("""
<style>
/* Animation for the title */
@keyframes fadeInSlide {
    0% { opacity: 0; transform: translateY(-20px); }
    100% { opacity: 1; transform: translateY(0); }
}

@keyframes pulseGreen {
    0% { transform: scale(1); }
    50% { transform: scale(1.05); color: #66BB6A; } /* Lighter green */
    100% { transform: scale(1); }
}

.main-header-animated {
    font-size: 2.5em !important; /* Slightly smaller to prevent cut-off */
    font-weight: bold;
    color: #388E3C; /* A slightly darker, professional green */
    text-align: center;
    margin-bottom: 20px;
    animation: fadeInSlide 1s ease-out forwards;
}

.main-header-animated .emoji-pulse {
    display: inline-block;
    animation: pulseGreen 2s infinite ease-in-out;
    margin-right: 10px; /* Space between emoji and text */
}

/* General Streamlit styles */
.stSlider > div > div > div:nth-child(2) {
    color: #4CAF50;
}
.stExpander {
    border: 1px solid rgba(0,0,0,0.1);
    border-radius: 5px;
    padding: 10px;
    margin-bottom: 10px;
}
.block-container {
    padding-top: 1rem;
    padding-bottom: 0rem;
    padding-left: 5rem;
    padding-right: 5rem;
}
/* Hide the Streamlit header (including the Deploy button) */
header { visibility: hidden; } 
/* Optionally, hide the "Made with Streamlit" footer */
footer { visibility: hidden; }

</style>
""", unsafe_allow_html=True)


# --- Animated Main Header ---
st.markdown('<p class="main-header-animated"><span class="emoji-pulse">🌱</span> AI-Powered ESG Investing Platform</p>', unsafe_allow_html=True)
st.markdown("### Your Gateway to Values-Aligned Investments")

# --- Introduction for new users ---
st.info("""
Welcome to our ESG Investing Platform! Here's how it works:
1.  **Define Your Values:** Use the sliders to tell us which Environmental, Social, and Governance (ESG) factors are most important to you.
2.  **Get Personalized Insights:** Our AI analyzes company news and data to score companies based on _your_ specific preferences.
3.  **Explore Recommendations:** View a ranked list of companies that best align with your values, along with detailed ESG breakdowns.
""")

st.sidebar.title("App Navigation")
page = st.sidebar.radio("Go to", ["Dashboard", "About & Methodology"])

if page == "Dashboard":
    st.header("1. Define Your Personal ESG Preferences")
    st.markdown("---")

    col1, col2, col3 = st.columns(3)

    with col1:
        env_weight = st.slider("Environmental (E) Importance", 0, 10, 7, help="Focus on climate, pollution, resource use.")
    with col2:
        soc_weight = st.slider("Social (S) Importance", 0, 10, 7, help="Focus on labor, human rights, community impact, diversity.")
    with col3:
        gov_weight = st.slider("Governance (G) Importance", 0, 10, 7, help="Focus on leadership, executive pay, audits, shareholder rights.")

    total_weight = env_weight + soc_weight + gov_weight
    user_preferences = {}
    if total_weight > 0:
        user_preferences = {
            "environmental": env_weight / total_weight,
            "social": soc_weight / total_weight,
            "governance": gov_weight / total_weight
        }
        
        st.subheader("Your ESG Preference Distribution")
        pref_df = pd.DataFrame(list(user_preferences.items()), columns=['ESG Factor', 'Weight'])
        fig_pie = px.pie(pref_df, values='Weight', names='ESG Factor', 
                         title='How Your Values Are Weighted', 
                         color_discrete_sequence=px.colors.qualitative.Pastel,
                         hole=0.3)
        st.plotly_chart(fig_pie, use_container_width=True)

    else:
        st.warning("Please set at least one ESG factor's importance above 0 to get recommendations.")
        st.stop()

    st.markdown("---")
    st.header("2. Personalized ESG Investment Recommendations")
    st.write("Below is a ranked list of companies based on how well they align with your chosen ESG preferences.")

    company_profiles = load_company_profiles()
    if not company_profiles:
        st.error("No company ESG profiles found. Please ensure 'company_esg_profiles' directory contains JSON files.")
    else:
        all_company_personalized_scores = []
        for ticker, profile in company_profiles.items():
            personalized_score = calculate_personalized_score(profile, user_preferences)
            all_company_personalized_scores.append({
                "Ticker": ticker,
                "Personalized ESG Score": personalized_score,
                "Base ESG Score": profile["final_esg_score"],
                "Environmental Score": profile["esg_breakdown"]["environmental"]["thematic_score"],
                "Social Score": profile["esg_breakdown"]["social"]["thematic_score"],
                "Governance Score": profile["esg_breakdown"]["governance"]["thematic_score"],
            })

        ranked_companies_df = pd.DataFrame(all_company_personalized_scores)
        if not ranked_companies_df.empty:
            ranked_companies_df = ranked_companies_df.sort_values(
                by="Personalized ESG Score", ascending=False
            ).reset_index(drop=True)
            
            st.dataframe(
                ranked_companies_df.style.format({
                    "Personalized ESG Score": "{:.4f}",
                    "Base ESG Score": "{:.4f}",
                    "Environmental Score": "{:.4f}",
                    "Social Score": "{:.4f}",
                    "Governance Score": "{:.4f}"
                }),
                width=1500,
                hide_index=True
            )

            st.markdown("---")
            st.header("3. Detailed Company ESG Insights")
            st.write("Expand a company's section below to see a detailed breakdown of its ESG performance.")

            for i, row in ranked_companies_df.iterrows():
                ticker = row["Ticker"]
                profile = company_profiles[ticker]
                
                with st.expander(f"**{i+1}. {ticker}** - Personalized Score: {row['Personalized ESG Score']}", expanded=False):
                    st.subheader(f"ESG Profile for {ticker}")
                    
                    st.metric(label="Overall Base ESG Score", value=f"{profile['final_esg_score']:.4f}")

                    st.markdown("##### Thematic Scores")
                    theme_scores_data = {
                        "Theme": ESG_THEMES,
                        "Score": [profile["esg_breakdown"][theme]["thematic_score"] for theme in ESG_THEMES]
                    }
                    theme_scores_df = pd.DataFrame(theme_scores_data)
                    fig_bar = px.bar(theme_scores_df, x='Theme', y='Score', 
                                     title=f'ESG Thematic Scores for {ticker}',
                                     color='Theme',
                                     color_discrete_sequence=px.colors.qualitative.Pastel)
                    st.plotly_chart(fig_bar, use_container_width=True)

                    st.markdown("##### Event Breakdown")
                    for theme in ESG_THEMES:
                        st.write(f"**{theme.capitalize()} Events:**")
                        theme_events = profile["esg_breakdown"][theme]
                        col_e1, col_e2, col_e3 = st.columns(3)
                        col_e1.metric("Positive", theme_events["positive_events"])
                        col_e2.metric("Negative", theme_events["negative_events"])
                        col_e3.metric("Neutral", theme_events["neutral_events"])
                        st.write(f"Average sentiment for identified {theme} events: {theme_events['average_sentiment_for_events']:.4f}")
                        st.markdown("---")
                    
                    st.markdown("##### Raw Profile Data")
                    st.json(profile)
        else:
            st.write("No companies found in profiles.")

elif page == "About & Methodology":
    st.header("About Our ESG Platform & Methodology")
    st.markdown("""
    This platform provides personalized ESG (Environmental, Social, Governance) investment insights by leveraging cutting-edge AI and NLP techniques on real-time news data.

    ### Our Approach:
    1.  **Data Collection:** We continuously gather news articles from various financial and general news sources related to publicly traded companies.
    2.  **Natural Language Processing (NLP):**
        *   **Text Cleaning:** Raw article text is cleaned to remove noise and prepare it for analysis.
        *   **Sentiment Analysis:** We determine the overall sentiment (positive, neutral, negative) of each article.
        *   **ESG Theme Identification:** Using a comprehensive dictionary of keywords, we identify if an article discusses Environmental, Social, or Governance issues.
    3.  **Thematic Scoring:** For each company, we aggregate the sentiment and frequency of positive/negative ESG events within each E, S, and G category to create a `thematic_score`.
    4.  **Hyper-Personalization:** You, the user, define the importance of E, S, and G factors. Our platform then calculates a *personalized ESG score* for each company, weighting its thematic scores according to your unique values.
    5.  **Recommendations:** Companies are ranked based on these personalized scores, helping you discover investments that truly align with your ethical and financial goals.

    ### Why Personalization Matters:
    Traditional ESG ratings are often static and may not reflect what *you* care about most. Our hyper-personalization allows you to prioritize aspects like climate change mitigation, fair labor practices, or transparent governance, giving you a truly values-aligned investment view.

    ### Future Enhancements:
    We are continuously working to integrate more data sources (e.g., official sustainability reports, financial data), deploy more advanced AI models (e.g., transformer-based NLP), and incorporate advanced portfolio optimization techniques.
    """)

# Footer (optional)
st.markdown("---")
st.markdown("Built with ❤️ and AI for a more sustainable future.")