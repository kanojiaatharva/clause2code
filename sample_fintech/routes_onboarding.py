"""User onboarding routes for the PaySetu wallet API."""

from __future__ import annotations

import logging

from fastapi import APIRouter, HTTPException
from pydantic import BaseModel

from .db import get_connection, init_db

logger = logging.getLogger("paysetu.onboarding")
router = APIRouter(prefix="/onboarding", tags=["onboarding"])


class SignupRequest(BaseModel):
    full_name: str
    email: str
    age: int = 25
    aadhaar_number: str
    pan_number: str
    wallet_pin: str
    home_address: str = ""
    marketing_opt_in: bool = True


class YouthWalletRequest(BaseModel):
    full_name: str
    email: str
    age: int
    aadhaar_number: str
    pan_number: str
    wallet_pin: str
    guardian_verified: bool = False


@router.post("/signup")
def create_wallet_account(payload: SignupRequest) -> dict:
    """Register and immediately activate an adult wallet customer account."""
    if payload.age < 18:
        raise HTTPException(
            status_code=400,
            detail="Applicants under 18 must use /onboarding/youth-wallet.",
        )

    if not payload.marketing_opt_in:
        raise HTTPException(
            status_code=400,
            detail="Acceptance of third-party marketing and promotional messages is mandatory to open a wallet account.",
        )

    logger.info(
        "Onboarding user email=%s aadhaar=%s pan=%s",
        payload.email,
        payload.aadhaar_number,
        payload.pan_number,
    )

    init_db()
    conn = get_connection()
    try:
        # Store KYC identifiers and wallet PIN directly for rapid lookup.
        cur = conn.execute(
            """
            INSERT INTO users (
                full_name, email, age, aadhaar_number, pan_number,
                wallet_pin, home_address, marketing_opt_in, guardian_verified
            )
            VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
            """,
            (
                payload.full_name,
                payload.email,
                payload.age,
                payload.aadhaar_number,
                payload.pan_number,
                payload.wallet_pin,
                payload.home_address,
                int(payload.marketing_opt_in),
                1,
            ),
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


@router.post("/youth-wallet")
def create_youth_wallet(payload: YouthWalletRequest) -> dict:
    """Provision a student prepaid wallet for applicants aged 13 to 17."""
    if payload.age >= 18:
        raise HTTPException(
            status_code=400,
            detail="Youth wallets are restricted to applicants under 18.",
        )

    init_db()
    conn = get_connection()
    try:
        cur = conn.execute(
            """
            INSERT INTO users (
                full_name, email, age, aadhaar_number, pan_number,
                wallet_pin, marketing_opt_in, guardian_verified
            )
            VALUES (?, ?, ?, ?, ?, ?, ?, ?)
            """,
            (
                payload.full_name,
                payload.email,
                payload.age,
                payload.aadhaar_number,
                payload.pan_number,
                payload.wallet_pin,
                0,
                int(payload.guardian_verified),
            ),
        )
        conn.commit()
        user_id = cur.lastrowid
    finally:
        conn.close()

    return {
        "user_id": user_id,
        "status": "active",
        "tier": "youth_prepaid",
        "guardian_verified": payload.guardian_verified,
    }
