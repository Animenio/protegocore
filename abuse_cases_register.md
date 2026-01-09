# Abuse Cases Register — ProtegoCore (MVP)

| Abuse ID | Descrizione abuso | Precondizioni | Attore | Perimetro | Impatto | Mitigazione | Detection/Alerting | Test |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| AC-01 | Replay con stesso bundle_id ripetuto. | Conoscenza bundle_id valido. | Utente/attacker | In-scope | M | Idempotency bundle_id + payload_hash. | Log conflitti idempotenza; metriche duplicate. | Test replay same bundle_id. |
| AC-02 | Bundle_id diverso con payload identico (retry aggressivo). | Capacità di inviare richieste multiple. | Utente/attacker | In-scope | M | Idempotency su payload_hash e rate limit leggero. | Log payload_hash conflict; rate spikes. | Test payload_hash conflict. |
| AC-03 | Deposito effettuato fuori ProtegoPay. | Canale alternativo disponibile. | Utente | Out-of-scope | H | Dichiarazione non-goal; comunicazione perimetro. | N/A (fuori perimetro). | Scenario tabletop fuori perimetro. |
| AC-04 | Deposito con metodo non integrato. | Canale alternativo disponibile. | Utente | Out-of-scope | M | Perimetro limitato ai canali integrati. | N/A (fuori perimetro). | Scenario tabletop fuori perimetro. |
| AC-05 | Tentativo di alzare limite prima dei 30 giorni. | Accesso a canali di supporto o admin. | Utente/insider | In-scope | M | Governance e access review; ruoli separati. | Log change config; audit accessi. | Test change limits unauthorized. |
| AC-06 | Multi-account per aggirare limite. | Possibilità di account multipli. | Utente | Out-of-scope | M | Rischio riconosciuto; dipende da partner/KYC. | Indicatori anomalia (manual review). | Scenario abuso multi-account. |
| AC-07 | Micro-depositi per evitare trigger cooldown. | Capacità di inviare molte richieste. | Utente | In-scope | M | Rate limit e cooldown deterministico. | Metriche micro-depositi e reject ratio. | Test micro-deposit burst. |
| AC-08 | Depositi concentrati subito dopo cooldown. | Conoscenza window cooldown. | Utente | In-scope | M | Cooldown deterministico e limiti settimanali. | Metriche post-cooldown spikes. | Scenario post-cooldown burst. |
| AC-09 | provider_payment_id cambia tra chiamate. | Provider inconsistente. | Provider | In-scope | H | Reconciliation e escalation su mismatch. | Report provider inconsistency. | Test provider id mismatch. |
| AC-10 | Late SUCCESS dopo FAILURE. | Provider inconsistente. | Provider | In-scope | H | Reconciliation e escalation case. | Report status flip + audit trail. | Test late success after failure. |
| AC-11 | NOT_FOUND temporaneo dal provider. | Latenza provider. | Provider | In-scope | M | Reconciliation polling fino hard-timeout. | TIMEOUT aging report. | Test provider not_found then success. |
| AC-12 | Tentativo di scrivere ledger fuori posting path. | Accesso DB improprio. | Insider | In-scope | H | DB roles least privilege; constraint. | Audit DB access; integrity report. | Test unauthorized ledger write. |
| AC-13 | Double posting concorrente. | Race condition su bundle. | Attacker/bug | In-scope | H | Row-level locking; seq_no uniqueness. | Report duplicate posting. | Test double posting concurrency. |
| AC-14 | Bombardamento richieste su gate/bundle. | Botnet/script. | Attacker esterno | In-scope | M | Rate limit leggero per user/endpoint. | Metrics request spike alert. | Load test gate limit. |
| AC-15 | Abuso check_status (reconcile). | Accesso endpoint reconcile. | Attacker/partner | In-scope | M | Rate limit per provider check_status. | Metriche check_status per minuto. | Test reconcile rate limit. |
| AC-16 | Modifica campi user (weekly_limit, cooldown_until). | Accesso admin. | Insider | In-scope | H | Ruoli separati + access review. | Log change config + audit. | Test unauthorized limit change. |
| AC-17 | Accesso non autorizzato a decision_trace. | Endpoint o log non protetti. | Insider/attacker | In-scope | M | AuthZ e minimizzazione output. | Log accessi trace. | Test trace access unauthorized. |
