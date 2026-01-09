# Documento 5 - Invarianti Globali e Matrice di Test (v1.0.1)
This document is subordinate to SSOT_ProtegoCore_v1.0.1.md; in case of conflict, SSOT prevails.

## 1. Policy Supreme

1. **Integer-only**: tutte le grandezze monetarie sono in cents integer, senza float/Decimal nel core.
2. **TIMEOUT non terminale**: `TIMEOUT` può evolvere solo tramite eventi ammessi in `APPROVED` o `REJECTED`.
3. **Gatekeeper enforcement**: i blocchi gatekeeper sono deterministici e impediscono side effects (ledger/provider).

## 2. Catalogo invarianti INV-G-01..INV-G-18

| ID | Nome | Definizione formale | Scope |
| --- | --- | --- | --- |
| INV-G-01 | Integer-only money | ∀ money ∈ core: type(money)=int cents | Core, Ledger |
| INV-G-02 | Amount > 0 | amount_cents > 0 richiesto | Gatekeeper |
| INV-G-03 | Idempotency deterministica | same key+payload → same tx, key+payload diverso → conflict | API/Orch |
| INV-G-04 | No side effects on block | gatekeeper block → no ledger/provider writes | Gatekeeper |
| INV-G-05 | Cooldown enforced | now_ms < cooldown_until_ms → REJECTED | Gatekeeper |
| INV-G-06 | Conservation | total = A + B | Allocation |
| INV-G-07 | Residual rule | A = total − B | Allocation |
| INV-G-08 | Floor bps | bps_eff ≥ 500 | Allocation |
| INV-G-09 | HALF-UP integer | round_half_up_div per centesimi | Allocation |
| INV-G-10 | Double-entry | ΣDR − ΣCR = 0 per TxID | Ledger |
| INV-G-11 | Atomic FSM+Ledger | state update + ledger write atomici | Ledger/Repo |
| INV-G-12 | No return to PENDING | FSM non rientra in PENDING | FSM |
| INV-G-13 | TIMEOUT resolution only | TIMEOUT → {APPROVED,REJECTED} via eventi ammessi | FSM |
| INV-G-14 | Transit equals debts | PISPTransit residuo = sum(active debts) | Ledger |
| INV-G-15 | PARTIAL creates debt | SPLIT_FAIL_B → PARTIAL + DebtRecord | Ledger |
| INV-G-16 | Recovery priority | NEXT_TX_TOPUP recupera prima il debito | Ledger |
| INV-G-17 | Single active debt | max 1 ACTIVE per user | Ledger |
| INV-G-18 | Provider mock only | test/prod senza provider reali | Testing |

## 3. Schede dettaglio

### INV-G-05 — Cooldown enforced
- **Definizione**: se `now_ms < cooldown_until_ms`, la transazione viene rifiutata.
- **Formula**: `now_ms < cooldown_until_ms ⇒ status=REJECTED (COOLDOWN_ACTIVE)`.
- **Test**: `tests/unit/test_behavioral_suite2_doc6.py::test_cooldown_enforced_by_gatekeeper`.
- **Failure mode**: transazioni durante cooldown approvate → abuso rischio.
- **Mitigazione**: enforcement in Gatekeeper prima di qualsiasi side-effect.

### INV-G-09 — HALF-UP integer
- **Definizione**: rounding deterministico HALF-UP senza float.
- **Formula**: `round_half_up_div(numer, denom)` con `2*r >= denom ⇒ q+1`.
- **Test**: `tests/unit/test_allocation_suite3_doc6.py::test_half_up_edge_case`.
- **Failure mode**: rounding down o rounding banker's -> drift nei conti.
- **Mitigazione**: helper integer-only in `core/allocation.py`.

### INV-G-12/13 — FSM monotonic + TIMEOUT resolution
- **Definizione**: FSM non torna mai a PENDING; TIMEOUT evolve solo con eventi late.
- **Formula**: `new_state != PENDING` e `TIMEOUT + {LATE_SUCCESS,LATE_FAIL}`.
- **Test**: `tests/integration/test_fsm_suite4_doc6.py` (monotonicità + TIMEOUT).
- **Failure mode**: rientro PENDING o TIMEOUT risolto senza eventi → race conditions.
- **Mitigazione**: `validate_transition` con whitelist eventi ammessi.

## 4. Matrice Invariante → Test Plan

| Invariante | Test |
| --- | --- |
| INV-G-01 | tests/unit/test_allocation_suite3_doc6.py |
| INV-G-02 | tests/unit/test_gatekeeper_suite1_doc6.py |
| INV-G-03 | tests/integration/test_idempotency_suite6_doc6.py |
| INV-G-04 | tests/unit/test_gatekeeper_suite1_doc6.py |
| INV-G-05 | tests/unit/test_behavioral_suite2_doc6.py |
| INV-G-06 | tests/unit/test_allocation_suite3_doc6.py |
| INV-G-07 | tests/unit/test_allocation_suite3_doc6.py |
| INV-G-08 | tests/unit/test_allocation_suite3_doc6.py |
| INV-G-09 | tests/unit/test_allocation_suite3_doc6.py |
| INV-G-10 | tests/integration/test_fsm_suite4_doc6.py |
| INV-G-11 | tests/integration/test_fsm_suite4_doc6.py |
| INV-G-12 | tests/integration/test_fsm_suite4_doc6.py |
| INV-G-13 | tests/integration/test_fsm_suite4_doc6.py |
| INV-G-14 | tests/integration/test_partial_debt_suite5_doc6.py |
| INV-G-15 | tests/integration/test_partial_debt_suite5_doc6.py |
| INV-G-16 | tests/integration/test_partial_debt_suite5_doc6.py |
| INV-G-17 | tests/unit/test_gatekeeper_suite1_doc6.py |
| INV-G-18 | tests/integration/test_fsm_suite4_doc6.py |
