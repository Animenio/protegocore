# Q&A rischio/regolatorio — Pacchetto Protego

## B1) Ruolo regolatorio

**D: Siete un istituto di pagamento?**
R: No. Nel perimetro dei flussi Protego, il sistema opera come orchestratore e gate ex‑ante. Compatibilmente con il ruolo di orchestratore, Protego non esegue servizi regolati di pagamento né si presenta come istituto autorizzato. Senza detenere fondi né fornire servizi regolati, le attività restano a carico dei provider autorizzati.

**D: Detenete fondi degli utenti?**
R: No. Nel perimetro dei flussi Protego, i fondi sono movimentati dal provider verso un conto OMNIBUS del partner. Compatibilmente con il ruolo di orchestratore, Protego non detiene fondi né li custodisce. Senza detenere fondi né fornire servizi regolati, non esiste contabilità esterna di fondi intestati a Protego.

**D: Fornite consulenza finanziaria?**
R: No. Nel perimetro dei flussi Protego, il sistema applica regole tecniche deterministiche relative ai depositi. Compatibilmente con il ruolo di orchestratore, non fornisce consulenza, raccomandazioni o servizi di investimento. Senza detenere fondi né fornire servizi regolati, l’output è un esito operativo del deposito.

**D: Fate scoring clinico o sanitario?**
R: No. Nel perimetro dei flussi Protego, non si eseguono valutazioni cliniche o sanitarie. Compatibilmente con il ruolo di orchestratore, i controlli sono legati a limiti e cooldown basati su attività recente, non a scoring sanitario. Senza detenere fondi né fornire servizi regolati, il sistema non tratta dati clinici per decisioni.

## B2) Confini espliciti

**D: In che perimetro potete bloccare i depositi?**
R: Nel perimetro dei flussi Protego, il gate può rifiutare o approvare richieste prima dell’avvio del pagamento. Compatibilmente con il ruolo di orchestratore, il controllo è limitato ai canali integrati con Protego. Senza detenere fondi né fornire servizi regolati, non si controllano flussi esterni.

**D: Cosa non potete tecnicamente impedire?**
R: Fuori dal perimetro Protego non possiamo impedire depositi o transazioni eseguite tramite canali non integrati. Compatibilmente con il ruolo di orchestratore, il controllo si limita ai flussi in cui Protego è presente. Senza detenere fondi né fornire servizi regolati, non esiste capacità di blocco universale.

**D: Dipendenze da terze parti (provider, operatori)?**
R: Nel perimetro dei flussi Protego, il risultato dipende dalle risposte dei provider di pagamento e dagli operatori integrati. Compatibilmente con il ruolo di orchestratore, Protego coordina la richiesta ma non controlla le infrastrutture terze. Senza detenere fondi né fornire servizi regolati, le responsabilità operative restano ai soggetti autorizzati.

## B3) Risk management

**D: Come gestite errori non risolvibili automaticamente?**
R: Nel perimetro dei flussi Protego, gli errori non risolvibili automaticamente vengono escalati secondo procedure operative. Compatibilmente con il ruolo di orchestratore, l’escalation è registrata e tracciata nell’audit trail. Senza detenere fondi né fornire servizi regolati, l’intervento umano si limita al perimetro di coordinamento.

**D: Come evitate perdite o disallineamenti contabili?**
R: Il sistema è progettato per atomicità del bundle e idempotenza delle richieste. Nel perimetro dei flussi Protego, ciò riduce il rischio di registrazioni parziali o duplicazioni. Compatibilmente con il ruolo di orchestratore, la riconciliazione dei timeout aiuta a riallineare lo stato interno con l’esito esterno.

**D: Esiste segregazione logica dei fondi?**
R: Nel perimetro dei flussi Protego, esiste una segregazione logica delle componenti del bundle a livello di posting interno. Compatibilmente con il ruolo di orchestratore, tale segregazione è contabile e non rappresenta custodia di fondi. Senza detenere fondi né fornire servizi regolati, la segregazione resta una registrazione interna.

## B4) Evoluzione futura (non vincolante)

**D: Come potrebbe evolvere il modello con licenze appropriate?**
R: Nel perimetro dei flussi Protego, l’architettura è progettata per poter integrare in futuro ruoli regolati tramite partner autorizzati o licenze, se ottenute. Compatibilmente con il ruolo di orchestratore, l’evoluzione dipenderebbe da requisiti normativi, processi di compliance e accordi contrattuali. Senza detenere fondi né fornire servizi regolati, oggi non si assumono obblighi di autorizzazione.

**D: Quali parti sono già progettate per essere compliant?**
R: Il sistema è progettato con tracciabilità, determinismo e controllo ex‑ante, elementi utili in contesti regolati. Nel perimetro dei flussi Protego, questi elementi supportano audit e governance. Compatibilmente con il ruolo di orchestratore, la conformità formale richiede comunque processi e licenze non inclusi nel perimetro attuale.
