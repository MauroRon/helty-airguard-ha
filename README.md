# Helty Air Guard per Home Assistant

Integrazione locale per le VMC Helty con pannello Wi-Fi compatibile con **Air Guard**. Nella scheda del dispositivo, **Velocità e modalità** permette di scegliere spegnimento, quattro velocità, iperventilazione, modalità notte e free cooling. La scheda include anche gli interruttori **Sensori** e **LED pannello** e le letture di temperatura e umidità. CO₂ e VOC si possono attivare dalle impostazioni delle entità sulle unità che li supportano. Nelle nuove configurazioni sono attivi se il pannello fornisce già una lettura CO₂ valida. Per CO₂ il valore zero è trattato come lettura assente. Per VOC zero rimane un valore valido.

Per cambiare il nome del dispositivo visualizzato in Home Assistant usa la modifica del dispositivo. Per cambiare il nome memorizzato sul pannello o impostare il Wi-Fi del pannello usa Air Guard.

Dopo la sostituzione dei filtri, premi **Azzera contatore filtri** tra le entità di configurazione della VMC. Il pulsante invia il comando al pannello e segnala un errore se il reset non viene confermato.

## Installazione

**Manuale** — Copia `custom_components/helty_airguard` in `config/custom_components/` e riavvia Home Assistant.

**HACS** — Aggiungi [MauroRon/helty-airguard-ha](https://github.com/MauroRon/helty-airguard-ha) in **Repository personalizzati**, categoria **Integrazione**. Installa **Helty Air Guard** e riavvia Home Assistant.

In Home Assistant apri **Impostazioni → Dispositivi e servizi → Aggiungi integrazione → Helty Air Guard**. Inserisci l'IP o il nome host dell'unità già collegata alla rete e conferma la porta TCP, normalmente **5001**. La configurazione verifica nome e stato con comandi di sola lettura. Ripeti per ogni unità. Ogni voce è identificata dall'indirizzo e dalla porta. Se l'indirizzo cambia, configura di nuovo l'unità. La modalità di ventilazione si aggiorna appena il pannello conferma il comando. Il polling periodico verifica lo stato ogni 30 secondi.

Consulta [l'analisi dell'APK](ANALISI.md) per il dettaglio del protocollo e i limiti delle verifiche. La struttura di pubblicazione segue la [documentazione HACS](https://www.hacs.xyz/docs/publish/integration/).
