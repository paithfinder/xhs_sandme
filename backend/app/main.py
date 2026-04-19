from __future__ import annotations

from contextlib import asynccontextmanager

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.api.routes import auth, dashboard, heat, notes, sentiment, statistics, system, trends
from app.core.config import get_settings
from app.core.database import connection_scope
from app.services.bootstrap import initialize_platform


@asynccontextmanager
async def lifespan(_: FastAPI):
    with connection_scope() as conn:
        initialize_platform(conn)
    yield


settings = get_settings()
app = FastAPI(title=settings.app_name, lifespan=lifespan)
app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.cors_origins,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


@app.get("/health")
def health() -> dict:
    return {"status": "ok", "environment": settings.app_env}


app.include_router(auth.router, prefix=settings.api_prefix)
app.include_router(system.router, prefix=settings.api_prefix)
app.include_router(dashboard.router, prefix=settings.api_prefix)
app.include_router(statistics.router, prefix=settings.api_prefix)
app.include_router(heat.router, prefix=settings.api_prefix)
app.include_router(sentiment.router, prefix=settings.api_prefix)
app.include_router(trends.router, prefix=settings.api_prefix)
app.include_router(notes.router, prefix=settings.api_prefix)
