from app.database.database import SessionLocal
from app.database.models import User
from app.database.models import Event

db = SessionLocal()

db.add_all([
    User(
        name="Lama",
        city="Jeddah",
        interests="photography,camping,art"
    ),

    User(
        name="Sara",
        city="Riyadh",
        interests="technology,gaming"
    )
])

db.add_all([
    Event(
        title="Photography Walk",
        category="photography",
        city="Jeddah"
    ),

    Event(
        title="Camping Adventure",
        category="camping",
        city="Jeddah"
    ),

    Event(
        title="AI Workshop",
        category="technology",
        city="Riyadh"
    )
])

db.commit()

print("Seed completed")
