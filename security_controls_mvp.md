# Security Controls MVP — ProtegoCore

## C1) Controlli tecnici minimi (senza scope creep)

- **AuthN/AuthZ:** token-based con separazione scope/ruoli (read vs write) e allowlist operator_id.
- **Input validation:** amount >= 10€, clamp di bps, schema validation e controlli di range.
- **Idempotency enforcement:** conflitto su `bundle_id + payload_hash` con risposta deterministica.
- **DB constraints:** unique keys, `seq_no` univoco, guard su `posted_at`.
- **Row-level locking:** `SELECT ... FOR UPDATE` su bundle e user nei punti critici.
- **Rate limiting leggero:**
  - per user su endpoint gate/bundle;
  - per provider su `check_status` (reconciliation).
- **Secrets management:** gestione credenziali provider con rotazione/least privilege.
- **Logging strutturato:** `correlation_id` = `bundle_id` su eventi principali.
- **Least privilege DB:** separazione reader/writer per report e ledger dove possibile.

## C2) Controlli operativi (runbook-friendly)

- **Escalation case** per `TIMEOUT_EXHAUSTED`, `ERROR`, `PROVIDER_INCONSISTENCY` con tracciamento.
- **Report giornalieri**:
  - `TIMEOUT aging` (zero oltre hard-timeout atteso),
  - provider `SUCCESS` non `APPROVED`,
  - `transit not closed` (deve essere zero).
- **Access review** periodico per chi può modificare limit config (anche manuale in MVP).

## C3) Non-goals dichiarati

- Non-blocco universale di depositi esterni.
- Nessun antifrode avanzato.
- Nessun KYC/AML completo (dipende da partner/provider).
