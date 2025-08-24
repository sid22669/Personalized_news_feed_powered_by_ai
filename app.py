import streamlit as st
import pandas as pd
import requests

# --- Prompt Template ---
news_feed_prompt = """You are a news feed writer.
Your role is to extract the major information from the news content.
Provide the news based on how the user like it

### Crititcal rules:
- THe output should only contain the sections mentioned in the Output format and nothing else

## User preference:
{user_preference}

## News feed:
{title}
{news}

### Output format:
## Title:
[Title]
## Content:
[User preference content]
"""

# --- Config ---
MODEL_URL = "your/model/url"
CSV_PATH = "path/to/csv"

# --- Load Data ---
df = pd.read_csv(CSV_PATH)

# --- UI ---
st.title("📰 Personalized News Feed")

categories = df['category'].unique().tolist()
selected_category = st.selectbox(
    "👉 Choose a category to get started",
    categories,
    index=None,
    placeholder="-- Select a category --"
)

if selected_category:
    user_preference = st.text_input("How do you like your news? ")
    if user_preference:
        st.info(f"Fetching personalized news for **{selected_category}**...")

        # filter data safely
        curated_data = df.query("category == @selected_category")

        for _, data in curated_data.iterrows():
            payload = {
                "model": "",
                "messages": [
                    {
                        "role": "system",
                        "content": news_feed_prompt.format(
                            title=data['title'],
                            news=data['entire_news'],
                            user_preference=user_preference
                        )
                    }
                ]
            }

            with st.spinner(f"Summarizing: {data['title']}..."):
                res = requests.post(MODEL_URL, json=payload)

                try:
                    summary = res.json()['choices'][0]['message']['content']
                except Exception as e:
                    st.error(f"❌ Error parsing response: {e}")
                    st.json(res.json())
                    continue

            # --- Display each news in a card ---
            with st.container():
                summary = summary.replace("## Title:", "<strong>Title:</strong>")
                summary = summary.replace("## Content:", "<strong>Content:</strong>")
                st.markdown(
                    f"""
                    <div style="padding:15px; border-radius:12px; 
                                margin-bottom:15px; background-color:#f9f9f9;
                                box-shadow:0 2px 6px rgba(0,0,0,0.1);
                                color:#000000;">
                        <div style="margin-top:10px; white-space:pre-line;">
                            {summary}
                        </div>
                    </div>
                    """,
                    unsafe_allow_html=True
                )

