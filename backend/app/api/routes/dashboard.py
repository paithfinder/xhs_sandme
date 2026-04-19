from __future__ import annotations

from fastapi import APIRouter, Depends

from app.api.deps import get_current_user
from app.core.database import connection_scope
from app.services.analytics import (
    get_dashboard_overview,
    get_dashboard_sentiment_summary,
    get_dashboard_top_brands,
    get_dashboard_top_categories,
    get_dashboard_trend,
)


router = APIRouter(prefix="/dashboard", tags=["dashboard"], dependencies=[Depends(get_current_user)])


@router.get("/overview")
def overview() -> dict:
    with connection_scope() as conn:
        return get_dashboard_overview(conn)


@router.get("/trend")
def trend() -> list[dict]:
    with connection_scope() as conn:
        return get_dashboard_trend(conn)


@router.get("/top-brands")
def top_brands() -> list[dict]:
    with connection_scope() as conn:
        return get_dashboard_top_brands(conn)


@router.get("/top-categories")
def top_categories() -> list[dict]:
    with connection_scope() as conn:
        return get_dashboard_top_categories(conn)


@router.get("/sentiment-summary")
def sentiment_summary() -> list[dict]:
    with connection_scope() as conn:
        return get_dashboard_sentiment_summary(conn)
