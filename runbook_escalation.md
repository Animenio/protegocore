# Runbook: Escalation & Suspense Handling

## TIMEOUT_EXHAUSTED
- Verify provider portal / manual status check.
- If SUCCESS: verify internal posting exists; if missing, follow salvage procedure (manual).
- If FAILURE/NOT_FOUND: confirm REJECTED and ensure no ledger postings exist.
- If UNKNOWN: contact provider support and freeze the bundle.

## ERROR_INVARIANT
- Review invariant failure details (logs + case details).
- Verify no partial ledger entries exist (should be zero).
- If provider SUCCESS and ledger missing: set `suspense_flag=true` and open escalation case.

## PROVIDER_INCONSISTENCY
- provider_payment_id changes for same idempotency key.
- conflicting provider status events or non-monotonic timelines.

## LEDGER_MISMATCH
- transit not closed, DR/CR mismatch, double posting, or seq collisions.

## Escalation Resolution Steps
- Confirm bundle audit snapshot (bundle, decision, provider events, ledger, recon runs, escalation case).
- Decide on manual reconciliation steps (no automated settlement in MVP).
