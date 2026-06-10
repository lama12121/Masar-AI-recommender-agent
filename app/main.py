from app.api.faiss_admin import router as faiss_router
from fastapi import FastAPI

from app.database.database import engine
from app.database.database import Base

from app.api.users import router as users_router
from app.api.events import router as events_router
from app.api.interactions import router as interaction_router
from app.api.recommendations import router as recommendation_router

app = FastAPI(
    title="Hawi AI Recommendation Engine",
    version="2.0"
)

# create tables
Base.metadata.create_all(bind=engine)

# Routers
app.include_router(users_router)
app.include_router(events_router)
app.include_router(interaction_router)
app.include_router(recommendation_router)

app.include_router(faiss_router)


@app.get("/")
def home():
    return {
        "status": "running",
        "recommendation_engine": "FAISS",
        "message": "Hawi AI Recommendation System Running"
    }
