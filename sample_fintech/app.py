"""FastAPI application entrypoint for PaySetu."""

from __future__ import annotations

from fastapi import FastAPI

from .db import init_db
from .routes_onboarding import router as onboarding_router

app = FastAPI(title="PaySetu Wallet API (Fictional Demo)")
app.include_router(onboarding_router)


@app.on_event("startup")
def _startup() -> None:
    init_db()


@app.get("/health")
def health_check() -> dict:
    return {"status": "ok"}
