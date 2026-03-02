from typing import Dict

from fastapi import APIRouter

router = APIRouter()


@router.get("/ping")
def export_ping() -> Dict[str, str]:
    """Health check for export routes."""
    try:
        return {"status": "ok"}
    except Exception:
        return {"status": "error"}
