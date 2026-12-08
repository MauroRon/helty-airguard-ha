# Helty Air Guard per Home Assistant

Integrazione locale per le VMC Helty con pannello Wi-Fi compatibile con **Air Guard**. Espone una ventola con accensione, spegnimento, quattro velocità e le modalità boost, notte e raffrescamento libero. Legge temperatura interna ed esterna, umidità, CO₂ e VOC. Abilita le entità CO₂ e VOC dalle impostazioni delle entità solo sulle unità dotate dei relativi sensori. Per CO₂ il valore zero è trattato come lettura assente. Per VOC zero rimane un valore valido.

Dopo la sostituzione dei filtri, premi **Azzera contatore filtri** tra le entità di configurazione della VMC. Il pulsante invia il comando al pannello e segnala un errore se il reset non viene confermato.

## Installazione

**Manuale** — Copia `custom_components/helty_airguard` in `config/custom_components/` e riavvia Home Assistant.

**HACS** — Aggiungi [MauroRon/helty-airguard-ha](https://github.com/MauroRon/helty-airguard-ha) in **Repository personalizzati**, categoria **Integrazione**. Installa **Helty Air Guard** e riavvia Home Assistant.

In Home Assistant apri **Impostazioni → Dispositivi e servizi → Aggiungi integrazione → Helty Air Guard**. Inserisci l'IP o il nome host dell'unità già collegata alla rete e conferma la porta TCP, normalmente **5001**. La configurazione verifica nome e stato con comandi di sola lettura. Ripeti per ogni unità. Ogni voce è identificata dall'indirizzo e dalla porta. Se l'indirizzo cambia, configura di nuovo l'unità. Il polling avviene ogni 30 secondi e dopo i comandi.

Consulta [l'analisi dell'APK](ANALISI.md) per il dettaglio del protocollo e i limiti delle verifiche. La struttura di pubblicazione segue la [documentazione HACS](https://www.hacs.xyz/docs/publish/integration/).
