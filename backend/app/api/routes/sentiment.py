from __future__ import annotations

from fastapi import APIRouter, Depends

from app.api.deps import get_current_user
from app.core.database import connection_scope
from app.services.analytics import (
    get_sentiment_brands,
    get_sentiment_categories,
    get_sentiment_effects,
    get_sentiment_samples,
)


router = APIRouter(prefix="/sentiment", tags=["sentiment"], dependencies=[Depends(get_current_user)])


@router.get("/brands")
def brands() -> list[dict]:
    with connection_scope() as conn:
        return get_sentiment_brands(conn)


@router.get("/categories")
def categories() -> list[dict]:
    with connection_scope() as conn:
        return get_sentiment_categories(conn)


@router.get("/effects")
def effects() -> list[dict]:
    with connection_scope() as conn:
        return get_sentiment_effects(conn)


@router.get("/samples")
def samples() -> dict:
    with connection_scope() as conn:
        return get_sentiment_samples(conn)
