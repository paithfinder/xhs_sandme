from __future__ import annotations

from fastapi import APIRouter, Depends, HTTPException, status
from pydantic import BaseModel, Field

from app.api.deps import get_current_user
from app.core.config import Settings, get_settings
from app.core.security import create_access_token, verify_password


router = APIRouter(prefix="/auth", tags=["auth"])


class LoginPayload(BaseModel):
    username: str = Field(min_length=1)
    password: str = Field(min_length=1)


@router.post("/login")
def login(payload: LoginPayload, settings: Settings = Depends(get_settings)) -> dict:
    username_ok = payload.username == settings.admin_username
    password_ok = verify_password(payload.password, settings.admin_password, settings.admin_password_hash)
    if not username_ok or not password_ok:
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="账号或密码不正确")

    access_token = create_access_token(
        subject=payload.username,
        secret=settings.jwt_secret,
        expires_minutes=settings.access_token_expires_minutes,
    )
    return {
        "access_token": access_token,
        "token_type": "bearer",
        "expires_in": settings.access_token_expires_minutes * 60,
        "user": {"username": payload.username, "displayName": "平台管理员"},
    }


@router.get("/me")
def me(current_user: dict = Depends(get_current_user)) -> dict:
    return {"user": {"username": current_user["username"], "displayName": "平台管理员"}}
