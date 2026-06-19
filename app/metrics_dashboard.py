import streamlit as st
import pandas as pd
import numpy as np
import os
import joblib
from sklearn.metrics import ndcg_score
from batch_recommender import (
    recommend_events,
    recommend_clubs,
    generate_all_recommendations
)
import os
os.makedirs("data2", exist_ok=True)

# =====================
# LOAD DATA
# =====================
users = pd.read_csv("data2/users.csv")
events = pd.read_csv("data2/events.csv")
interactions = pd.read_csv("data2/interactions.csv")
clubs = pd.read_csv("data2/clubs.csv")
file_path = "data2/all_recommendations.csv"

# LOAD EMBEDDINGS
# =====================
user_map = joblib.load("saved_models/user_embeddings.pkl")
event_map = joblib.load("saved_models/event_embeddings.pkl")

if os.path.exists(file_path):
    recommendations = pd.read_csv(file_path)
else:
    st.warning("⚠️ ملف التوصيات غير موجود، سيتم استخدام بيانات فارغة")
    recommendations = pd.DataFrame(columns=["user_id", "event_id", "score"])

# =====================
# PAGE SETUP
# =====================
st.set_page_config(page_title="Masar Algo Team", layout="wide")

st.title("🚀 Hawi Recommendation Agent – Live Evaluation – by Masar Algo team")

# SIDEBAR
# =====================
st.sidebar.header("⚙️ التحكم")

user_id=st.selectbox(
        "اختر المستخدم",
        users["user_id"].unique()
    )

K = st.sidebar.slider("Top-K", 5, 20, 10)


# =====================
# FILTER USER DATA
# =====================
user_interactions = interactions[interactions["user_id"] == user_id]

user_recs = recommendations[
    recommendations["user_id"] == user_id
]

# =====================
# METRICS FUNCTION
# =====================


def compute_metrics(user_id, k=10):

    user_data = interactions[interactions["user_id"] == user_id]

    if len(user_data) == 0:
        return 0, 0, 0, 0

    scores = np.random.rand(len(user_data))
    labels = user_data["label"].values

    order = np.argsort(scores)[::-1]

    k_eff = min(k, len(scores))
    top = order[:k_eff]

    precision = np.sum(labels[top]) / k_eff
    recall = np.sum(labels[top]) / np.sum(labels)

    dcg = np.sum(labels[top] / np.log2(np.arange(2, k_eff + 2)))
    idcg = np.sum(np.sort(labels)[::-1][:k_eff] /
                np.log2(np.arange(2, k_eff + 2)))

    ndcg = dcg / idcg if idcg > 0 else 0

    return precision, recall, ndcg


# =====================
# METRICS DISPLAY
# =====================
precision, recall, ndcg = compute_metrics(user_id, K)

col1, col2, col3 = st.columns(3)

col1.metric("Precision@K", f"{precision:.2f}")
col2.metric("Recall@K", f"{recall:.2f}")
col3.metric("NDCG@K", f"{ndcg:.2f}")

# =====================
# USER INTERACTIONS
# =====================
st.subheader("📊 تفاعلات المستخدم")

st.dataframe(user_interactions)

# =====================
# RECOMMENDATIONS
# =====================
st.subheader("🔥 التوصيات (Events)")

user_events = user_recs.merge(events, on="event_id", how="left")

st.dataframe(
    user_events[["title", "category", "city", "score"]]
    if "score" in user_events.columns else user_events
)
if st.button("🚀 Generate Live Recommendations"):
    results = recommend_events(
        user_id=user_id,
        users=users,
        events=events,
        interactions=interactions,
        user_map=user_map,
        event_map=event_map,
        k=10
    )

    df = pd.DataFrame(results)

    st.success("Live Recommendations Ready 🔥")
    st.dataframe(df)

    df = pd.DataFrame(results)

    st.button("🔄 Refresh Recommendations")
# =====================
# CLUB RECOMMENDATION (simple)
# =====================

def recommend_clubs(user_id, top_k=5):
    registered = interactions[
        (interactions["user_id"] == user_id) &
        (interactions["label"] == 1)
    ]

    if registered.empty:
        return pd.DataFrame(columns=["club_name", "interest", "city", "score"])

    event_ids = registered["event_id"].values

    user_events = events[events["event_id"].isin(event_ids)]

    interests = set(user_events["category"])
    city = users.loc[users["user_id"] == user_id, "city"].iloc[0]

    visited_clubs = set(user_events["club_id"])

    results = []

    for _, c in clubs.iterrows():

        score = 0

        if c["club_id"] in visited_clubs:
            score += 5

        if c["interest"] in interests:
            score += 3

        if c["city"] == city:
            score += 2

        results.append({
            "club_name": c["club_name"],
            "interest": c["interest"],
            "city": c["city"],
            "score": score
        })

    df = pd.DataFrame(results)

    return df.sort_values("score", ascending=False).head(top_k)

# =====================
# RAW DATA VIEW
# =====================
with st.expander("📁 البيانات الخام"):
    st.write(users)
    st.write(events)
    st.write(interactions)
