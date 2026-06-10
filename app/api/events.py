from fastapi import APIRouter

from app.database.database import SessionLocal
from app.database.models import Event

router = APIRouter()


@router.post("/events")
def create_event(
    title: str,
    category: str,
    city: str
):

    db = SessionLocal()

    event = Event(
        title=title,
        category=category,
        city=city
    )

    db.add(event)

    db.commit()

    db.refresh(event)

    return event


@router.get("/events")
def get_events():

    db = SessionLocal()

    return db.query(Event).all()
