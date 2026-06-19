import streamlit as st
import pandas as pd
import os
import sys

ROOT = os.path.abspath(
    os.path.join(os.path.dirname(__file__), "../..")
)

sys.path.insert(0, ROOT)

from app.recommender import Recommender
from geopy.distance import geodesic

st.title("🎯 Your Recommendations")

if "user" not in st.session_state:
    st.warning("Please create account first")
    st.stop()

user = st.session_state["user"]

users = pd.read_csv("data/users.csv")
events = pd.read_csv("data/events.csv")
interactions = pd.read_csv("data/interactions.csv")

recommender = Recommender()

event_popularity = interactions.groupby("event_id").size().to_dict()

results = recommender.recommend(user, events, k=10)

for item in results:

    event_id = item["event_id"]
    explanations = item.get("explanation", [])

    event = events[events["event_id"] == event_id].iloc[0]

    distance = geodesic(
        (user.get("lat", 24.7), user.get("lng", 46.7)),
        (event["lat"], event["lng"])
    ).km

    popularity = event_popularity.get(event_id, 0)

    col1, col2 = st.columns([3, 1])

    with col1:
        st.markdown(f"""
### 🎯 {event['title']}

📍 {event['city']}  
🏷️ {event['category']}  
📏 {distance:.1f} km  
🔥 Popularity: {popularity}
💡 Why this event?
""")

for e in explanations:
    st.write(f"- {e}")

    with col2:
        if st.button(f"Join {event_id}"):
            st.success("Registered 🎟️")

            if "interactions" not in st.session_state:
                st.session_state["interactions"] = []

            st.session_state["interactions"].append({
                "user": user["name"],
                "event_id": event_id,
                "action": "join"
            })
