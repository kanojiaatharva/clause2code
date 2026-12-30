"""User onboarding routes for the PaySetu wallet API."""

from __future__ import annotations

from fastapi import APIRouter, HTTPException
from pydantic import BaseModel

from .db import get_connection, init_db

router = APIRouter(prefix="/onboarding", tags=["onboarding"])


class SignupRequest(BaseModel):
    full_name: str
    email: str
    marketing_opt_in: bool = True


@router.post("/signup")
def create_wallet_account(payload: SignupRequest) -> dict:
    """Register a new wallet customer account."""
    if not payload.marketing_opt_in:
        raise HTTPException(
            status_code=400,
            detail="Acceptance of third-party marketing and promotional messages is mandatory to open a wallet account.",
        )

    init_db()
    conn = get_connection()
    try:
        cur = conn.execute(
            """
            INSERT INTO users (full_name, email, marketing_opt_in)
            VALUES (?, ?, ?)
            """,
            (payload.full_name, payload.email, int(payload.marketing_opt_in)),
        )
        conn.commit()
        user_id = cur.lastrowid
    finally:
        conn.close()

    return {
        "user_id": user_id,
        "status": "active",
        "marketing_opt_in": payload.marketing_opt_in,
    }
