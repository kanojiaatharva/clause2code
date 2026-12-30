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
