# SSOT_ProtegoCore_v1.0.1 (Stable) — 2026-01-08

## Unified Decision Table (D-01..D-08)

**Formula (integer-only)**

- Effective_BPS = max(Config.bps, 500)
- Alloc_B = (Amount * Effective_BPS + 5000) // 10000
- Alloc_A = Amount - Alloc_B

**D-01**: If Amount <= 0 → ERR_INVALID_AMOUNT  
**D-02**: If Idempotency-Key reused with payload mismatch → ERR_IDEMPOTENCY_CONFLICT  
**D-03**: If Idempotency-Key replay with same payload → MSG_REPLAY_SUCCESS  
**D-04**: If now_ms < cooldown_until_ms → RG_COOLDOWN_ACTIVE  
**D-05**: If monthly_spend + amount > monthly_limit → RG_LIMIT_EXCEEDED  
**D-06**: If MCC not in approved list → ERR_INVALID_MERCHANT  
**D-07**: If nudging triggered → OK_WITH_NUDGE (cooldown set for next tx)  
**D-08**: Otherwise → OK_APPROVED

## Canonical FSM

States: **PENDING**, **APPROVED**, **PARTIAL**, **REJECTED**, **TIMEOUT**, **ERROR**

```mermaid
stateDiagram-v2
    [*] --> PENDING
    PENDING --> APPROVED: PROVIDER_SUCCESS
    PENDING --> REJECTED: PROVIDER_FAIL
    PENDING --> TIMEOUT: POLL_EXPIRED
    APPROVED --> PARTIAL: SPLIT_FAIL_B
    TIMEOUT --> APPROVED: LATE_SUCCESS
    TIMEOUT --> REJECTED: LATE_FAIL
    PENDING --> ERROR: CRITICAL_ERROR
    APPROVED --> ERROR: CRITICAL_ERROR
    PARTIAL --> ERROR: CRITICAL_ERROR
    TIMEOUT --> ERROR: CRITICAL_ERROR
```

## Invariants (INV-G-01..INV-G-18)

INV-G-01 Integer-only money  
INV-G-02 Amount > 0  
INV-G-03 Idempotency deterministica  
INV-G-04 No side effects on block  
INV-G-05 Cooldown enforced  
INV-G-06 Conservation  
INV-G-07 Residual rule  
INV-G-08 Floor bps  
INV-G-09 HALF-UP integer  
INV-G-10 Double-entry  
INV-G-11 Atomic FSM+Ledger  
INV-G-12 No return to PENDING  
INV-G-13 TIMEOUT resolution only  
INV-G-14 Transit equals debts  
INV-G-15 PARTIAL creates debt  
INV-G-16 Recovery priority  
INV-G-17 Single active debt  
INV-G-18 Provider mock only

## Test Plan (UT / Prop / IT)

- UT: `tests/unit/test_gatekeeper_suite1_doc6.py`  
- UT: `tests/unit/test_behavioral_suite2_doc6.py`  
- UT/Prop: `tests/unit/test_allocation_suite3_doc6.py`  
- IT: `tests/integration/test_fsm_suite4_doc6.py`  
- IT: `tests/integration/test_partial_debt_suite5_doc6.py`  
- IT: `tests/integration/test_idempotency_suite6_doc6.py`  
- Security: `tests/security/test_abuse_cases_doc7.py`  
- SSOT Conformance: `tests/ssot/test_ssot_conformance.py`

## Appendix — Gaps & Next Hardening

- Real HMAC verification for webhooks (replace placeholder).
- External alerting for anomaly_code events.
- Formalized replay/audit response codes in API schema.
