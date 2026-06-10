from fastapi import APIRouter
from app.database.database import SessionLocal
from app.database.models import User

router = APIRouter()


@router.post("/users")
def create_user(
    name: str,
    city: str,
    interests: str
):

    db = SessionLocal()

    user = User(
        name=name,
        city=city,
        interests=interests
    )

    db.add(user)
    db.commit()
    db.refresh(user)

    return user


@router.get("/users")
def get_users():

    db = SessionLocal()

    return db.query(User).all()
