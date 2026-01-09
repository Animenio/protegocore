# Documento 2 — Behavioral Watchdog & Nudging (Deterministico)
This document is subordinate to SSOT_ProtegoCore_v1.0.1.md; in case of conflict, SSOT prevails.

## Scope & Constraints
- Nessun ML: regole deterministiche e riproducibili.
- Nessun IP/device/CVV/AVS/refund: input minimi del core.
- Nudging = alert-only; nessun blocco della transazione corrente.
- Cooldown di 30 minuti applicato **alle transazioni successive**.
- Regole applicate solo se `mcc_in_scope == True`.

## Input richiesti
- amount_cents (int)
- now_ms (int)
- rolling_avg_3m_cents (int)
- dep_10m_count (int)
- sum_30m_cents (int)
- monthly_limit_cents (int)
- mcc_in_scope (bool)

## Feature spec
### A) Baseline ratio (cold start safe)
```
baseline_cents = max(rolling_avg_3m_cents, BASELINE_FLOOR_CENTS)
ratio = amount_cents / baseline_cents
```
Edge case: se `rolling_avg_3m_cents == 0`, si usa `BASELINE_FLOOR_CENTS`.

Trigger alert:
```
if ratio >= RATIO_ALERT_THRESHOLD -> alert_codes += ["SPIKE_VS_BASELINE"]
```

### B) Session velocity (binge)
```
if dep_10m_count >= DEP_10M_ALERT_THRESHOLD -> alert_codes += ["HIGH_VELOCITY_10M"]
```

### C) Burn rate 30m
```
if monthly_limit_cents == 0 -> rule disabled
else:
  burn_threshold_cents = BURN_30M_THRESHOLD_SHARE * monthly_limit_cents
  if sum_30m_cents + amount_cents >= burn_threshold_cents:
    alert_codes += ["BURN_RATE_30M"]
```

## Nudging (cooldown 30m)
Se almeno uno:
```
dep_10m_count >= DEP_10M_PAUSE_THRESHOLD
ratio >= RATIO_PAUSE_THRESHOLD
burn_rate_active AND (sum_30m_cents + amount_cents) >= burn_threshold_cents * BURN_30M_PAUSE_MULTIPLIER
```
Allora:
```
set_cooldown_until_ms = now_ms + NUDGE_COOLDOWN_MS
alert_codes += ["PAUSE_30M_SUGGESTED"]
```
La transazione corrente NON viene bloccata.

## Alert codes (interni)
- SPIKE_VS_BASELINE
- HIGH_VELOCITY_10M
- BURN_RATE_30M
- PAUSE_30M_SUGGESTED

## Configurazione soglie (thresholds.py)
Le soglie sono configurabili via env:
- BASELINE_FLOOR_CENTS
- RATIO_ALERT_THRESHOLD
- DEP_10M_ALERT_THRESHOLD
- BURN_30M_THRESHOLD_SHARE
- DEP_10M_PAUSE_THRESHOLD
- RATIO_PAUSE_THRESHOLD
- BURN_30M_PAUSE_MULTIPLIER
- NUDGE_COOLDOWN_MS

## Table-driven test cases (>=15)
```json
[
  {"id":"B01","amount_cents":50,"rolling_avg_3m_cents":0,"dep_10m_count":0,"sum_30m_cents":0,"monthly_limit_cents":10000,"mcc_in_scope":true,"expected_codes":[],"cooldown":false},
  {"id":"B02","amount_cents":2000,"rolling_avg_3m_cents":1000,"dep_10m_count":0,"sum_30m_cents":0,"monthly_limit_cents":10000,"mcc_in_scope":true,"expected_codes":["SPIKE_VS_BASELINE","PAUSE_30M_SUGGESTED"],"cooldown":true},
  {"id":"B03","amount_cents":100,"rolling_avg_3m_cents":10000,"dep_10m_count":3,"sum_30m_cents":0,"monthly_limit_cents":10000,"mcc_in_scope":true,"expected_codes":["HIGH_VELOCITY_10M","PAUSE_30M_SUGGESTED"],"cooldown":true},
  {"id":"B04","amount_cents":600,"rolling_avg_3m_cents":10000,"dep_10m_count":0,"sum_30m_cents":2000,"monthly_limit_cents":10000,"mcc_in_scope":true,"expected_codes":["BURN_RATE_30M"],"cooldown":false},
  {"id":"B05","amount_cents":600,"rolling_avg_3m_cents":10000,"dep_10m_count":0,"sum_30m_cents":2000,"monthly_limit_cents":0,"mcc_in_scope":true,"expected_codes":[],"cooldown":false},
  {"id":"B06","amount_cents":2000,"rolling_avg_3m_cents":1000,"dep_10m_count":3,"sum_30m_cents":0,"monthly_limit_cents":10000,"mcc_in_scope":true,"expected_codes":["SPIKE_VS_BASELINE","HIGH_VELOCITY_10M","PAUSE_30M_SUGGESTED"],"cooldown":true},
  {"id":"B07","amount_cents":1500,"rolling_avg_3m_cents":0,"dep_10m_count":0,"sum_30m_cents":0,"monthly_limit_cents":10000,"mcc_in_scope":true,"expected_codes":["SPIKE_VS_BASELINE","PAUSE_30M_SUGGESTED"],"cooldown":true},
  {"id":"B08","amount_cents":100,"rolling_avg_3m_cents":10000,"dep_10m_count":2,"sum_30m_cents":0,"monthly_limit_cents":10000,"mcc_in_scope":true,"expected_codes":["HIGH_VELOCITY_10M","PAUSE_30M_SUGGESTED"],"cooldown":true},
  {"id":"B09","amount_cents":2000,"rolling_avg_3m_cents":10000,"dep_10m_count":0,"sum_30m_cents":2000,"monthly_limit_cents":10000,"mcc_in_scope":true,"expected_codes":["BURN_RATE_30M","PAUSE_30M_SUGGESTED"],"cooldown":true},
  {"id":"B10","amount_cents":5000,"rolling_avg_3m_cents":1000,"dep_10m_count":5,"sum_30m_cents":5000,"monthly_limit_cents":10000,"mcc_in_scope":false,"expected_codes":[],"cooldown":false},
  {"id":"B11","amount_cents":900,"rolling_avg_3m_cents":0,"dep_10m_count":0,"sum_30m_cents":0,"monthly_limit_cents":10000,"mcc_in_scope":true,"expected_codes":[],"cooldown":false},
  {"id":"B12","amount_cents":600,"rolling_avg_3m_cents":10000,"dep_10m_count":0,"sum_30m_cents":1900,"monthly_limit_cents":10000,"mcc_in_scope":true,"expected_codes":["BURN_RATE_30M"],"cooldown":false},
  {"id":"B13","amount_cents":100,"rolling_avg_3m_cents":10000,"dep_10m_count":0,"sum_30m_cents":0,"monthly_limit_cents":10000,"mcc_in_scope":true,"expected_codes":[],"cooldown":false},
  {"id":"B14","amount_cents":100,"rolling_avg_3m_cents":10000,"dep_10m_count":2,"sum_30m_cents":0,"monthly_limit_cents":10000,"mcc_in_scope":true,"expected_codes":["HIGH_VELOCITY_10M","PAUSE_30M_SUGGESTED"],"cooldown":true},
  {"id":"B15","amount_cents":2000,"rolling_avg_3m_cents":1000,"dep_10m_count":0,"sum_30m_cents":0,"monthly_limit_cents":10000,"mcc_in_scope":true,"expected_codes":["SPIKE_VS_BASELINE","PAUSE_30M_SUGGESTED"],"cooldown":true}
]
```
