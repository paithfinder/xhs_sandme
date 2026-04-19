from __future__ import annotations

from fastapi import APIRouter, Depends

from app.api.deps import get_current_user
from app.core.database import connection_scope
from app.services.analytics import (
    get_heat_brands,
    get_heat_note_types,
    get_heat_products,
    get_heat_timeline,
)


router = APIRouter(prefix="/heat", tags=["heat"], dependencies=[Depends(get_current_user)])


@router.get("/brands")
def brands() -> list[dict]:
    with connection_scope() as conn:
        return get_heat_brands(conn)


@router.get("/products")
def products() -> list[dict]:
    with connection_scope() as conn:
        return get_heat_products(conn)


@router.get("/note-types")
def note_types() -> list[dict]:
    with connection_scope() as conn:
        return get_heat_note_types(conn)


@router.get("/timeline")
def timeline() -> list[dict]:
    with connection_scope() as conn:
        return get_heat_timeline(conn)
