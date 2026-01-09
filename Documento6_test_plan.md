# Documento 6 - Test Plan Completo (v1.0.1)
This document is subordinate to SSOT_ProtegoCore_v1.0.1.md; in case of conflict, SSOT prevails.

## 1) Test Strategy & Infrastructure (L1/L2/L3)

- **L1 - Unit**: funzioni pure e invarianti matematiche (allocation, gatekeeper, behavioral). Nessuna dipendenza esterna.
- **L2 - Integration**: repository + FSM + orchestration con provider mock e SQLite in-memory.
- **L3 - System**: API-level con mock provider, idempotency e reconciliation end-to-end (opzionale).

## 2) CI Acceptance Criteria

1. `pytest` verde in modalità default (no servizi esterni).
2. Test deterministici (no sleep lunghi, clock fittizio o override timeout).
3. Traceability matrix aggiornata: INV-G → TC → file → livello.

## 3) Traceability Matrix (INV-G → Suite → TC range → livello)

| Invariante | Primary Suite | TC range | Livello |
| --- | --- | --- | --- |
| INV-G-01 | Allocation | TC-20..TC-28 | L1 |
| INV-G-02 | Gatekeeper | TC-02..TC-03 | L1 |
| INV-G-03 | Idempotency/Concurrency | TC-51..TC-58 | L2 |
| INV-G-04 | Gatekeeper | TC-02..TC-05 | L1 |
| INV-G-05 | Behavioral/Gatekeeper | TC-11..TC-12 | L1/L2 |
| INV-G-06 | Allocation | TC-26 | L1 |
| INV-G-07 | Allocation | TC-28 | L1 |
| INV-G-08 | Allocation | TC-21..TC-23 | L1 |
| INV-G-09 | Allocation | TC-22 | L1 |
| INV-G-10 | Ledger FSM | TC-31 | L2 |
| INV-G-11 | FSM/Idempotency | TC-55..TC-58 | L2 |
| INV-G-12 | Ledger FSM | TC-33 | L2 |
| INV-G-13 | Ledger FSM | TC-38..TC-39 | L2 |
| INV-G-14 | PARTIAL/Debt | TC-41 | L2 |
| INV-G-15 | PARTIAL/Debt | TC-41 | L2 |
| INV-G-16 | PARTIAL/Debt | TC-45..TC-46 | L2 |
| INV-G-17 | Gatekeeper | TC-08 | L1 |
| INV-G-18 | Ledger FSM | TC-40 | L2 |

## 4) Test Suites (TC principali)

### Suite 1 - Gatekeeper (tests/unit/test_gatekeeper_suite1_doc6.py)
- **TC-02/TC-03**: Pre: amount<=0. Action: process_deposit. Expect: reject + 0 writes. Inv: INV-G-02, INV-G-04.
- **TC-05**: Pre: gatekeeper throw. Action: fail-fast. Expect: no tx persisted. Inv: INV-G-04.
- **TC-08**: Pre: tx signed fields. Action: decision engine. Expect: fields unchanged. Inv: INV-G-17.

### Suite 2 - Behavioral (tests/unit/test_behavioral_suite2_doc6.py)
- **TC-11**: Pre: high risk signals. Action: evaluate_behavioral_risk. Expect: cooldown set. Inv: INV-G-05.
- **TC-12**: Pre: cooldown active. Action: process_deposit. Expect: reject + 0 writes. Inv: INV-G-05.
- **TC-13**: Pre: low risk signals. Action: evaluate_behavioral_risk. Expect: no cooldown. Inv: INV-G-05.

### Suite 3 - Allocation (tests/unit/test_allocation_suite3_doc6.py)
- **TC-20**: compute_split int-only. Expect: TypeError on float. Inv: INV-G-01.
- **TC-21/TC-23**: floor 5% bps enforced. Inv: INV-G-08.
- **TC-22**: half-up edge 5.5 → 6. Inv: INV-G-09.
- **TC-26**: property A+B=Total. Inv: INV-G-06.
- **TC-28**: golden rule A=Total−B. Inv: INV-G-07.

### Suite 4 - Ledger FSM (tests/integration/test_fsm_suite4_doc6.py)
- **TC-31**: PENDING+SUCCESS→APPROVED, double-entry balanced. Inv: INV-G-10.
- **TC-33**: no return to PENDING. Inv: INV-G-12.
- **TC-38/TC-39**: TIMEOUT late success/fail via reconciliation. Inv: INV-G-13.
- **TC-40**: ledger append-only (no update). Inv: INV-G-18.

### Suite 5 - PARTIAL/Debt (tests/integration/test_partial_debt_suite5_doc6.py)
- **TC-41**: A ok, B fail → PARTIAL + debt + transit residue. Inv: INV-G-14/15.
- **TC-45/TC-46**: NEXT_TX_TOPUP recovery marks RECOVERED. Inv: INV-G-16.
- **TC-47**: top-up rejection keeps debt ACTIVE. Inv: INV-G-16.

### Suite 6 - Idempotency/Concurrency (tests/integration/test_idempotency_suite6_doc6.py)
- **TC-51**: replay same payload → same tx_id and response snapshot. Inv: INV-G-03.
- **TC-53**: payload mismatch → conflict. Inv: INV-G-03.
- **TC-55**: concurrency race → 1 tx created. Inv: INV-G-11.
- **TC-58**: atomicity ledger write rollback. Inv: INV-G-11.
