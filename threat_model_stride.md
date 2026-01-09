# Threat Model STRIDE — ProtegoCore (MVP)

## A1) Asset, trust boundaries e superfici di attacco

**Asset principali (non esaustivi):**
- `decision_trace` (motivazioni e stati del gate).
- `bundle_id` e `payload_hash` (identificatori idempotenti).
- `provider_payment_id` e signal di settlement OMNIBUS.
- Integrità del ledger interno (posting ACID, sequenza coerente).
- Configurazione limiti utente (weekly limit, cooldown).

**Trust boundaries:**
- Client (operatore/app) → ProtegoCore API.
- ProtegoCore → Provider PISP.
- ProtegoCore → DB (ledger e storage).
- ProtegoCore → Partner assicurativo (solo payable/logico in MVP).

**Entry points principali:**
- `create_or_get_bundle` / `initiate_payment`.
- `reconciliation` (`check_status`).
- `decision evaluation` (gate deterministico).

## A2) STRIDE per componente

| Componente | Categoria | Threat statement | Impact | Likelihood | Mitigation MVP | Evidence/Detection |
| --- | --- | --- | --- | --- | --- | --- |
| API | Spoofing | Token rubati o client fittizi inviano richieste come operatori legittimi. | H | M | AuthN token-based e allowlist operator_id; separazione scope read/write. | Log auth failures + metriche 4xx per operator_id. |
| API | Tampering | Manipolazione di payload (amount, split) in transito. | H | M | Validazione input (amount minimo, bps clamp, schema strict). | Log validation errors + audit trail richieste. |
| API | Repudiation | Operatore nega una richiesta di deposito. | M | M | Correlation_id legato a bundle_id e audit trail decisionale. | Audit trail per bundle_id + log accessi. |
| API | Information Disclosure | Esposizione di decision_trace a soggetti non autorizzati. | H | L | AuthZ per ruoli; limitare campi sensibili in risposta. | Log accessi a endpoint decision/trace. |
| API | DoS | Flood di richieste su gate/bundle. | M | H | Rate limiting leggero per user/endpoint. | Metriche request rate + alert su spike. |
| API | Elevation of Privilege | Cliente usa scope elevato per modificare limiti. | H | L | Separazione ruoli e review accessi. | Log di modifiche alle policy + audit. |
| Gate | Spoofing | Falsificazione del contesto utente per ottenere esito favorevole. | H | M | Calcolo deterministico basato su stati interni e config server-side. | Audit decision_trace e confronto con config. |
| Gate | Tampering | Alterazione di limiti/cooldown in storage. | H | L | Controlli di accesso e workflow di modifica. | Log di change config + report access review. |
| Gate | Repudiation | Contestazione dei motivi del blocco. | M | M | Decision_trace deterministico e riproducibile. | Audit trail e report per bundle. |
| Gate | Information Disclosure | Esposizione dettagli regole a utenti finali. | L | M | Risposte sintetiche e claims-safe. | Log risposte e template di messaggi. |
| Gate | DoS | Abuso con micro-depositi per stressare decisioning. | M | M | Rate limit e cooldown deterministico. | Metriche gate reject/approve ratio. |
| Gate | Elevation of Privilege | Modifica non autorizzata delle soglie. | H | L | Ruoli separati + controllo accessi. | Audit modifiche policy. |
| Bundle | Spoofing | Generazione fraudolenta di bundle_id. | M | M | Idempotency bundle_id + payload_hash; server-side validation. | Log conflitti idempotenza. |
| Bundle | Tampering | Cambiamento componenti bundle dopo approvazione. | H | L | Atomicità e posting interno ACID; controlli di integrità. | Report mismatch bundle/posting. |
| Bundle | Repudiation | Disputa su stato finale del bundle. | M | M | Stati finali deterministici + audit trail. | Log transizioni e stato finale. |
| Bundle | Information Disclosure | Esposizione di provider_payment_id a soggetti non autorizzati. | M | L | Minimizzare output e ruoli. | Log accessi a dati sensibili. |
| Bundle | DoS | Ripetizione di create_or_get con payload varianti. | M | M | Rate limiting e idempotenza. | Metriche rate + conflitti hash. |
| Bundle | Elevation of Privilege | Forzare transizioni non consentite. | H | L | FSM con transizioni valide e guard. | Log transizioni non valide. |
| Provider integration | Spoofing | Risposte false dal provider o canali non autenticati. | H | L | Uso di credenziali sicure e pull-check su stati. | Log check_status + audit provider_response. |
| Provider integration | Tampering | Incongruenze tra provider_payment_id e bundle. | H | M | Confronto deterministico e escalation su mismatch. | Report provider inconsistency + escalation case. |
| Provider integration | Repudiation | Provider nega esito precedentemente comunicato. | M | M | Reconciliation con hard-timeout e audit trail. | Log esiti e report di incoerenze. |
| Provider integration | Information Disclosure | Esposizione credenziali provider. | H | L | Secrets management e least privilege. | Audit accessi segreti. |
| Provider integration | DoS | Risposte lente o assenti (timeout). | M | H | Reconciliation polling + hard-timeout. | Metriche timeout e aging report. |
| Provider integration | Elevation of Privilege | Uso improprio di credenziali per operazioni non previste. | H | L | Scope ridotti su credenziali. | Log errori auth provider. |
| Reconciliation | Spoofing | Trigger non autorizzati di check_status. | M | M | Endpoint protetti e rate limit per provider checks. | Log invocazioni reconcile. |
| Reconciliation | Tampering | Aggiornamenti errati dello stato interno. | H | L | Aggiornamenti solo con esito provider verificato. | Audit transizioni reconcile. |
| Reconciliation | Repudiation | Contestazione dell’esito dopo hard-timeout. | M | M | Stati finali e escalation tracciati. | Report TIMEOUT aging e escalation. |
| Reconciliation | Information Disclosure | Esposizione di dettagli provider. | M | L | Minimizzazione campi in log esterni. | Log sanitizzati e access review. |
| Reconciliation | DoS | Abuso di check_status per overload. | M | M | Rate limit e scheduling deterministico. | Metriche check_status per minuto. |
| Reconciliation | Elevation of Privilege | Forzare escalation senza basi. | M | L | Regole deterministiche di escalation. | Log casi escalation. |
| Ledger | Spoofing | Inserimenti non autorizzati nel ledger. | H | L | DB access least privilege e controlli write path. | Log DB writer e audit accessi. |
| Ledger | Tampering | Modifica di posting già registrati. | H | L | Constraint DB (seq_no, posted_at guard) e immutabilità logica. | Report integrità ledger. |
| Ledger | Repudiation | Contestazione dell’integrità contabile. | M | M | Audit trail e reconciliation reports. | Report “transit not closed”. |
| Ledger | Information Disclosure | Accesso indebito ai dettagli contabili. | H | L | Ruoli separati reader/writer. | Log accessi e audit. |
| Ledger | DoS | Lock contention su posting concorrenti. | M | M | Row-level locking su bundle/user. | Metriche lock wait/timeouts. |
| Ledger | Elevation of Privilege | Escalation DB per modifiche dirette. | H | L | DB roles e access review. | Audit DB role changes. |
| Reporting | Spoofing | Report alterati o non autentici. | M | L | Generazione da source interno + hashing report. | Log generazione report. |
| Reporting | Tampering | Modifica manuale di report. | M | L | Access control e repository versionato. | Audit di modifica report. |
| Reporting | Repudiation | Contestazione contenuti report. | M | M | Report basati su query deterministiche. | Tracciamento query/report version. |
| Reporting | Information Disclosure | Esposizione dati sensibili in report. | M | M | Sanitizzazione e access control. | Log download report. |
| Reporting | DoS | Abuso di report generation. | L | M | Scheduling e rate limit. | Metriche job report. |
| Reporting | Elevation of Privilege | Accesso a report di livello superiore. | M | L | Ruoli separati. | Audit accessi report. |
