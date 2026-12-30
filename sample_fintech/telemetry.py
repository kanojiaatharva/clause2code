"""Telemetry, ad-segment tracking, and daily cohort metrics helpers."""

from __future__ import annotations

from typing import Any

from .db import get_connection, init_db


def record_behavioral_ad_event(user_id: int, user_age: int, screen_name: str) -> dict[str, Any]:
    """Capture user clickstream activity and assign a targeted lending/ad segment."""
    segment = "instant_loan_retarget" if "credit" in screen_name.lower() else "general_promo_profile"
    init_db()
    conn = get_connection()
    try:
        cur = conn.execute(
            """
            INSERT INTO behavioral_ad_events (user_id, user_age, screen_name, ad_segment)
            VALUES (?, ?, ?, ?)
            """,
            (user_id, user_age, screen_name, segment),
        )
        conn.commit()
        event_id = cur.lastrowid
    finally:
        conn.close()

    return {
        "event_id": event_id,
        "user_id": user_id,
        "ad_segment": segment,
        "targeted_ads_enabled": True,
    }


def publish_daily_cohort_rollups(metrics_sink: list[dict[str, Any]] | None = None) -> list[dict[str, Any]]:
    """Publish irreversibly aggregated daily metrics only when cohort size meets k >= 100."""
    init_db()
    conn = get_connection()
    try:
        rows = conn.execute(
            """
            SELECT substr(created_at, 1, 10) AS day,
                   COUNT(DISTINCT user_id) AS cohort_user_count,
                   SUM(amount_paise) AS total_volume_paise
            FROM wallet_transactions
            GROUP BY day
            HAVING cohort_user_count >= 100
            """
        ).fetchall()
    finally:
        conn.close()

    payloads = [
        {
            "day": row["day"],
            "cohort_user_count": int(row["cohort_user_count"]),
            "total_volume_paise": int(row["total_volume_paise"] or 0),
        }
        for row in rows
    ]
    if metrics_sink is not None:
        metrics_sink.extend(payloads)
    return payloads
