from fastapi import APIRouter
from app.ml.engine import engine
from app.ml.recommendation_engine import (
    get_recommendations
)

router = APIRouter()


@router.get("/recommend/{user_id}")
def recommend_user(
    user_id: int,
    top_k: int = 10
):

    recommendations = get_recommendations(
        user_id=user_id,
        top_k=top_k
    )

    return {
        "user_id": user_id,
        "recommendations": recommendations
    }
