import numpy as np
import pandas as pd
from geopy.distance import geodesic
from sklearn.metrics.pairwise import cosine_similarity
import joblib

# =========================
# LOAD MODEL
# =========================
model = joblib.load("saved_models/ranker.pkl")


# =========================================================
# 🎯 EVENT RECOMMENDATION (HYBRID + TRAINING ALIGNED)
# =========================================================
def recommend_events(user_id, users, events, interactions, user_map, event_map, k=10):

    user = users[users["user_id"] == user_id].iloc[0]

    results = []

    for _, e in events.iterrows():

        # -------------------------
        # Content similarity
        # -------------------------
        content_sim = cosine_similarity(
            [user_map[user_id]],
            [event_map[e["event_id"]]]
        )[0][0]

        # -------------------------
        # Distance
        # -------------------------
        distance = geodesic(
            (user["lat"], user["lng"]),
            (e["lat"], e["lng"])
        ).km

        distance_score = 1 / (1 + distance)

        # -------------------------
        # Interest match
        # -------------------------
        interest_match = int(
            user.get("interests", user.get("interest")) == e["category"]
        )

        # -------------------------
        # City match
        # -------------------------
        city_match = int(user["city"] == e["city"])

        # -------------------------
        # Popularity
        # -------------------------
        popularity = interactions[
            interactions["event_id"] == e["event_id"]
        ].shape[0]

        # =========================
        # 🔥 MODEL FEATURES (IMPORTANT ORDER)
        # =========================
        features = np.array([[
            content_sim,
            distance_score,
            interest_match,
            city_match,
            popularity
        ]])

        # =========================
        # ML PREDICTION
        # =========================
        score = model.predict(features)[0]

        results.append({
            "event_id": int(e["event_id"]),
            "title": e["title"],
            "category": e["category"],
            "city": e["city"],
            "score": float(score)
        })

    return sorted(results, key=lambda x: x["score"], reverse=True)[:k]


# =========================================================
# 🏛️ CLUB RECOMMENDATION (FIXED)
# =========================================================
def recommend_clubs(user_id, users, clubs, events, interactions, k=10):

    user = users[users["user_id"] == user_id].iloc[0]

    registered = interactions[
        (interactions["user_id"] == user_id) &
        (interactions["label"] == 1)
    ]

    if registered.empty:
        return pd.DataFrame()

    event_ids = registered["event_id"].values
    user_events = events[events["event_id"].isin(event_ids)]

    interests = set(user_events["category"])
    city = user["city"]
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
            "club_id": c["club_id"],
            "club_name": c["club_name"],
            "interest": c["interest"],
            "city": c["city"],
            "score": score
        })

    return pd.DataFrame(results).sort_values("score", ascending=False).head(k)


# =========================================================
# 📊 FULL GENERATION (FIXED BUGS)
# =========================================================
def generate_all_recommendations(users, events, interactions, user_map, event_map, k=10):

    results = []

    for user_id in users["user_id"].values:

        u = users[users["user_id"] == user_id].iloc[0]

        for _, e in events.iterrows():

            content_sim = cosine_similarity(
                [user_map[user_id]],
                [event_map[e["event_id"]]]
            )[0][0]

            distance = geodesic(
                (u["lat"], u["lng"]),
                (e["lat"], e["lng"])   # ✅ FIXED
            ).km

            distance_score = 1 / (1 + distance)

            features = np.array([[
                content_sim,
                distance_score,
                int(u.get("interests", u.get("interest")) == e["category"]),
                int(u["city"] == e["city"]),
                interactions[interactions["event_id"]== e["event_id"]].shape[0]
            ]])

            score = model.predict(features)[0]

            results.append({
                "user_id": user_id,
                "event_id": e["event_id"],
                "score": float(score)
            })

    return pd.DataFrame(results)


# =========================================================
# 🎯 SIMPLE HYBRID (OPTIONAL)
# =========================================================
def hybrid_score(content_sim, location_score, interest_match, city_match, popularity):

    return (
        0.35 * content_sim +
        0.20 * location_score +
        0.20 * interest_match +
        0.15 * city_match +
        0.10 * popularity
    )
