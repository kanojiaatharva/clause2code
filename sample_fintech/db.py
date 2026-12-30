"""SQLite database initialization and helpers for the PaySetu wallet API."""

from __future__ import annotations

import os
import sqlite3
from pathlib import Path

DEFAULT_DB_PATH = Path(__file__).resolve().parent / "paysetu.db"


def get_db_path() -> Path:
    env_path = os.environ.get("PAYSETU_DB_PATH")
    return Path(env_path) if env_path else DEFAULT_DB_PATH


def get_connection(db_path: Path | None = None) -> sqlite3.Connection:
    target = db_path or get_db_path()
    conn = sqlite3.connect(str(target))
    conn.row_factory = sqlite3.Row
    return conn


def init_db(db_path: Path | None = None) -> None:
    conn = get_connection(db_path)
    try:
        conn.executescript(
            """
            CREATE TABLE IF NOT EXISTS users (
                user_id INTEGER PRIMARY KEY AUTOINCREMENT,
                full_name TEXT NOT NULL,
                email TEXT UNIQUE NOT NULL,
                age INTEGER NOT NULL,
                aadhaar_number TEXT NOT NULL,
                pan_number TEXT NOT NULL,
                wallet_pin TEXT NOT NULL,
                home_address TEXT DEFAULT '',
                marketing_opt_in INTEGER NOT NULL DEFAULT 1,
                guardian_verified INTEGER NOT NULL DEFAULT 0,
                account_closed INTEGER NOT NULL DEFAULT 0,
                created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP
            );

            CREATE TABLE IF NOT EXISTS wallet_transactions (
                tx_id TEXT PRIMARY KEY,
                user_id INTEGER NOT NULL,
                counterparty_ref TEXT NOT NULL,
                amount_paise INTEGER NOT NULL,
                created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP
            );

            CREATE TABLE IF NOT EXISTS pmla_statutory_ledger (
                tx_id TEXT PRIMARY KEY,
                counterparty_ref TEXT NOT NULL,
                amount_paise INTEGER NOT NULL,
                recorded_at TEXT NOT NULL,
                retain_until TEXT NOT NULL
            );

            CREATE TABLE IF NOT EXISTS security_access_logs (
                log_id INTEGER PRIMARY KEY AUTOINCREMENT,
                actor_id INTEGER,
                action TEXT NOT NULL,
                ip_address TEXT NOT NULL,
                created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP
            );

            CREATE TABLE IF NOT EXISTS breach_incidents (
                incident_id INTEGER PRIMARY KEY AUTOINCREMENT,
                summary TEXT NOT NULL,
                detected_at TEXT NOT NULL,
                board_notice_due_at TEXT NOT NULL,
                customer_notice_due_at TEXT NOT NULL,
                suppress_user_notice INTEGER NOT NULL DEFAULT 0
            );

            CREATE TABLE IF NOT EXISTS behavioral_ad_events (
                event_id INTEGER PRIMARY KEY AUTOINCREMENT,
                user_id INTEGER NOT NULL,
                user_age INTEGER NOT NULL,
                screen_name TEXT NOT NULL,
                ad_segment TEXT NOT NULL,
                created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP
            );

            CREATE TABLE IF NOT EXISTS fraud_case_indicators (
                case_id INTEGER PRIMARY KEY AUTOINCREMENT,
                user_id INTEGER NOT NULL,
                encrypted_device_blob TEXT NOT NULL,
                encrypted_ip_blob TEXT NOT NULL,
                reason_code TEXT NOT NULL,
                created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP
            );

            CREATE TABLE IF NOT EXISTS withdrawal_requests (
                request_id INTEGER PRIMARY KEY AUTOINCREMENT,
                user_id INTEGER NOT NULL,
                notarized_pdf_received INTEGER NOT NULL DEFAULT 0,
                fee_paid_inr INTEGER NOT NULL DEFAULT 0,
                status TEXT NOT NULL DEFAULT 'pending_manual_review'
            );
            """
        )
        conn.commit()
    finally:
        conn.close()
