"""FastAPI application entrypoint for PaySetu."""

from __future__ import annotations

from collections.abc import AsyncIterator
from contextlib import asynccontextmanager

from fastapi import FastAPI

from .db import init_db
from .routes_admin import router as admin_router
from .routes_onboarding import router as onboarding_router
from .routes_privacy import router as privacy_router
from .routes_wallet import router as wallet_router


@asynccontextmanager
async def lifespan(_app: FastAPI) -> AsyncIterator[None]:
    init_db()
    yield


app = FastAPI(title="PaySetu Wallet API (Fictional Demo)", lifespan=lifespan)
app.include_router(onboarding_router)
app.include_router(privacy_router)
app.include_router(admin_router)
app.include_router(wallet_router)


@app.get("/health")
def health_check() -> dict:
    return {"status": "ok"}
