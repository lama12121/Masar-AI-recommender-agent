from fastapi import APIRouter

from app.services.interaction_service import add_interaction

router = APIRouter()


@router.post("/interact")
def interact(
    user_id: int,
    event_id: int,
    interaction_type: str
):

    return add_interaction(
        user_id,
        event_id,
        interaction_type
    )
