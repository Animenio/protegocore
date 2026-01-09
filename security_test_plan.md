# Security Test Plan — ProtegoCore (MVP)

## D1) Test tecnici automatizzabili (unit/integration)

| Test | Requirement/Abuse ID | Evidenza (log/report/query) |
| --- | --- | --- |
| payload_hash conflict test | AC-02 | Log conflitti idempotenza + metriche duplicate. |
| provider idempotency violation test ⇒ ERROR + escalation | AC-09/AC-10 | Report provider inconsistency + escalation case. |
| replay attempts (same bundle_id) | AC-01 | Log idempotency + audit trail bundle. |
| double posting concurrency test | AC-13 | Report duplicate posting + seq_no violations. |
| unauthorized access tests (role-based) | AC-16/AC-17 | Log accessi negati + audit access review. |

## D2) Test operativi (tabletop)

| Scenario | Requirement/Abuse ID | Evidenza (log/report/query) |
| --- | --- | --- |
| TIMEOUT_EXHAUSTED runbook walkthrough | AC-11 | TIMEOUT aging report + escalation log. |
| provider sends inconsistent statuses | AC-09/AC-10 | Report provider inconsistency + audit trail. |
| ledger mismatch scenario (simulated DB failure during posting) | AC-12/AC-13 | Report transit not closed + audit DB errors. |
