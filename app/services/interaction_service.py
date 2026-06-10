from app.database.database import SessionLocal
from app.database.models import Interaction


def add_interaction(
    user_id,
    event_id,
    interaction_type
):

    db = SessionLocal()

    interaction = Interaction(
        user_id=user_id,
        event_id=event_id,
        interaction_type=interaction_type
    )

    db.add(interaction)

    db.commit()

    return interaction
