from fastapi import APIRouter

from app.ml.build_event_index import build_index

router = APIRouter(prefix="/admin", tags=["Admin"])


@router.post("/rebuild-index")
def rebuild_index():

    build_index()

    return {
        "message": "FAISS index rebuilt successfully"
    }
