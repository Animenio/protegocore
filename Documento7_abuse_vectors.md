# Documento 7 - Abuse Vectors (AC-01..AC-12)

## Applicability Matrix

| AC-ID | Applicabile? | Surface in ProtegoCore | Mitigazione implementata | Test |
| --- | --- | --- | --- | --- |
| AC-01 | Yes | Idempotency race / TOCTOU | Unique idem + locking + barrier tests | tests/security/test_abuse_cases_doc7.py::test_ac01_race_condition |
| AC-02 | Yes | Rounding/overflow math | Integer-only + overflow guard | tests/security/test_abuse_cases_doc7.py::test_ac02_overflow_guard |
| AC-03 | Yes | Idempotency replay | Payload hash + conflict | tests/security/test_abuse_cases_doc7.py::test_ac03_replay |
| AC-04 | Yes | Merchant reference collision | Collision log + constraint check | tests/security/test_abuse_cases_doc7.py::test_ac04_merchant_ref_collision |
| AC-05 | No | Card/3DS flows | Out-of-scope (no card flows) | N/A |
| AC-06 | No | SMS toll fraud | Out-of-scope | N/A |
| AC-07 | No | AML/KYC identity | Out-of-scope | N/A |
| AC-08 | Yes | Input tampering | Server-side validation + logging | tests/security/test_abuse_cases_doc7.py::test_ac08_invalid_input |
| AC-09 | No | SIM swap | Out-of-scope | N/A |
| AC-10 | No | Chargeback abuse | Out-of-scope | N/A |
| AC-11 | No | Social engineering | Out-of-scope | N/A |
| AC-12 | Yes | Webhook spoofing | Signature placeholder + reject | tests/security/test_abuse_cases_doc7.py::test_ac12_webhook_spoofing |

## AC-01 — Race / TOCTOU
- **Meccanismo**: richieste concorrenti con stesso idempotency key.
- **Failure mode**: doppia creazione tx e doppio ledger.
- **Mitigazione**: unique idempotency + lock/transaction context; test con barrier.
- **Test**: `test_ac01_race_condition`.

## AC-02 — Rounding / Overflow
- **Meccanismo**: input estremi per causare overflow o rounding errato.
- **Failure mode**: perdita di centesimi o crash non deterministico.
- **Mitigazione**: integer-only + guard overflow in allocation.
- **Test**: `test_ac02_overflow_guard`.

## AC-03 — Idempotency Replay
- **Meccanismo**: replay con stessa key o payload mutato.
- **Failure mode**: doppio processing o data mismatch.
- **Mitigazione**: payload hash enforcement + conflict log.
- **Test**: `test_ac03_replay`.

## AC-04 — Merchant Reference Collision
- **Meccanismo**: riuso merchant_ref con amount diverso.
- **Failure mode**: riconciliazione ambigua / frodi mascherate.
- **Mitigazione**: collision log con anomaly_code, no block MVP.
- **Test**: `test_ac04_merchant_ref_collision`.

## AC-08 — Input Tampering
- **Meccanismo**: parametri manomessi (amount <=0, mcc fuori scope, merchant_ref corto).
- **Failure mode**: bypass gatekeeper o collisioni.
- **Mitigazione**: validazione server-side + logging.
- **Test**: `test_ac08_invalid_input`.

## AC-12 — Webhook Spoofing
- **Meccanismo**: callback falsificato per forzare APPROVED/REJECTED.
- **Failure mode**: transizioni illegittime.
- **Mitigazione**: placeholder verifica signature + reject.
- **Test**: `test_ac12_webhook_spoofing`.
