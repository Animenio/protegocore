# Threat Model (Light) - ProtegoCore Ledger Integrity

## Objective
Preservare integrità ledger/FSM e prevenire doppie elaborazioni o manipolazioni di stato.

## Threats (pragmatic)
- **Double processing**: replay o race su idempotency key.
- **Rounding leakage**: errori di rounding o overflow.
- **State spoofing**: webhook falsificato o transizioni illegittime.
- **Collisioni**: merchant_ref riusato con importi diversi.
- **Input tampering**: amount <=0, mcc fuori scope, merchant_ref debole.

## Controls
- **INV-G**: invarianti in Documento5 (integer-only, conservation, FSM).
- **Doc6 tests**: suite unit/integration con TC tracciati.
- **Doc7 abuse tests**: negative tests AC-01/02/03/04/08/12.
- **Logging**: anomaly_code + AC-ID senza PII.

## Residual Risk / TODO
- Alerting esterno per anomaly_code.
- HMAC reale per webhooks (placeholder in MVP).
