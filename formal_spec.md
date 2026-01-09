# Formal Product Specification (FPS)

## A1) Scope & Perimetro
ProtegoCore è un componente di controllo ex-ante, orchestrazione deterministica e ledger logico per depositi gestiti nel perimetro Protego. Applica un gate deterministico, coordina un bundle di pagamento atomico verso un conto OMNIBUS e registra posting interni verificabili.

ProtegoCore **non è**:
- un custode di fondi;
- un sistema di scoring clinico o predittivo;
- un blocco universale del gioco d’azzardo;
- un motore di settlement esterno o payout al merchant/fund.

## A2) Attori
- **Utente**: effettua un deposito nel perimetro Protego.
- **Operatore di gioco**: espone il deposito e riceve esito dal sistema.
- **Partner assicurativo**: destinatario di una quota del bundle, dove previsto dal modello.
- **Provider di pagamento (PISP)**: esegue il pagamento verso OMNIBUS.
- **ProtegoCore**: applica il gate ex-ante, gestisce il bundle atomico e produce audit trail.

## A3) Flusso di alto livello (testuale)
1. **Entry point**: richiesta di deposito nel perimetro Protego.
2. **Gate ex-ante**: valutazione deterministica dei limiti e del cooldown.
3. **Bundle atomico**: un’unica richiesta di pagamento verso OMNIBUS.
4. **Posting interno**: registrazione logica delle componenti del bundle.
5. **Stati finali**: APPROVED, REJECTED, TIMEOUT, ERROR.
6. **Reconciliation**: polling deterministico fino a hard-timeout.

## A4) Regole funzionali (black-box)
- **Gate deterministico**: hard limit settimanale e cooldown adattivo basato su attività recente.
- **Atomicità**: all-or-nothing sul bundle; nessun split incompleto.
- **Idempotenza**: richieste duplicate restituiscono lo stesso esito.
- **Reconciliation**: risoluzione deterministica dei TIMEOUT.
- **Error handling & escalation**: casi non risolvibili automaticamente vengono escalati.

## A5) Proprietà garantite (verificabili)
- Nessun addebito avviato se il gate blocca la richiesta.
- Nessun posting interno parziale per bundle.
- Integrità contabile interna verificabile su ogni bundle approvato.
- Audit trail completo per decisioni e stati del bundle nel perimetro Protego.

## A6) Assunzioni esplicite
- Perimetro limitato ai flussi Protego; fuori perimetro non è garantito.
- Dipendenza dalle risposte del provider di pagamento.
- MVP senza automatismi di settlement esterno o policy addizionali.
