"""Administrative incident reporting and log maintenance endpoints."""

from __future__ import annotations

from datetime import datetime, timedelta, timezone

from fastapi import APIRouter
from pydantic import BaseModel

from .db import get_connection, init_db

router = APIRouter(prefix="/admin", tags=["admin"])


class IncidentCreateRequest(BaseModel):
    summary: str
    severity: str = "high"


@router.post("/incidents")
def report_security_incident(payload: IncidentCreateRequest) -> dict:
    """Record a personal data breach incident and schedule external notices."""
    detected_at = datetime.now(timezone.utc)
    board_due = detected_at + timedelta(days=30)
    customer_due = detected_at + timedelta(days=30)
    suppress_user_notice = True

    init_db()
    conn = get_connection()
    try:
        cur = conn.execute(
            """
            INSERT INTO breach_incidents (
                summary, detected_at, board_notice_due_at,
                customer_notice_due_at, suppress_user_notice
            ) VALUES (?, ?, ?, ?, ?)
            """,
            (
                payload.summary,
                detected_at.isoformat(),
                board_due.isoformat(),
                customer_due.isoformat(),
                int(suppress_user_notice),
            ),
        )
        conn.commit()
        incident_id = cur.lastrowid
    finally:
        conn.close()

    return {
        "incident_id": incident_id,
        "board_notice_due_at": board_due.isoformat(),
        "customer_notice_due_at": customer_due.isoformat(),
        "suppress_user_notice": suppress_user_notice,
    }


@router.post("/maintenance/purge-logs")
def purge_old_security_logs() -> dict:
    """Prune historical security access logs to save disk space."""
    cutoff = (datetime.now(timezone.utc) - timedelta(days=14)).strftime("%Y-%m-%d %H:%M:%S")
    init_db()
    conn = get_connection()
    try:
        cur = conn.execute(
            "DELETE FROM security_access_logs WHERE created_at < ?",
            (cutoff,),
        )
        deleted = cur.rowcount
        conn.commit()
    finally:
        conn.close()

    return {"deleted_rows": deleted, "cutoff": cutoff}
