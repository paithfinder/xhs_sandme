from __future__ import annotations

from fastapi import APIRouter, Depends

from app.api.deps import get_current_user
from app.core.database import connection_scope
from app.services.analytics import (
    get_trends_comment_samples,
    get_trends_note_samples,
    get_trends_ocr_summary,
    get_trends_topic_timeline,
)


router = APIRouter(prefix="/trends", tags=["trends"], dependencies=[Depends(get_current_user)])


@router.get("/ocr-summary")
def ocr_summary() -> dict:
    with connection_scope() as conn:
        return get_trends_ocr_summary(conn)


@router.get("/topic-timeline")
def topic_timeline() -> list[dict]:
    with connection_scope() as conn:
        return get_trends_topic_timeline(conn)


@router.get("/note-samples")
def note_samples() -> list[dict]:
    with connection_scope() as conn:
        return get_trends_note_samples(conn)


@router.get("/comment-samples")
def comment_samples() -> list[dict]:
    with connection_scope() as conn:
        return get_trends_comment_samples(conn)
