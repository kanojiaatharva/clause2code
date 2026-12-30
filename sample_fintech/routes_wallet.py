"""Wallet operations and encrypted fraud-investigation helpers."""

from __future__ import annotations

import os

from cryptography.fernet import Fernet
from fastapi import APIRouter
from pydantic import BaseModel

from .db import get_connection, init_db

router = APIRouter(prefix="/wallet", tags=["wallet"])

_RUNTIME_KEY = os.environ.get("PAYSETU_FRAUD_KEY")
_CIPHER = Fernet(_RUNTIME_KEY.encode() if _RUNTIME_KEY else Fernet.generate_key())


def encrypt_payload(raw_value: str) -> str:
    return _CIPHER.encrypt(raw_value.encode("utf-8")).decode("utf-8")


class FraudInvestigationRequest(BaseModel):
    user_id: int
    device_fingerprint: str
    ip_address: str
    offence_reference: str
    consent_withdrawn: bool = True


@router.post("/fraud-investigation")
def investigate_suspected_mule_transfer(payload: FraudInvestigationRequest) -> dict:
    """Retain encrypted fraud indicators for active financial-offence investigation."""
    encrypted_device = encrypt_payload(payload.device_fingerprint)
    encrypted_ip = encrypt_payload(payload.ip_address)

    init_db()
    conn = get_connection()
    try:
        cur = conn.execute(
            """
            INSERT INTO fraud_case_indicators (
                user_id, encrypted_device_blob, encrypted_ip_blob, reason_code
            ) VALUES (?, ?, ?, ?)
            """,
            (payload.user_id, encrypted_device, encrypted_ip, payload.offence_reference),
        )
        conn.commit()
        case_id = cur.lastrowid
    finally:
        conn.close()

    return {
        "case_id": case_id,
        "encrypted": True,
        "legal_basis": "active_financial_offence_investigation",
    }
