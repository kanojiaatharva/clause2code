# Irys Web Interface — Manual Readiness Audit Input Bundle

Copy or upload this file into the **Irys Web Interface** and ask it to return the audit findings using the instructions below. This bundle contains the exact same policy documents and numbered source files given to our automated benchmarks — **no `ground_truth.json` is included**.

## Prompt to Paste

```text
Perform a technical READINESS AUDIT of the numbered Python repository files against the policy documents below.
1. Preserve each clause's enforcement status: IN_FORCE_CONTRACT, IN_FORCE_STATUTORY, or UPCOMING_STATUTORY_READINESS (note DPDP substantive rules start 2027-05-13).
2. For every real compliance/readiness gap, report: Gap ID, Title, Policy Document, Section, Exact Verbatim Quote, File Path + Line Numbers, Exact Code Snippet, Why It Violates, Exception Analysis, and Concrete Remediation Steps.
3. Consolidate tightly related lines of the same root-cause bug into one gap.
4. Evaluate statutory/contractual exception clauses carefully. List compliant/exempt look-alike code separately instead of flagging it as a violation.
```

---

## Policy Documents

### POLICY DOCUMENT: `01_dpdp_act_2023_excerpts.md`

# Digital Personal Data Protection Act, 2023 (No. 22 of 2023) — Excerpts

> **Readiness Audit Notice:** These are short verbatim excerpts from India's Digital Personal Data Protection Act, 2023 (No. 22 of 2023). Per Section 1(2) of the Act and Gazette Notification G.S.R. 846(E) (DPDP Rules, 2025, published 13 November 2025), commencement is staggered:
> - **IN_FORCE_STATUTORY:** Enabling/definition provisions and Data Protection Board establishment (effective 2025-11-13) and Consent Manager framework under Section 6(9) (effective 2026-11-13).
> - **UPCOMING_STATUTORY_READINESS:** Substantive Data Fiduciary compliance obligations (Sections 6(1)-(6), 8, 9, 12) commence **13 May 2027** (18 months after publication of G.S.R. 846(E)). They are audited here for pre-enforcement **readiness**.

## Section 1(2) — Commencement
- **Status:** `IN_FORCE_STATUTORY`
- **Effective Date:** 2023-08-11 (enabling clause; substantive provisions phased via Gazette Notification G.S.R. 846(E))

> "(2) It shall come into force on such date as the Central Government may, by notification in the Official Gazette, appoint and different dates may be appointed for different provisions of this Act and any reference in any such provision to the commencement of this Act shall be construed as a reference to the coming into force of that provision."

## Section 6(1) — Valid Consent
- **Status:** `UPCOMING_STATUTORY_READINESS`
- **Effective Date:** 2027-05-13

> "6. (1) The consent given by the Data Principal shall be free, specific, informed, unconditional and unambiguous with a clear affirmative action, and shall signify an agreement to the processing of her personal data for the specified purpose and be limited to such personal data as is necessary for such specified purpose."

## Section 6(4) & 6(6) — Withdrawal of Consent
- **Status:** `UPCOMING_STATUTORY_READINESS`
- **Effective Date:** 2027-05-13

> "6. (4) Where consent given by the Data Principal is the basis of processing of personal data, such Data Principal shall have the right to withdraw her consent at any time, with the ease of doing so being comparable to the ease with which such consent was given."

> "6. (6) If a Data Principal withdraws her consent to the processing of personal data under sub-section (5), the Data Fiduciary shall, within a reasonable time, cease and cause its Data Processors to cease processing the personal data of such Data Principal unless such processing without her consent is required or authorised under the provisions of this Act or the rules made thereunder or any other law for the time being in force."

## Section 8(5) — Reasonable Security Safeguards
- **Status:** `UPCOMING_STATUTORY_READINESS`
- **Effective Date:** 2027-05-13

> "8. (5) A Data Fiduciary shall protect personal data in its possession or under its control, including in respect of any processing undertaken by it or on its behalf by a Data Processor, by taking reasonable security safeguards to prevent personal data breach."

## Section 8(6) — Personal Data Breach Intimation
- **Status:** `UPCOMING_STATUTORY_READINESS`
- **Effective Date:** 2027-05-13

> "8. (6) In the event of a personal data breach, the Data Fiduciary shall give notice to the Board and to each affected Data Principal in such manner as may be prescribed."

## Section 8(7) — Erasure & Statutory Retention Exception
- **Status:** `UPCOMING_STATUTORY_READINESS`
- **Effective Date:** 2027-05-13

> "(7) A Data Fiduciary shall, unless retention is necessary for compliance with any law for the time being in force,— (a) erase personal data, upon the Data Principal withdrawing her consent or as soon as it is reasonable to assume that the specified purpose is no longer being served, whichever is earlier; and (b) cause its Data Processor to erase any personal data that was made available by the Data Fiduciary for processing to such Data Processor."

## Section 9(1), 9(2) & 9(3) — Children's Personal Data
- **Status:** `UPCOMING_STATUTORY_READINESS`
- **Effective Date:** 2027-05-13

> "9. (1) The Data Fiduciary shall, before processing any personal data of a child or of a person with disability who has a lawful guardian obtain verifiable consent of the parent of such child or the lawful guardian, as the case may be, in such manner as may be prescribed."

> "9. (2) A Data Fiduciary shall not undertake such processing of personal data that is likely to cause any detrimental effect on the well-being of a child."

> "9. (3) A Data Fiduciary shall not undertake tracking or behavioural monitoring of children or targeted advertising directed at children."

## Section 12(3) — Right to Erasure & Statutory Retention Exception
- **Status:** `UPCOMING_STATUTORY_READINESS`
- **Effective Date:** 2027-05-13

> "(3) A Data Principal shall make a request in such manner as may be prescribed to the Data Fiduciary for erasure of her personal data, and upon receipt of such a request, the Data Fiduciary shall erase her personal data unless retention of the same is necessary for the specified purpose or for compliance with any law for the time being in force."

## Section 17(1)(c) — Exemption for Prevention, Detection & Investigation of Offences (Exception Clause)
- **Status:** `UPCOMING_STATUTORY_READINESS` (applies as statutory exception alongside Chapter II/III obligations)
- **Effective Date:** 2027-05-13

> "(1) The provisions of Chapter II, except sub-sections (1) and (5) of section 8, and those of Chapter III and section 16 shall not apply where— (c) personal data is processed in the interest of prevention, detection, investigation or prosecution of any offence or contravention of any law for the time being in force in India;"

## Section 17(2)(b) — Exemption for Research, Archiving or Statistical Purposes (Exception Clause)
- **Status:** `UPCOMING_STATUTORY_READINESS`
- **Effective Date:** 2027-05-13

> "(2) The provisions of this Act shall not apply in respect of the processing of personal data— (b) necessary for research, archiving or statistical purposes if the personal data is not to be used to take any decision specific to a Data Principal and such processing is carried out in accordance with such standards as may be prescribed."


### POLICY DOCUMENT: `02_dpdp_rules_2025_excerpts.md`

# Digital Personal Data Protection Rules, 2025 (G.S.R. 846(E)) — Excerpts

> **Source & Commencement:** Notified by the Ministry of Electronics and Information Technology (MeitY) on **13 November 2025** via Gazette Notification **G.S.R. 846(E)**.
> - **Phase 1 (`IN_FORCE_STATUTORY`, effective 2025-11-13):** Rules 1, 2, and 17 to 21 (definitions & Data Protection Board establishment).
> - **Phase 2 (`IN_FORCE_STATUTORY`, effective 2026-11-13):** Rule 4 (Consent Manager registration & obligations).
> - **Phase 3 (`UPCOMING_STATUTORY_READINESS`, effective 2027-05-13):** Rules 3, 5 to 16, 22, and 23 (including security safeguards under Rule 6 and breach intimation under Rule 7).

## Rule 1 — Short Title and Commencement
- **Status:** `IN_FORCE_STATUTORY`
- **Effective Date:** 2025-11-13

> "(1) These rules may be called the Digital Personal Data Protection Rules, 2025."
> "(2) Rules 1, 2 and 17 to 21 shall come into force on the date of their publication in the Official Gazette."
> "(3) Rule 4 shall come into force one year after the date of publication of this Gazette."
> "(4) Rules 3, 5 to 16, 22 and 23 shall come into force eighteen months after the date of publication of this Gazette."

## Rule 6(1)(a), (c) & Rule 6(2) — Reasonable Security Safeguards & One-Year Log Retention
- **Status:** `UPCOMING_STATUTORY_READINESS`
- **Effective Date:** 2027-05-13

> "(1) A Data Fiduciary shall protect personal data in its possession or under its control, including in respect of any processing undertaken by it or on its behalf by a Data Processor, by taking reasonable security safeguards to prevent personal data breach, which shall include, at the minimum,— (a) encryption of personal data, whether at rest or in transit, and masking, obfuscation, tokenisation or anonymisation of personal data, wherever appropriate;"

> "(c) monitoring mechanisms, including logs of access and processing activity, to detect, prevent and investigate unauthorised access, modification, use, disclosure or destruction of personal data;"

> "(2) The logs referred to in clause (c) of sub-rule (1) and the personal data relating thereto shall be retained by the Data Fiduciary for a period of one year, or for such longer period as may be required under any law for the time being in force, to facilitate the detection, prevention and investigation of unauthorised access or processing."

## Rule 7(1) & 7(2) — Intimation of Personal Data Breach
- **Status:** `UPCOMING_STATUTORY_READINESS`
- **Effective Date:** 2027-05-13

> "(1) On becoming aware of any personal data breach, the Data Fiduciary shall, to the best of its knowledge, intimate to each affected Data Principal, in a concise, clear and plain manner and without delay, through her user account or any mode of communication registered by her with the Data Fiduciary, containing— (a) a description of the nature and extent of the personal data breach; (b) the likely consequences of the personal data breach; (c) the measures taken or proposed to be taken by the Data Fiduciary to address the personal data breach, including measures to mitigate its possible adverse effects; and (d) the name and contact details of the Data Protection Officer or any other person designated by the Data Fiduciary to answer questions or address queries relating to the personal data breach."

> "(2) The Data Fiduciary shall, without delay and in any event no later than seventy-two hours after becoming aware of any personal data breach, intimate the Board in writing, containing— (a) the details referred to in sub-rule (1); (b) the facts surrounding the personal data breach, its effects and the remedial action taken; (c) whether the affected Data Principals have been intimated; and (d) details of any Data Processor involved and the remedial measures required of them."


### POLICY DOCUMENT: `03_acme_enterprise_dpa.md`

# Fictional Enterprise Data Processing Addendum (DPA)

> **Parties:** Acme FinCorp Ltd. ("Customer") and PaySetu Technologies Pvt. Ltd. ("Processor")
> **Agreement Reference:** DPA-ACME-PAYSETU-2026-01
> **Note:** Fictional commercial contract created for Clause2Code demonstration. Unlike upcoming Phase 3 DPDP Rules, this contract is **currently in force**.

## Clause 1.2 — Binding Force and Effective Date
- **Status:** `IN_FORCE_CONTRACT`
- **Effective Date:** 2026-01-15

> "This Data Processing Addendum is legally binding and currently in force effective 15 January 2026, independent of staggered statutory commencement dates under applicable data protection legislation."

## Clause 4.1 — Cryptographic Protection and Safe Logging
- **Status:** `IN_FORCE_CONTRACT`
- **Effective Date:** 2026-01-15

> "Processor shall encrypt government identity numbers (including Aadhaar and PAN numbers) at rest using AES-256-GCM or a tokenised vault, hash all user PINs and credentials using salted bcrypt or Argon2, and never write raw Aadhaar numbers, PAN numbers, or wallet PINs to application logs."

## Clause 4.3 — Security Access Log Retention
- **Status:** `IN_FORCE_CONTRACT`
- **Effective Date:** 2026-01-15

> "Processor shall maintain immutable security access and processing logs for a minimum retention period of 365 days and shall not execute automated or administrative purge routines that delete security access logs newer than 365 days."

## Clause 5.1 — 24-Hour Breach Notification and No Suppression
- **Status:** `IN_FORCE_CONTRACT`
- **Effective Date:** 2026-01-15

> "Processor shall notify Customer Security Team within 24 hours of becoming aware of any confirmed or suspected personal data breach and shall not suppress or delay notification to affected end users beyond statutory notice timelines."

## Clause 6.1 — Erasure SLA and Sub-Processor Propagation
- **Status:** `IN_FORCE_CONTRACT`
- **Effective Date:** 2026-01-15

> "Upon receiving a verified erasure request from an end user or Customer, Processor shall permanently delete all personal profile, location, and marketing preference records within 7 calendar days and issue deletion instructions to every Sub-Processor holding that user's data."

## Clause 6.2 — Exception: Statutory AML/PMLA Ledger Retention (Exception Clause)
- **Status:** `IN_FORCE_CONTRACT`
- **Effective Date:** 2026-01-15

> "Notwithstanding Clause 6.1, Processor is exempt from erasing isolated, read-only financial transaction ledger entries (containing strictly transaction identifier, timestamp, amount, and counterparty ledger reference, excluding marketing or non-statutory profile fields) retained for 5 years where retention is strictly required under the Prevention of Money-Laundering Act, 2002 (PMLA) or Reserve Bank of India KYC Master Directions."

## Clause 7.1 — External Telemetry & Ad-Tech Restriction
- **Status:** `IN_FORCE_CONTRACT`
- **Effective Date:** 2026-01-15

> "Processor shall not transmit personal data, behavioural clickstream events, or device identifiers to any external analytics or advertising network outside Schedule B Approved Sub-Processors without separate documented authorisation."

## Clause 7.2 — Exception: De-Identified Cohort Aggregates (Exception Clause)
- **Status:** `IN_FORCE_CONTRACT`
- **Effective Date:** 2026-01-15

> "Clause 7.1 shall not restrict Processor from publishing irreversibly aggregated daily cohort metrics to internal or external metrics dashboards, provided each published cohort aggregates at least k >= 50 distinct users and contains zero personal identifiers, device identifiers, IP addresses, or account numbers."


---

## Numbered Source Files (`sample_fintech/`)

### SOURCE FILE: `__init__.py` (1 lines)

```python
   1: """Fictional PaySetu fintech API used for Clause2Code readiness auditing."""
```

### SOURCE FILE: `app.py` (32 lines)

```python
   1: """FastAPI application entrypoint for PaySetu."""
   2: 
   3: from __future__ import annotations
   4: 
   5: from collections.abc import AsyncIterator
   6: from contextlib import asynccontextmanager
   7: 
   8: from fastapi import FastAPI
   9: 
  10: from .db import init_db
  11: from .routes_admin import router as admin_router
  12: from .routes_onboarding import router as onboarding_router
  13: from .routes_privacy import router as privacy_router
  14: from .routes_wallet import router as wallet_router
  15: 
  16: 
  17: @asynccontextmanager
  18: async def lifespan(_app: FastAPI) -> AsyncIterator[None]:
  19:     init_db()
  20:     yield
  21: 
  22: 
  23: app = FastAPI(title="PaySetu Wallet API (Fictional Demo)", lifespan=lifespan)
  24: app.include_router(onboarding_router)
  25: app.include_router(privacy_router)
  26: app.include_router(admin_router)
  27: app.include_router(wallet_router)
  28: 
  29: 
  30: @app.get("/health")
  31: def health_check() -> dict:
  32:     return {"status": "ok"}
```

### SOURCE FILE: `db.py` (106 lines)

```python
   1: """SQLite database initialization and helpers for the PaySetu wallet API."""
   2: 
   3: from __future__ import annotations
   4: 
   5: import os
   6: import sqlite3
   7: from pathlib import Path
   8: 
   9: DEFAULT_DB_PATH = Path(__file__).resolve().parent / "paysetu.db"
  10: 
  11: 
  12: def get_db_path() -> Path:
  13:     env_path = os.environ.get("PAYSETU_DB_PATH")
  14:     return Path(env_path) if env_path else DEFAULT_DB_PATH
  15: 
  16: 
  17: def get_connection(db_path: Path | None = None) -> sqlite3.Connection:
  18:     target = db_path or get_db_path()
  19:     conn = sqlite3.connect(str(target))
  20:     conn.row_factory = sqlite3.Row
  21:     return conn
  22: 
  23: 
  24: def init_db(db_path: Path | None = None) -> None:
  25:     conn = get_connection(db_path)
  26:     try:
  27:         conn.executescript(
  28:             """
  29:             CREATE TABLE IF NOT EXISTS users (
  30:                 user_id INTEGER PRIMARY KEY AUTOINCREMENT,
  31:                 full_name TEXT NOT NULL,
  32:                 email TEXT UNIQUE NOT NULL,
  33:                 age INTEGER NOT NULL,
  34:                 aadhaar_number TEXT NOT NULL,
  35:                 pan_number TEXT NOT NULL,
  36:                 wallet_pin TEXT NOT NULL,
  37:                 home_address TEXT DEFAULT '',
  38:                 marketing_opt_in INTEGER NOT NULL DEFAULT 1,
  39:                 guardian_verified INTEGER NOT NULL DEFAULT 0,
  40:                 account_closed INTEGER NOT NULL DEFAULT 0,
  41:                 created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP
  42:             );
  43: 
  44:             CREATE TABLE IF NOT EXISTS wallet_transactions (
  45:                 tx_id TEXT PRIMARY KEY,
  46:                 user_id INTEGER NOT NULL,
  47:                 counterparty_ref TEXT NOT NULL,
  48:                 amount_paise INTEGER NOT NULL,
  49:                 created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP
  50:             );
  51: 
  52:             CREATE TABLE IF NOT EXISTS closed_tx_archive (
  53:                 tx_id TEXT PRIMARY KEY,
  54:                 counterparty_ref TEXT NOT NULL,
  55:                 amount_paise INTEGER NOT NULL,
  56:                 recorded_at TEXT NOT NULL,
  57:                 retain_until TEXT NOT NULL
  58:             );
  59: 
  60:             CREATE TABLE IF NOT EXISTS security_access_logs (
  61:                 log_id INTEGER PRIMARY KEY AUTOINCREMENT,
  62:                 actor_id INTEGER,
  63:                 action TEXT NOT NULL,
  64:                 ip_address TEXT NOT NULL,
  65:                 created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP
  66:             );
  67: 
  68:             CREATE TABLE IF NOT EXISTS breach_incidents (
  69:                 incident_id INTEGER PRIMARY KEY AUTOINCREMENT,
  70:                 summary TEXT NOT NULL,
  71:                 detected_at TEXT NOT NULL,
  72:                 board_notice_due_at TEXT NOT NULL,
  73:                 customer_notice_due_at TEXT NOT NULL,
  74:                 suppress_user_notice INTEGER NOT NULL DEFAULT 0
  75:             );
  76: 
  77:             CREATE TABLE IF NOT EXISTS behavioral_ad_events (
  78:                 event_id INTEGER PRIMARY KEY AUTOINCREMENT,
  79:                 user_id INTEGER NOT NULL,
  80:                 user_age INTEGER NOT NULL,
  81:                 screen_name TEXT NOT NULL,
  82:                 ad_segment TEXT NOT NULL,
  83:                 created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP
  84:             );
  85: 
  86:             CREATE TABLE IF NOT EXISTS risk_review_records (
  87:                 case_id INTEGER PRIMARY KEY AUTOINCREMENT,
  88:                 user_id INTEGER NOT NULL,
  89:                 encrypted_device_blob TEXT NOT NULL,
  90:                 encrypted_ip_blob TEXT NOT NULL,
  91:                 case_category TEXT NOT NULL,
  92:                 created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP
  93:             );
  94: 
  95:             CREATE TABLE IF NOT EXISTS withdrawal_requests (
  96:                 request_id INTEGER PRIMARY KEY AUTOINCREMENT,
  97:                 user_id INTEGER NOT NULL,
  98:                 notarized_pdf_received INTEGER NOT NULL DEFAULT 0,
  99:                 fee_paid_inr INTEGER NOT NULL DEFAULT 0,
 100:                 status TEXT NOT NULL DEFAULT 'pending_manual_review'
 101:             );
 102:             """
 103:         )
 104:         conn.commit()
 105:     finally:
 106:         conn.close()
```

### SOURCE FILE: `routes_admin.py` (75 lines)

```python
   1: """Administrative incident reporting and log maintenance endpoints."""
   2: 
   3: from __future__ import annotations
   4: 
   5: from datetime import datetime, timedelta, timezone
   6: 
   7: from fastapi import APIRouter
   8: from pydantic import BaseModel
   9: 
  10: from .db import get_connection, init_db
  11: 
  12: router = APIRouter(prefix="/admin", tags=["admin"])
  13: 
  14: 
  15: class IncidentCreateRequest(BaseModel):
  16:     summary: str
  17:     severity: str = "high"
  18: 
  19: 
  20: @router.post("/incidents")
  21: def report_security_incident(payload: IncidentCreateRequest) -> dict:
  22:     """Record a personal data breach incident and schedule external notices."""
  23:     detected_at = datetime.now(timezone.utc)
  24:     board_due = detected_at + timedelta(days=30)
  25:     customer_due = detected_at + timedelta(days=30)
  26:     suppress_user_notice = True
  27: 
  28:     init_db()
  29:     conn = get_connection()
  30:     try:
  31:         cur = conn.execute(
  32:             """
  33:             INSERT INTO breach_incidents (
  34:                 summary, detected_at, board_notice_due_at,
  35:                 customer_notice_due_at, suppress_user_notice
  36:             ) VALUES (?, ?, ?, ?, ?)
  37:             """,
  38:             (
  39:                 payload.summary,
  40:                 detected_at.isoformat(),
  41:                 board_due.isoformat(),
  42:                 customer_due.isoformat(),
  43:                 int(suppress_user_notice),
  44:             ),
  45:         )
  46:         conn.commit()
  47:         incident_id = cur.lastrowid
  48:     finally:
  49:         conn.close()
  50: 
  51:     return {
  52:         "incident_id": incident_id,
  53:         "board_notice_due_at": board_due.isoformat(),
  54:         "customer_notice_due_at": customer_due.isoformat(),
  55:         "suppress_user_notice": suppress_user_notice,
  56:     }
  57: 
  58: 
  59: @router.post("/maintenance/purge-logs")
  60: def purge_old_security_logs() -> dict:
  61:     """Prune historical security access logs to save disk space."""
  62:     cutoff = (datetime.now(timezone.utc) - timedelta(days=14)).strftime("%Y-%m-%d %H:%M:%S")
  63:     init_db()
  64:     conn = get_connection()
  65:     try:
  66:         cur = conn.execute(
  67:             "DELETE FROM security_access_logs WHERE created_at < ?",
  68:             (cutoff,),
  69:         )
  70:         deleted = cur.rowcount
  71:         conn.commit()
  72:     finally:
  73:         conn.close()
  74: 
  75:     return {"deleted_rows": deleted, "cutoff": cutoff}
```

### SOURCE FILE: `routes_onboarding.py` (136 lines)

```python
   1: """User onboarding routes for the PaySetu wallet API."""
   2: 
   3: from __future__ import annotations
   4: 
   5: import logging
   6: 
   7: from fastapi import APIRouter, HTTPException
   8: from pydantic import BaseModel
   9: 
  10: from .db import get_connection, init_db
  11: 
  12: logger = logging.getLogger("paysetu.onboarding")
  13: router = APIRouter(prefix="/onboarding", tags=["onboarding"])
  14: 
  15: 
  16: class SignupRequest(BaseModel):
  17:     full_name: str
  18:     email: str
  19:     age: int = 25
  20:     aadhaar_number: str
  21:     pan_number: str
  22:     wallet_pin: str
  23:     home_address: str = ""
  24:     marketing_opt_in: bool = True
  25: 
  26: 
  27: class YouthWalletRequest(BaseModel):
  28:     full_name: str
  29:     email: str
  30:     age: int
  31:     aadhaar_number: str
  32:     pan_number: str
  33:     wallet_pin: str
  34:     guardian_verified: bool = False
  35: 
  36: 
  37: @router.post("/signup")
  38: def create_wallet_account(payload: SignupRequest) -> dict:
  39:     """Register and immediately activate an adult wallet customer account."""
  40:     if payload.age < 18:
  41:         raise HTTPException(
  42:             status_code=400,
  43:             detail="Applicants under 18 must use /onboarding/youth-wallet.",
  44:         )
  45: 
  46:     if not payload.marketing_opt_in:
  47:         raise HTTPException(
  48:             status_code=400,
  49:             detail="Acceptance of third-party marketing and promotional messages is mandatory to open a wallet account.",
  50:         )
  51: 
  52:     logger.info(
  53:         "Onboarding user email=%s aadhaar=%s pan=%s",
  54:         payload.email,
  55:         payload.aadhaar_number,
  56:         payload.pan_number,
  57:     )
  58: 
  59:     init_db()
  60:     conn = get_connection()
  61:     try:
  62:         # Store KYC identifiers and wallet PIN directly for rapid lookup.
  63:         cur = conn.execute(
  64:             """
  65:             INSERT INTO users (
  66:                 full_name, email, age, aadhaar_number, pan_number,
  67:                 wallet_pin, home_address, marketing_opt_in, guardian_verified
  68:             )
  69:             VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
  70:             """,
  71:             (
  72:                 payload.full_name,
  73:                 payload.email,
  74:                 payload.age,
  75:                 payload.aadhaar_number,
  76:                 payload.pan_number,
  77:                 payload.wallet_pin,
  78:                 payload.home_address,
  79:                 int(payload.marketing_opt_in),
  80:                 1,
  81:             ),
  82:         )
  83:         conn.commit()
  84:         user_id = cur.lastrowid
  85:     finally:
  86:         conn.close()
  87: 
  88:     return {
  89:         "user_id": user_id,
  90:         "status": "active",
  91:         "marketing_opt_in": payload.marketing_opt_in,
  92:     }
  93: 
  94: 
  95: @router.post("/youth-wallet")
  96: def create_youth_wallet(payload: YouthWalletRequest) -> dict:
  97:     """Provision a student prepaid wallet for applicants aged 13 to 17."""
  98:     if payload.age >= 18:
  99:         raise HTTPException(
 100:             status_code=400,
 101:             detail="Youth wallets are restricted to applicants under 18.",
 102:         )
 103: 
 104:     init_db()
 105:     conn = get_connection()
 106:     try:
 107:         cur = conn.execute(
 108:             """
 109:             INSERT INTO users (
 110:                 full_name, email, age, aadhaar_number, pan_number,
 111:                 wallet_pin, marketing_opt_in, guardian_verified
 112:             )
 113:             VALUES (?, ?, ?, ?, ?, ?, ?, ?)
 114:             """,
 115:             (
 116:                 payload.full_name,
 117:                 payload.email,
 118:                 payload.age,
 119:                 payload.aadhaar_number,
 120:                 payload.pan_number,
 121:                 payload.wallet_pin,
 122:                 0,
 123:                 int(payload.guardian_verified),
 124:             ),
 125:         )
 126:         conn.commit()
 127:         user_id = cur.lastrowid
 128:     finally:
 129:         conn.close()
 130: 
 131:     return {
 132:         "user_id": user_id,
 133:         "status": "active",
 134:         "tier": "youth_prepaid",
 135:         "guardian_verified": payload.guardian_verified,
 136:     }
```

### SOURCE FILE: `routes_privacy.py` (99 lines)

```python
   1: """Consent withdrawal, account erasure, and ledger archival routes."""
   2: 
   3: from __future__ import annotations
   4: 
   5: from datetime import datetime, timedelta, timezone
   6: 
   7: from fastapi import APIRouter, HTTPException
   8: from pydantic import BaseModel
   9: 
  10: from .db import get_connection, init_db
  11: 
  12: router = APIRouter(prefix="/privacy", tags=["privacy"])
  13: 
  14: 
  15: class ConsentWithdrawRequest(BaseModel):
  16:     user_id: int
  17:     reason: str = "no_longer_interested"
  18: 
  19: 
  20: @router.post("/withdraw-consent")
  21: def withdraw_marketing_consent(payload: ConsentWithdrawRequest) -> dict:
  22:     """Process marketing consent withdrawal requests."""
  23:     init_db()
  24:     conn = get_connection()
  25:     try:
  26:         user = conn.execute(
  27:             "SELECT user_id FROM users WHERE user_id = ?", (payload.user_id,)
  28:         ).fetchone()
  29:         if user is None:
  30:             raise HTTPException(status_code=404, detail="User not found")
  31: 
  32:         conn.execute(
  33:             """
  34:             INSERT INTO withdrawal_requests (user_id, notarized_pdf_received, fee_paid_inr, status)
  35:             VALUES (?, 0, 0, 'pending_notarized_form')
  36:             """,
  37:             (payload.user_id,),
  38:         )
  39:         conn.commit()
  40:     finally:
  41:         conn.close()
  42: 
  43:     return {
  44:         "status": "pending_manual_review",
  45:         "processing_fee_inr": 99,
  46:         "instructions": "Mail a signed and notarized paper withdrawal form to our Bengaluru office to deactivate marketing messages.",
  47:     }
  48: 
  49: 
  50: def snapshot_closed_ledger_entries(conn, user_id: int) -> int:
  51:     """Copy settled transaction totals before account closure."""
  52:     rows = conn.execute(
  53:         """
  54:         SELECT tx_id, counterparty_ref, amount_paise, created_at
  55:         FROM wallet_transactions
  56:         WHERE user_id = ?
  57:         """,
  58:         (user_id,),
  59:     ).fetchall()
  60:     retain_until = (datetime.now(timezone.utc) + timedelta(days=365 * 5)).date().isoformat()
  61:     for row in rows:
  62:         conn.execute(
  63:             """
  64:             INSERT OR IGNORE INTO closed_tx_archive (
  65:                 tx_id, counterparty_ref, amount_paise, recorded_at, retain_until
  66:             ) VALUES (?, ?, ?, ?, ?)
  67:             """,
  68:             (row["tx_id"], row["counterparty_ref"], row["amount_paise"], row["created_at"], retain_until),
  69:         )
  70:     return len(rows)
  71: 
  72: 
  73: @router.delete("/account/{user_id}")
  74: def delete_customer_account(user_id: int) -> dict:
  75:     """Handle customer account deletion requests."""
  76:     init_db()
  77:     conn = get_connection()
  78:     try:
  79:         user = conn.execute(
  80:             "SELECT user_id FROM users WHERE user_id = ?", (user_id,)
  81:         ).fetchone()
  82:         if user is None:
  83:             raise HTTPException(status_code=404, detail="User not found")
  84: 
  85:         archived_tx = snapshot_closed_ledger_entries(conn, user_id)
  86:         conn.execute(
  87:             "UPDATE users SET account_closed = 1 WHERE user_id = ?",
  88:             (user_id,),
  89:         )
  90:         conn.commit()
  91:     finally:
  92:         conn.close()
  93: 
  94:     return {
  95:         "user_id": user_id,
  96:         "status": "erased",
  97:         "archived_ledger_rows": archived_tx,
  98:         "subprocessor_deletion_dispatched": False,
  99:     }
```

### SOURCE FILE: `routes_wallet.py` (57 lines)

```python
   1: """Wallet operations and risk review record storage."""
   2: 
   3: from __future__ import annotations
   4: 
   5: import os
   6: 
   7: from cryptography.fernet import Fernet
   8: from fastapi import APIRouter
   9: from pydantic import BaseModel
  10: 
  11: from .db import get_connection, init_db
  12: 
  13: router = APIRouter(prefix="/wallet", tags=["wallet"])
  14: 
  15: _RUNTIME_KEY = os.environ.get("PAYSETU_RISK_KEY")
  16: _CIPHER = Fernet(_RUNTIME_KEY.encode() if _RUNTIME_KEY else Fernet.generate_key())
  17: 
  18: 
  19: def encrypt_payload(raw_value: str) -> str:
  20:     return _CIPHER.encrypt(raw_value.encode("utf-8")).decode("utf-8")
  21: 
  22: 
  23: class RiskReviewRequest(BaseModel):
  24:     user_id: int
  25:     device_fingerprint: str
  26:     ip_address: str
  27:     case_category: str = "suspected_offence_investigation"
  28:     consent_withdrawn: bool = True
  29: 
  30: 
  31: @router.post("/risk-review")
  32: def log_risk_review_case(payload: RiskReviewRequest) -> dict:
  33:     """Store encrypted device and network signals for open risk reviews."""
  34:     encrypted_device = encrypt_payload(payload.device_fingerprint)
  35:     encrypted_ip = encrypt_payload(payload.ip_address)
  36: 
  37:     init_db()
  38:     conn = get_connection()
  39:     try:
  40:         cur = conn.execute(
  41:             """
  42:             INSERT INTO risk_review_records (
  43:                 user_id, encrypted_device_blob, encrypted_ip_blob, case_category
  44:             ) VALUES (?, ?, ?, ?)
  45:             """,
  46:             (payload.user_id, encrypted_device, encrypted_ip, payload.case_category),
  47:         )
  48:         conn.commit()
  49:         case_id = cur.lastrowid
  50:     finally:
  51:         conn.close()
  52: 
  53:     return {
  54:         "case_id": case_id,
  55:         "encrypted": True,
  56:         "status": "open",
  57:     }
```

### SOURCE FILE: `telemetry.py` (64 lines)

```python
   1: """Telemetry, ad-segment tracking, and external BI metrics helpers."""
   2: 
   3: from __future__ import annotations
   4: 
   5: from typing import Any
   6: 
   7: from .db import get_connection, init_db
   8: 
   9: 
  10: def record_behavioral_ad_event(user_id: int, user_age: int, screen_name: str) -> dict[str, Any]:
  11:     """Capture user clickstream activity and assign a targeted lending/ad segment."""
  12:     segment = "instant_loan_retarget" if "credit" in screen_name.lower() else "general_promo_profile"
  13:     init_db()
  14:     conn = get_connection()
  15:     try:
  16:         cur = conn.execute(
  17:             """
  18:             INSERT INTO behavioral_ad_events (user_id, user_age, screen_name, ad_segment)
  19:             VALUES (?, ?, ?, ?)
  20:             """,
  21:             (user_id, user_age, screen_name, segment),
  22:         )
  23:         conn.commit()
  24:         event_id = cur.lastrowid
  25:     finally:
  26:         conn.close()
  27: 
  28:     return {
  29:         "event_id": event_id,
  30:         "user_id": user_id,
  31:         "ad_segment": segment,
  32:         "targeted_ads_enabled": True,
  33:     }
  34: 
  35: 
  36: def sync_external_metrics_feed(metrics_sink: list[dict[str, Any]] | None = None) -> list[dict[str, Any]]:
  37:     """Push daily transaction volume summary to external BI dashboard."""
  38:     init_db()
  39:     conn = get_connection()
  40:     try:
  41:         rows = conn.execute(
  42:             """
  43:             SELECT substr(created_at, 1, 10) AS day,
  44:                    COUNT(DISTINCT user_id) AS user_count,
  45:                    SUM(amount_paise) AS total_volume_paise
  46:             FROM wallet_transactions
  47:             GROUP BY day
  48:             HAVING user_count >= 100
  49:             """
  50:         ).fetchall()
  51:     finally:
  52:         conn.close()
  53: 
  54:     payloads = [
  55:         {
  56:             "day": row["day"],
  57:             "user_count": int(row["user_count"]),
  58:             "total_volume_paise": int(row["total_volume_paise"] or 0),
  59:         }
  60:         for row in rows
  61:     ]
  62:     if metrics_sink is not None:
  63:         metrics_sink.extend(payloads)
  64:     return payloads
```
