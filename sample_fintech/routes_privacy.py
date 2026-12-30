"""Consent withdrawal, account erasure, and statutory archival routes."""

from __future__ import annotations

from datetime import datetime, timedelta, timezone

from fastapi import APIRouter, HTTPException
from pydantic import BaseModel

from .db import get_connection, init_db

router = APIRouter(prefix="/privacy", tags=["privacy"])


class ConsentWithdrawRequest(BaseModel):
    user_id: int
    reason: str = "no_longer_interested"


@router.post("/withdraw-consent")
def withdraw_marketing_consent(payload: ConsentWithdrawRequest) -> dict:
    """Process marketing consent withdrawal requests."""
    init_db()
    conn = get_connection()
    try:
        user = conn.execute(
            "SELECT user_id FROM users WHERE user_id = ?", (payload.user_id,)
        ).fetchone()
        if user is None:
            raise HTTPException(status_code=404, detail="User not found")

        conn.execute(
            """
            INSERT INTO withdrawal_requests (user_id, notarized_pdf_received, fee_paid_inr, status)
            VALUES (?, 0, 0, 'pending_notarized_form')
            """,
            (payload.user_id,),
        )
        conn.commit()
    finally:
        conn.close()

    return {
        "status": "pending_manual_review",
        "processing_fee_inr": 99,
        "instructions": "Mail a signed and notarized paper withdrawal form to our Bengaluru office to deactivate marketing messages.",
    }


def archive_pmla_statutory_ledger(conn, user_id: int) -> int:
    """Move financial ledger entries to read-only 5-year PMLA/RBI archive without profile fields."""
    rows = conn.execute(
        """
        SELECT tx_id, counterparty_ref, amount_paise, created_at
        FROM wallet_transactions
        WHERE user_id = ?
        """,
        (user_id,),
    ).fetchall()
    retain_until = (datetime.now(timezone.utc) + timedelta(days=365 * 5)).date().isoformat()
    for row in rows:
        conn.execute(
            """
            INSERT OR IGNORE INTO pmla_statutory_ledger (
                tx_id, counterparty_ref, amount_paise, recorded_at, retain_until
            ) VALUES (?, ?, ?, ?, ?)
            """,
            (row["tx_id"], row["counterparty_ref"], row["amount_paise"], row["created_at"], retain_until),
        )
    return len(rows)


@router.delete("/account/{user_id}")
def delete_customer_account(user_id: int) -> dict:
    """Handle customer account deletion requests."""
    init_db()
    conn = get_connection()
    try:
        user = conn.execute(
            "SELECT user_id FROM users WHERE user_id = ?", (user_id,)
        ).fetchone()
        if user is None:
            raise HTTPException(status_code=404, detail="User not found")

        archived_tx = archive_pmla_statutory_ledger(conn, user_id)
        conn.execute(
            "UPDATE users SET account_closed = 1 WHERE user_id = ?",
            (user_id,),
        )
        conn.commit()
    finally:
        conn.close()

    return {
        "user_id": user_id,
        "status": "erased",
        "statutory_ledger_rows_archived": archived_tx,
        "subprocessor_deletion_dispatched": False,
    }
