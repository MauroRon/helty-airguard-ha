# Analisi di Air Guard 2.0.3-b1

APK analizzato — `Air+Guard_2.0.3-b1_APKPure.apk`  
SHA-256 — `0613ffa6d07def683a592c3c4e46fd054d68297ae04673a26f177444e80e3543`

Air Guard è un'app Capacitor. La logica applicativa è nel JavaScript minificato estratto dall'APK. Il trasporto è nel DEX Android. L'analisi statica ha incrociato entrambi, senza eseguire l'app.

| Aspetto | Risultato | Evidenza nell'APK |
| --- | --- | --- |
| Trasporto | Comandi testuali su **TCP 5001**, in chiaro. Una connessione per comando, accessi serializzati. Il plugin aggiunge LF seguito da CR prima di scrivere nel flusso Apache Commons Net Telnet. In modalità ASCII il flusso converte LF in CRLF. | `assets/public/chunk-LUYTJPRE.js`, classi DEX `TelnetPlugin` e `Telnet` nel package `com.helty.capacitor.plugins.telnet` |
| Individuazione | L'app ricava l'IPv4 Wi-Fi. Prova prima l'ultimo ottetto `1` come possibile access point, poi da `2` a `255` saltando l'indirizzo proprio. Per ogni candidato interroga stato e nome. Il primo esito positivo su `.1` con nome nuovo può terminare la ricerca. | `chunk-VEUK4RFE.js`, `searchForDevices` e `tryConnectToDevice` |
| Porte UDP | Nessuna porta UDP identificata nel percorso di discovery e controllo. La presenza di classi UDP nella libreria inclusa non indica che Air Guard le usi per trovare le VMC. | Discovery tramite `getDeviceStatus` e `getName` sul client TCP |
| Cloud | Discovery, letture e controllo operano via IP locale. Nelle chiamate analizzate non emergono servizi cloud necessari. L'app contiene collegamenti web informativi e un plugin per le recensioni. | Bundle del protocollo e `assets/capacitor.plugins.json` |
| Autenticazione | I normali comandi LAN partono subito dopo la connessione, senza login, token o password applicativa nel flusso analizzato. La password Wi-Fi del router serve al provisioning. L'access point del pannello ha un proprio flusso per modificare la password, con richiesta della password attuale. | `chunk-LUYTJPRE.js`, `chunk-YYQU3UUV.js` |

## Comandi LAN

| Richiesta | Significato |
| --- | --- |
| `VMNM?` | Nome configurato sul pannello |
| `VMGH?` | Stato. Nella risposta `VMGO` il primo campo numerico è la modalità |
| `VMWH0000000` | Spegnimento |
| `VMWH0000001` … `VMWH0000004` | Accensione alla velocità selezionata |
| `VMWH0000005` / `VMWH0000006` / `VMWH0000007` | Boost, notte, raffrescamento libero |
| `VMGI?` | Sensori. Il parser dell'app scarta il prefisso e legge 15 campi numerici |
| `VMWH0417744` | Azzera il contatore di manutenzione dei filtri |

Per confermare i comandi di ventilazione e il reset filtri l'app attende `OK`. Per `VMGI?`, gli indici qui partono da zero dopo il prefisso.

| Misura | Indice | Conversione |
| --- | --- | --- |
| Temperatura interna | 0 | Intero ÷ 10, °C |
| Temperatura esterna | 1 | Intero ÷ 10, °C |
| Umidità interna | 2 | Intero ÷ 10, % UR |
| CO₂ | 3 | Intero in ppm |
| VOC | 10 | Intero in ppb |

Le unità di misura provengono da `chunk-YXXAEGFN.js`. Implementazioni indipendenti riportano prefissi diversi per la risposta sensori, `VMGI` e `VMIO`. Il componente accetta entrambi con lo stesso tracciato. La compatibilità dei campi CO₂ e VOC dipende dal modello e dal firmware. [pyhelty](https://github.com/ebaschiera/pyhelty) · [helty_vmc](https://github.com/tat/helty_vmc)

## Ambito delle verifiche

Il componente richiede l'indirizzo di ogni unità e usa solo i comandi di nome, stato, lettura sensori, ventilazione e reset del contatore filtri. Il provisioning e la modifica della password restano nell'app. I pannelli recenti associati a **Helty Home** possono usare una piattaforma cloud distinta e richiedono un'integrazione dedicata. [Helty Flow in Home Assistant](https://www.home-assistant.io/integrations/helty/)

Compatibilità del firmware, risposte reali e funzionamento in un'istanza Home Assistant restano da verificare. Nessuna unità fisica è stata contattata.
