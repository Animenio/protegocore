# Documento 4 - Ledger FSM & Provider Interaction (Split A/B)
This document is subordinate to SSOT_ProtegoCore_v1.0.1.md; in case of conflict, SSOT prevails.

## State machine

```mermaid
stateDiagram-v2
    [*] --> PENDING
    PENDING --> APPROVED: PROVIDER_SUCCESS
    PENDING --> REJECTED: PROVIDER_FAIL
    PENDING --> TIMEOUT: POLL_EXPIRED
    APPROVED --> PARTIAL: SPLIT_FAIL_B
    PENDING --> ERROR: CRITICAL_ERROR
    APPROVED --> ERROR: CRITICAL_ERROR
    PARTIAL --> ERROR: CRITICAL_ERROR
    TIMEOUT --> ERROR: CRITICAL_ERROR
    TIMEOUT --> APPROVED: LATE_SUCCESS
    TIMEOUT --> REJECTED: LATE_FAIL
```

## Transizioni ammesse

| Stato attuale | Evento | Nuovo stato |
| --- | --- | --- |
| PENDING | PROVIDER_SUCCESS | APPROVED |
| PENDING | PROVIDER_FAIL | REJECTED |
| PENDING | POLL_EXPIRED | TIMEOUT |
| APPROVED | SPLIT_FAIL_B | PARTIAL |
| TIMEOUT | LATE_SUCCESS | APPROVED |
| TIMEOUT | LATE_FAIL | REJECTED |
| PENDING/APPROVED/PARTIAL/TIMEOUT | CRITICAL_ERROR | ERROR |

Qualsiasi altra combinazione genera `IllegalStateTransition`.

## Policy TIMEOUT e late-arrival

- Se `PENDING` non riceve risposta entro l’hard timeout (default 15 minuti) -> `TIMEOUT`.
- Il worker di reconciliation esegue polling idempotente.
- Se arriva un webhook (o poll) tardivo:
  - `TIMEOUT + LATE_SUCCESS -> APPROVED` e si esegue la split allocation.
  - `TIMEOUT + LATE_FAIL -> REJECTED`.

## Policy PARTIAL + debt registry + NEXT_TX_TOPUP

- Dopo `APPROVED`, l’allocazione split è deterministica:
  1. `INITIATION_SETTLED`: Dr UserLiability / Cr PISPTransit (total).
  2. Split A: Dr PISPTransit / Cr AccountA (A).
  3. Split B: Dr PISPTransit / Cr AccountB (B).
- Se fallisce lo split B:
  - Stato `APPROVED + SPLIT_FAIL_B -> PARTIAL`.
  - Creazione `DebtRecord` ACTIVE per l’importo B.
  - PISPTransit mantiene residuo coerente per B.
- NEXT_TX_TOPUP:
  - Se esiste `DebtRecord` ACTIVE, il nuovo importo totale include il debt outstanding.
  - Il BPS minimo viene elevato per garantire copertura del debito.
  - Dopo APPROVED si registra il recovery (`DEBT_RECOVERY`) e si marca il debito `RECOVERED`.
  - In caso di REJECTED/TIMEOUT, il debito resta ACTIVE.

## Idempotency behavior per stato

- **PENDING**: restituisce il record esistente, non richiama il provider.
- **APPROVED**: restituisce ricevuta.
- **PARTIAL**: restituisce ricevuta con `recovery_pending=true`.
- **REJECTED**: restituisce failure (retry solo con nuova idempotency key).
- **TIMEOUT**: esegue un re-check poll sincrono:
  - se success -> transizione e receipt 200;
  - se ancora timeout -> 504/408 secondo API.

## Scenari test minimi

1. Happy path A/B -> APPROVED con PISPTransit = 0.
2. Immediate reject -> REJECTED senza ledger entry.
3. Webhook perso + polling success -> APPROVED.
4. Hard timeout -> TIMEOUT senza ledger entry.
5. PARTIAL (B fail) -> PARTIAL + debt ACTIVE + PISPTransit residuo.
6. Recovery top-up success -> debt RECOVERED + ledger recovery.
7. Idempotency su PENDING -> no new provider call.
8. Idempotency su TIMEOUT con late success -> transizione e ledger write.
9. Top-up insufficiente -> REJECTED, debt resta ACTIVE.
10. Critical error in allocation A -> ERROR con rollback ledger.
