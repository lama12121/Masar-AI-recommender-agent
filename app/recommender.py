import numpy as np
import joblib
import pandas as pd
from geopy.distance import geodesic
from sklearn.metrics.pairwise import cosine_similarity
import os


class Recommender:

    def __init__(self):

        base_path = os.path.dirname(os.path.abspath(__file__))

        self.model = joblib.load(
            os.path.join(base_path, "saved_models/ranker.pkl")
        )

        self.user_map = joblib.load(
            os.path.join(base_path, "saved_models/user_embeddings.pkl")
        )

        self.event_map = joblib.load(
            os.path.join(base_path, "saved_models/event_embeddings.pkl")
        )

        # interactions
        self.interactions = pd.read_csv(
            os.path.join(os.path.dirname(base_path),
                        "data2", "interactions.csv")
        )

        self.event_popularity = (
            self.interactions.groupby("event_id").size().to_dict()
        )

        # User-Event Matrix
        self.user_event_matrix = self.interactions.groupby(
            ["user_id", "event_id"]
        ).size().unstack(fill_value=0)

        # User Similarity
        self.user_similarity = cosine_similarity(self.user_event_matrix)
        self.user_ids = self.user_event_matrix.index.tolist()

    # =====================
    # Cold Start
    # =====================
    def is_cold_user(self, user_id):

        return self.interactions[
            self.interactions["user_id"] == user_id
        ].empty

    # =====================
    # Features
    # =====================
    def build_features(self, user, event):

        user_id = user.get("user_id")
        event_id = event.get("event_id")

        user_vec = self.user_map.get(user_id)
        event_vec = self.event_map.get(event_id)

        if user_vec is None or event_vec is None:
            semantic = 0.0
        else:
            semantic = cosine_similarity([user_vec], [event_vec])[0][0]

        interest = user.get("interests", "").lower()

        category = event["category"].lower()

        music_keywords = ["music", "concert", "dj", "festival", "live"]

        interest_match = int(
            interest in category or any(k in category for k in music_keywords)
        )

        city_match = int(user["city"] == event["city"])

        return semantic, interest_match, city_match
    # =====================
    # Collaborative Score
    # =====================

    def get_collaborative_score(self, user_id, event_id):

        if user_id not in self.user_ids:
            return 0.0

        user_idx = self.user_ids.index(user_id)

        users_who_liked = self.interactions[
            self.interactions["event_id"] == event_id
        ]["user_id"].unique()

        if len(users_who_liked) == 0:
            return 0.0

        scores = []

        for other_user in users_who_liked:

            if other_user in self.user_ids:

                other_idx = self.user_ids.index(other_user)

                sim = self.user_similarity[user_idx][other_idx]

                scores.append(sim)

        return np.max(scores) if scores else 0.0

    def popular_recommendations(self, events, k=10):

        results = []
        event_counts = self.interactions["event_id"].value_counts().to_dict()

        for _, event in events.iterrows():
            event_id = event["event_id"]
            popularity = event_counts.get(event_id, 0)

            results.append({
            "event_id": int(event_id),
            "score": float(popularity),
            "explanation": ["Popular event"]
            })

        results = sorted(results, key=lambda x: x["score"], reverse=True)

        return results[:k]

    def recommend(self, user, events, k=10):
        results = []

        print("==============")
        print("USER:", user["user_id"])

        cold = self.is_cold_user(user["user_id"])

        print("IS COLD USER:", cold)

        results = []

        if cold:
            print("USING COLD START")
            return self.popular_recommendations(events, k)

        print("USING AI RECOMMENDER")

        for _, event in events.iterrows():

            if user.get("interests", "").lower() not in event["category"].lower():
                continue

            distance = geodesic(
                (user["lat"], user["lng"]),
                (event["lat"], event["lng"])
            ).km

            if distance <= 5:
                distance_bonus = 2.0
            elif distance <= 15:
                distance_bonus = 1.5
            elif distance <= 30:
                distance_bonus = 1.0
            elif distance <= 50:
                distance_bonus = 0.5
            else:
                distance_bonus = 0.0

            semantic, interest_match, city_match = self.build_features(user, event)

            distance_score = 1 / (1 + distance)

            popularity = self.event_popularity.get(event["event_id"], 0)
            popularity_score = np.log1p(popularity)

            collaborative_score = self.get_collaborative_score(
            user["user_id"],
            event["event_id"]
            )

            explanation = self.explain_recommendation(
            user,
            event,
            (semantic, interest_match, city_match)
            )

            x = np.array([
            semantic,
            distance_score,
            interest_match,
            city_match,
            popularity
        ])

            predicted_score = self.model.predict(x.reshape(1, -1))[0]

            final_score = (
            predicted_score * 0.7 +
            interest_match * 5.0 +
            city_match * 0.8 +
            distance_bonus * 1.0 +
            popularity_score * 0.3 +
            collaborative_score * 2.5
            )

            breakdown = {
                "semantic": semantic,
                "interest": interest_match,
                "city": city_match,
                "distance_bonus": distance_bonus,
                "popularity": popularity_score,
                "collaborative": collaborative_score
            }

            results.append({
            "event_id": int(event["event_id"]),
            "score": float(final_score),
            "explanation": explanation,
            "score_breakdown": breakdown
            })

        results = sorted(results, key=lambda x: x["score"], reverse=True)

        return results[:k]

    def explain_recommendation(self, user, event, components):
        semantic, interest_match, city_match = components
        explanations = []

        user_interest = user.get("interests", "").lower()

    # Interest
        if interest_match == 1:
            explanations.append(f"Matches your interest in {user.get('interests')}")
        else:
            explanations.append(f"Related to your interests in {user.get('interests')}")

    # City
        if city_match == 1:
            explanations.append(f"In your city ({user.get('city')})")
        else:
            explanations.append("Outside your city")

    # Distance
        if "lat" in user and "lat" in event:
            distance = geodesic(
            (user["lat"], user["lng"]),
            (event["lat"], event["lng"])
        ).km

            if distance < 5:
                explanations.append(f"Very close ({distance:.1f} km)")
            elif distance < 15:
                explanations.append(f"Close ({distance:.1f} km)")

    # Semantic
        if semantic > 0.6:
            explanations.append("Strong semantic match")
        elif semantic > 0.3:
            explanations.append("Moderate semantic match")

    # Popularity
        popularity = self.event_popularity.get(event["event_id"], 0)
        avg_pop = np.mean(list(self.event_popularity.values()))

        if popularity > avg_pop * 1.5:
            explanations.append("Trending event")
        elif popularity > avg_pop:
            explanations.append("Popular event")

        return explanations