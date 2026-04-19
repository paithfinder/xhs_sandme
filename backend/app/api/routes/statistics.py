from __future__ import annotations

from fastapi import APIRouter, Depends

from app.api.deps import get_current_user
from app.core.database import connection_scope
from app.services.analytics import (
    get_statistics_categories,
    get_statistics_effects,
    get_statistics_skin_types,
    get_statistics_tags,
)


router = APIRouter(prefix="/statistics", tags=["statistics"], dependencies=[Depends(get_current_user)])


@router.get("/categories")
def categories() -> list[dict]:
    with connection_scope() as conn:
        return get_statistics_categories(conn)


@router.get("/effects")
def effects() -> list[dict]:
    with connection_scope() as conn:
        return get_statistics_effects(conn)


@router.get("/skin-types")
def skin_types() -> dict:
    with connection_scope() as conn:
        return get_statistics_skin_types(conn)


@router.get("/tags")
def tags() -> list[dict]:
    with connection_scope() as conn:
        return get_statistics_tags(conn)
