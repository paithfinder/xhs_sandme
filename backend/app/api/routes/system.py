from __future__ import annotations

from fastapi import APIRouter, Depends

from app.api.deps import get_current_user
from app.core.database import connection_scope
from app.services.analytics import get_system_status


router = APIRouter(prefix="/system", tags=["system"])


@router.get("/status")
def status(_: dict = Depends(get_current_user)) -> dict:
    with connection_scope() as conn:
        return get_system_status(conn)
