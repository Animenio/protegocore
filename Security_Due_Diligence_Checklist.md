# Security Due Diligence Checklist

## Governance
- [x] NDA/IP policy documented  
  - Evidence in repo: `docs/Documento5_invarianti_globali.md`  
  - Status: Done
- [x] Access control and least privilege for repo  
  - Evidence in repo: `docs/Documento6_test_plan.md`  
  - Status: Done
- [x] Secrets managed via environment variables  
  - Evidence in repo: `src/protegocore/adapters/storage/session.py`  
  - Status: Done

## Application Logic
- [x] Idempotency enforced with payload hash  
  - Evidence in repo: `src/protegocore/core/orchestration.py`  
  - Status: Done
- [x] Integer-only money arithmetic  
  - Evidence in repo: `src/protegocore/core/allocation.py`  
  - Status: Done
- [x] FSM invariants and no return to PENDING  
  - Evidence in repo: `src/protegocore/ledger/fsm.py`  
  - Status: Done

## Webhooks
- [x] Signature verification placeholder  
  - Evidence in repo: `src/protegocore/adapters/webhooks.py`  
  - Status: Done
- [x] Reject invalid signatures (no state transition)  
  - Evidence in repo: `src/protegocore/core/orchestration.py`  
  - Status: Done

## Operations
- [x] Reconciliation job for TIMEOUT resolution  
  - Evidence in repo: `src/protegocore/workers/reconciliation.py`  
  - Status: Done
- [x] Security anomaly logging with codes  
  - Evidence in repo: `src/protegocore/observability/logging.py`  
  - Status: Done
- [ ] Alerting integration (SIEM/notifications)  
  - Evidence in repo: N/A  
  - Status: TODO
