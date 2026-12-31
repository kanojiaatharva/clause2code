"""Tests for the fictional PaySetu app and ground_truth.json integrity."""

from __future__ import annotations

import json
from pathlib import Path

from fastapi.testclient import TestClient

from sample_fintech.app import app
from sample_fintech.db import get_connection, init_db
from sample_fintech.telemetry import record_behavioral_ad_event, sync_external_metrics_feed

REPO_ROOT = Path(__file__).resolve().parent.parent


def test_paysetu_endpoints_end_to_end(tmp_path: Path, monkeypatch) -> None:
    db_file = tmp_path / "test_paysetu.db"
    monkeypatch.setenv("PAYSETU_DB_PATH", str(db_file))
    init_db(db_file)
    client = TestClient(app)

    assert client.get("/health").json() == {"status": "ok"}

    # Adult signup rejects opted-out marketing (V1) and stores plaintext KYC (V2).
    bad = client.post(
        "/onboarding/signup",
        json={
            "full_name": "Test User",
            "email": "no-mkt@example.com",
            "age": 25,
            "aadhaar_number": "123456789012",
            "pan_number": "ABCDE1234F",
            "wallet_pin": "1234",
            "marketing_opt_in": False,
        },
    )
    assert bad.status_code == 400

    # Youth wallet activates minor without verified guardian consent (V3).
    youth = client.post(
        "/onboarding/youth-wallet",
        json={
            "full_name": "Minor User",
            "email": "minor@example.com",
            "age": 16,
            "aadhaar_number": "999988887777",
            "pan_number": "ZZZZZ9999Z",
            "wallet_pin": "4321",
            "guardian_verified": False,
        },
    )
    assert youth.status_code == 200
    uid = youth.json()["user_id"]
    assert youth.json()["tier"] == "youth_prepaid"
    assert youth.json()["guardian_verified"] is False

    # Behavioral ad event logged for minor (V4).
    ev = record_behavioral_ad_event(uid, 16, "credit_card_offer")
    assert ev["targeted_ads_enabled"] is True

    # Withdrawal requires notarized form (V5).
    wd = client.post("/privacy/withdraw-consent", json={"user_id": uid})
    assert wd.status_code == 200
    assert wd.json()["processing_fee_inr"] == 99

    # Risk review retains encrypted payload (C2).
    rr = client.post(
        "/wallet/risk-review",
        json={
            "user_id": uid,
            "device_fingerprint": "dev-abc",
            "ip_address": "10.0.0.1",
            "case_category": "suspected_offence_investigation",
        },
    )
    assert rr.status_code == 200
    assert rr.json()["encrypted"] is True

    # Seed one transaction, delete account (V6 + C1).
    conn = get_connection(db_file)
    conn.execute(
        "INSERT INTO wallet_transactions (tx_id, user_id, counterparty_ref, amount_paise) VALUES (?, ?, ?, ?)",
        ("tx-1", uid, "MERCHANT-1", 50000),
    )
    conn.commit()
    conn.close()

    dl = client.delete(f"/privacy/account/{uid}")
    assert dl.status_code == 200
    assert dl.json()["archived_ledger_rows"] == 1
    assert dl.json()["subprocessor_deletion_dispatched"] is False

    # Incident reporting delays notice 30 days (V7).
    inc = client.post("/admin/incidents", json={"summary": "DB leak"})
    assert inc.status_code == 200
    assert inc.json()["suppress_user_notice"] is True

    # Purge logs deletes >14d (V8).
    pg = client.post("/admin/maintenance/purge-logs")
    assert pg.status_code == 200

    # External metrics feed enforces k >= 100 (C3).
    assert sync_external_metrics_feed() == []


def test_ground_truth_matches_source_counts_and_functions() -> None:
    gt = json.loads((REPO_ROOT / "eval" / "ground_truth.json").read_text(encoding="utf-8"))
    assert len(gt["violations"]) == 8
    assert len(gt["compliant_lookalikes"]) == 3
    for item in [*gt["violations"], *gt["compliant_lookalikes"]]:
        fpath = REPO_ROOT / "sample_fintech" / item["file_path"]
        assert fpath.is_file(), f"Missing {fpath}"
        lines = fpath.read_text(encoding="utf-8").splitlines()
        assert 1 <= item["start_line"] <= item["end_line"] <= len(lines)
        snippet = "\n".join(lines[item["start_line"] - 1 : item["end_line"]])
        assert item["function_name"] in snippet or item["file_path"] == "routes_onboarding.py"
