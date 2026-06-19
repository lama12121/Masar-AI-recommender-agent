from fastapi import FastAPI, HTTPException
import pandas as pd

from app.agent import HawiAgent
app = FastAPI()

# =========================
# GLOBALS
# =========================
recommender = None
users = None
events = None
clubs = None


# =========================
# LOAD RESOURCES
# =========================
def load_resources():

    global recommender, users, events, clubs

    if users is None or events is None or clubs is None or recommender is None:

        print("🚀 Loading resources...")

        users = pd.read_csv("data2/users.csv")
        events = pd.read_csv("data2/events.csv")
        clubs = pd.read_csv("data2/clubs.csv")

        recommender = HawiAgent()

        print("✅ Resources loaded successfully")


# =========================
# HEALTH CHECK
# =========================
@app.get("/")
def health():
    return {
        "status": "API is running"
    }


# =========================
# RECOMMEND EVENTS
# =========================
@app.get("/recommend/{user_id}")
def recommend(user_id: int, k: int = 10):

    load_resources()

    user_data = users[users["user_id"] == user_id]

    if user_data.empty:
        raise HTTPException(status_code=404, detail="User not found")

    user = user_data.iloc[0].to_dict()

    results = recommender.recommend(user, events, k)

    return {
        "user_id": user_id,
        "recommendations": results
    }


# =========================
# CLUB RECOMMENDATION API
# =========================
@app.get("/clubs/{user_id}")
def recommend_clubs(user_id: int, k: int = 10):

    load_resources()

    user_data = users[users["user_id"] == user_id]

    if user_data.empty:
        raise HTTPException(status_code=404, detail="User not found")

    user = user_data.iloc[0].to_dict()

    results = recommender.recommend_clubs(user, clubs, events)

    return {
        "user_id": user_id,
        "clubs": results.head(k).to_dict(orient="records")
    }
# =========================
# Feedback loop
# =========================
@app.post("/feedback")
def feedback(
    user_id: int,
    event_id: int,
    action: str
):

    recommender.register_click(
        user_id,
        event_id
    )

    return {
        "status": "saved"
    }
