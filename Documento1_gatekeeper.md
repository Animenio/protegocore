# Documento 1 — Gatekeeper Decision Table
This document is subordinate to SSOT_ProtegoCore_v1.0.1.md; in case of conflict, SSOT prevails.

## Scope
- MCC is treated as **in-scope**, not an automatic block for gambling.
- Reason codes are internal and stable (not ISO8583).

## Reason Codes (internal)
- COOLDOWN_ACTIVE
- MONTHLY_LIMIT_EXCEEDED
- INVALID_AMOUNT
- OUT_OF_SCOPE_MCC
- FROZEN_ACCOUNT (aka LIMIT_DISABLED)

## Decision Table (fail-fast order)
1) amount_cents <= 0 -> **BLOCK** INVALID_AMOUNT  
2) now_ms < cooldown_until_ms -> **BLOCK** COOLDOWN_ACTIVE  
3) mcc_in_scope == False -> **REJECT** OUT_OF_SCOPE_MCC  
4) monthly_limit_cents == 0 -> **BLOCK** FROZEN_ACCOUNT  
5) checked_add(monthly_spend_cents, amount_cents) > monthly_limit_cents -> **BLOCK** MONTHLY_LIMIT_EXCEEDED  
6) else -> **ALLOW**

## Optional ISO8583 Mapping (appendix)
ISO8583 codes are NOT used in Gatekeeper decisions. Mapping can be maintained externally if needed.

## Table-Driven Test Cases (JSON)
```json
[
  {"id":"T01","amount_cents":0,"cooldown_until_ms":0,"now_ms":1000,"mcc_in_scope":true,"monthly_limit_cents":10000,"monthly_spend_cents":0,"expected":"INVALID_AMOUNT"},
  {"id":"T02","amount_cents":-1,"cooldown_until_ms":0,"now_ms":1000,"mcc_in_scope":true,"monthly_limit_cents":10000,"monthly_spend_cents":0,"expected":"INVALID_AMOUNT"},
  {"id":"T03","amount_cents":100,"cooldown_until_ms":2000,"now_ms":1000,"mcc_in_scope":true,"monthly_limit_cents":10000,"monthly_spend_cents":0,"expected":"COOLDOWN_ACTIVE"},
  {"id":"T04","amount_cents":100,"cooldown_until_ms":0,"now_ms":1000,"mcc_in_scope":false,"monthly_limit_cents":10000,"monthly_spend_cents":0,"expected":"OUT_OF_SCOPE_MCC"},
  {"id":"T05","amount_cents":100,"cooldown_until_ms":0,"now_ms":1000,"mcc_in_scope":true,"monthly_limit_cents":0,"monthly_spend_cents":0,"expected":"FROZEN_ACCOUNT"},
  {"id":"T06","amount_cents":9000,"cooldown_until_ms":0,"now_ms":1000,"mcc_in_scope":true,"monthly_limit_cents":10000,"monthly_spend_cents":2000,"expected":"MONTHLY_LIMIT_EXCEEDED"},
  {"id":"T07","amount_cents":1,"cooldown_until_ms":0,"now_ms":1000,"mcc_in_scope":true,"monthly_limit_cents":1,"monthly_spend_cents":0,"expected":"ALLOW"},
  {"id":"T08","amount_cents":1000,"cooldown_until_ms":0,"now_ms":1000,"mcc_in_scope":true,"monthly_limit_cents":5000,"monthly_spend_cents":3000,"expected":"ALLOW"},
  {"id":"T09","amount_cents":2000,"cooldown_until_ms":0,"now_ms":1000,"mcc_in_scope":true,"monthly_limit_cents":5000,"monthly_spend_cents":3001,"expected":"MONTHLY_LIMIT_EXCEEDED"},
  {"id":"T10","amount_cents":2500,"cooldown_until_ms":0,"now_ms":1000,"mcc_in_scope":true,"monthly_limit_cents":5000,"monthly_spend_cents":2500,"expected":"ALLOW"},
  {"id":"T11","amount_cents":10,"cooldown_until_ms":1000,"now_ms":1000,"mcc_in_scope":true,"monthly_limit_cents":10000,"monthly_spend_cents":0,"expected":"ALLOW"},
  {"id":"T12","amount_cents":9999,"cooldown_until_ms":0,"now_ms":1000,"mcc_in_scope":true,"monthly_limit_cents":10000,"monthly_spend_cents":1,"expected":"MONTHLY_LIMIT_EXCEEDED"},
  {"id":"T13","amount_cents":500,"cooldown_until_ms":0,"now_ms":1000,"mcc_in_scope":true,"monthly_limit_cents":10000,"monthly_spend_cents":9500,"expected":"ALLOW"},
  {"id":"T14","amount_cents":600,"cooldown_until_ms":0,"now_ms":1000,"mcc_in_scope":true,"monthly_limit_cents":10000,"monthly_spend_cents":9500,"expected":"MONTHLY_LIMIT_EXCEEDED"},
  {"id":"T15","amount_cents":100,"cooldown_until_ms":0,"now_ms":1000,"mcc_in_scope":false,"monthly_limit_cents":0,"monthly_spend_cents":0,"expected":"OUT_OF_SCOPE_MCC"},
  {"id":"T16","amount_cents":100,"cooldown_until_ms":2000,"now_ms":1000,"mcc_in_scope":false,"monthly_limit_cents":10000,"monthly_spend_cents":0,"expected":"COOLDOWN_ACTIVE"},
  {"id":"T17","amount_cents":1,"cooldown_until_ms":0,"now_ms":1000,"mcc_in_scope":true,"monthly_limit_cents":2,"monthly_spend_cents":1,"expected":"ALLOW"},
  {"id":"T18","amount_cents":2,"cooldown_until_ms":0,"now_ms":1000,"mcc_in_scope":true,"monthly_limit_cents":2,"monthly_spend_cents":1,"expected":"MONTHLY_LIMIT_EXCEEDED"},
  {"id":"T19","amount_cents":50,"cooldown_until_ms":0,"now_ms":1000,"mcc_in_scope":true,"monthly_limit_cents":100,"monthly_spend_cents":50,"expected":"ALLOW"},
  {"id":"T20","amount_cents":51,"cooldown_until_ms":0,"now_ms":1000,"mcc_in_scope":true,"monthly_limit_cents":100,"monthly_spend_cents":50,"expected":"MONTHLY_LIMIT_EXCEEDED"}
]
```
