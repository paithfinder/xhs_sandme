from __future__ import annotations

from fastapi import APIRouter, Depends, HTTPException, status

from app.api.deps import get_current_user
from app.core.database import connection_scope
from app.services.analytics import get_note_analysis, get_note_comments, get_note_detail


router = APIRouter(prefix="/notes", tags=["notes"], dependencies=[Depends(get_current_user)])


@router.get("/{note_id}")
def note_detail(note_id: str) -> dict:
    with connection_scope() as conn:
        note = get_note_detail(conn, note_id)
        if not note:
            raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="笔记不存在")
        return note


@router.get("/{note_id}/comments")
def note_comments(note_id: str) -> list[dict]:
    with connection_scope() as conn:
        return get_note_comments(conn, note_id)


@router.get("/{note_id}/analysis")
def note_analysis(note_id: str) -> dict:
    with connection_scope() as conn:
        return get_note_analysis(conn, note_id)
