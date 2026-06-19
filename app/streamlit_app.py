import os
import sys

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
sys.path.insert(0, ROOT)

from app.recommender import Recommender
import pandas as pd
import streamlit as st
import os
import sys
from geopy.distance import geodesic


# =====================
# Load Data
# =====================


@st.cache_data
def load_data():
    users = pd.read_csv("data/users.csv")
    events = pd.read_csv("data/events.csv")
    interactions = pd.read_csv("data/interactions.csv")

    users.columns = users.columns.str.strip()
    events.columns = events.columns.str.strip()

    if "event_id" in events.columns:
        events["event_id"] = events["event_id"].astype(int)

    return users, events, interactions


# =====================
# Load Model
# =====================
@st.cache_resource
def load_recommender():
    return Recommender()


users, events, interactions = load_data()
recommender = load_recommender()

# =====================
# Popularity Layer
# =====================
event_popularity = interactions.groupby("event_id").size().to_dict()

# =====================
# UI
# =====================
st.title(" Masar: An AI Recommendation Agent for hobbies/Event")

user_id = st.selectbox(
    "Select User",
    users["user_id"].tolist()
)

k = st.slider(
    "Top-K Recommendations",
    min_value=1,
    max_value=20,
    value=10
)

# =====================
# Selected User
# =====================
user = users[
    users["user_id"] == user_id
].iloc[0].to_dict()

st.subheader("Selected User")
st.json(user)

# =====================
# Recommendations
# =====================
results = recommender.recommend(
    user=user,
    events=events,
    k=k
)

st.subheader("Recommendations")

if len(results) == 0:
    st.warning("No recommendations returned.")
    st.stop()

# Display Results (UPDATED)
# =====================
for item in results:

    event_id = int(item["event_id"])
    score = float(item["score"])

    match = events[events["event_id"] == event_id]

    if match.empty:
        continue

    event = match.iloc[0]

    # =====================
    # Distance
    # =====================
    distance = geodesic(
        (user["lat"], user["lng"]),
        (event["lat"], event["lng"])
    ).km

    # =====================
    # Popularity
    # =====================
    popularity = event_popularity.get(event_id, 0)

    # =====================
    # UI Output
    # =====================
    st.markdown(f"""
### 🎯 {event['title']}

📍 City: {event['city']}  
🏷️ Category: {event['category']}  
📏 Distance: {distance:.1f} km  
⭐ Score: {score:.4f}  
🔥 Popularity: {popularity}
""")

    # =====================
    # Trending Badge
    # =====================
    if popularity > 50:
        st.success("🔥 Trending Event")
    elif popularity > 20:
        st.info("⭐ Popular Event")
    else:
        st.write("🆕 New / Low activity")

    # =====================
    # 🔥 Explainable AI (NEW)
    # =====================
    if "dominant_reason" in item:
        st.markdown(f"**🧠 Why this event?** → `{item['dominant_reason']}`")

    if "explanation" in item:
        st.write("📌 Explanation:")
        for e in item["explanation"]:
            st.write("-", e)

    # =====================
    # 🔥 Score Breakdown (NEW)
    # =====================
    if "score_breakdown" in item:
        with st.expander("📊 Score Breakdown"):
            st.json(item["score_breakdown"])

    st.divider()

# =====================
# Debug Section
# =====================
with st.expander("Debug Info"):

    st.write("Events Columns")
    st.write(events.columns.tolist())

    st.write("Top Results")
    st.json(results[:5])

    st.write("Events Sample")
    st.dataframe(events.head())
