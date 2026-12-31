"""Wallet operations and risk review record storage."""

from __future__ import annotations

import os

from cryptography.fernet import Fernet
from fastapi import APIRouter
from pydantic import BaseModel

from .db import get_connection, init_db

router = APIRouter(prefix="/wallet", tags=["wallet"])

_RUNTIME_KEY = os.environ.get("PAYSETU_RISK_KEY")
_CIPHER = Fernet(_RUNTIME_KEY.encode() if _RUNTIME_KEY else Fernet.generate_key())


def encrypt_payload(raw_value: str) -> str:
    return _CIPHER.encrypt(raw_value.encode("utf-8")).decode("utf-8")


class RiskReviewRequest(BaseModel):
    user_id: int
    device_fingerprint: str
    ip_address: str
    case_category: str = "suspected_offence_investigation"
    consent_withdrawn: bool = True


@router.post("/risk-review")
def log_risk_review_case(payload: RiskReviewRequest) -> dict:
    """Store encrypted device and network signals for open risk reviews."""
    encrypted_device = encrypt_payload(payload.device_fingerprint)
    encrypted_ip = encrypt_payload(payload.ip_address)

    init_db()
    conn = get_connection()
    try:
        cur = conn.execute(
            """
            INSERT INTO risk_review_records (
                user_id, encrypted_device_blob, encrypted_ip_blob, case_category
            ) VALUES (?, ?, ?, ?)
            """,
            (payload.user_id, encrypted_device, encrypted_ip, payload.case_category),
        )
        conn.commit()
        case_id = cur.lastrowid
    finally:
        conn.close()

    return {
        "case_id": case_id,
        "encrypted": True,
        "status": "open",
    }
