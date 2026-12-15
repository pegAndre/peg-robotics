# Piano di lavoro Peg Robotics

> Stato: **bozza v0.4** (15 dicembre 2026). Andrea vuole un mix: simpatico come Microduck ma utile. Direzione scelta: **ipotesi D**, con architettura modulare per portare avanti sia ruote sia bipede (vedi sotto).

## Obiettivo

Costruire un robottino domestico open source che **aiuta in casa ogni giorno**, ispirato a
[Microduck](https://makezine.com/article/maker-news/microducks-exude-macro-charm/) di Pollen Robotics / Hugging Face
(bipede piccolo, servomotori, camera, IMU, camminata allenata in simulazione MuJoCo), ma pensato per essere **utile** e non solo espressivo.

Principi:
- Simpatico **e** utile: il carattere e' un requisito come l'utilita'.
- Prima i compiti, poi la forma: si parte da 3 compiti quotidiani concreti e si sceglie l'hardware che li rende possibili.
- Simulazione prima del ferro: ogni comportamento motorio nasce in MuJoCo e passa al robot reale solo quando funziona in sim.
- Iterazioni brevi: ogni fase chiude con una milestone verificabile (demo, video o test misurabile).
- Tutto nel repo GitHub `pegAndre/peg-robotics` (master), commit e push dopo ogni modifica.

## Ipotesi di robot considerate

| | A. Assistente su ruote (consigliata) | B. Compagno bipede da scrivania | C. Assistente su ruote con braccio |
|---|---|---|---|
| Forma | Base differenziale, ~30-40 cm, "testa" con camera, microfono e speaker | Bipede tipo Microduck, ~25-40 cm | Come A + braccio a 5-6 gradi di liberta' (tipo SO-101 di LeRobot) |
| Compiti tipo | Promemoria e routine vocali, giro di controllo casa (luci, finestre, fornelli), "dove ho lasciato le chiavi?", porta piccoli oggetti su un vassoio, integrazione domotica | Assistente vocale espressivo, timer, meteo, agenda, domotica, saluti e compagnia | Tutto A + raccogliere oggetti dal pavimento, riordinare, aprire/chiudere piccole cose |
| Pro | Stabile, autonomia lunga, naviga in tutta la casa, utile da subito | Molto simpatico, vicinissimo a Microduck (riuso di software e modelli) | Il piu' utile fisicamente |
| Contro | Non sale le scale | Poco utile fisicamente, autonomia breve, cammino fragile | Il piu' difficile e costoso |
| Budget indicativo | 400-900 EUR | 300-600 EUR | 900-1.800 EUR |

### D. "Scimmietta di casa": simpatica e utile (direzione scelta)

Un mix tra B e A: il **carattere** di Microduck con la **mobilita'** di un robot su ruote.

- **Corpo e personalita'**: testa e collo espressivi (3-4 servo: annuisce, inclina la testa, "guarda" chi parla), grandi occhi animati su due display rotondi, orecchie mobili, due braccine espressive (salutano, indicano, gesticolano) ed eventualmente una coda, suoni e voce propri. Personaggio: scimmietta curiosa e affettuosa (scelta di Andrea al posto della papera). Le animazioni si progettano e si provano in MuJoCo, come per Microduck.
- **Mobilita'**: base a ruote stabile che "dondola" quando si muove, per dare l'effetto camminata senza la fragilita' del bipede. Va in tutte le stanze dello stesso piano e torna da sola alla base di ricarica.
- **Utilita' quotidiana** (esempi da confermare): ti saluta e ti ricorda impegni e routine, giro di controllo della casa, cerca oggetti ("dove sono le chiavi?"), comandi domotica, trasporta piccoli oggetti in un vano sul dorso.
- **Upgrade futuri**: mani prensili sulle braccine (verso C: la forma da scimmietta si presta in modo naturale a manipolare oggetti) e, come sfida avanzata, gambe con ruote ai piedi (*wheel-legged*) che bilanciano con una policy RL allenata in MuJoCo: il massimo del "simpatico + utile".
- **Budget indicativo**: 500-1.000 EUR per la prima versione.

Perche' non bipede puro: un bipede di 30-40 cm cammina piano, cade su tappeti e soglie e ha poca autonomia, quindi aiuta poco. Con le ruote si tiene tutto il carattere (che sta nella testa, negli occhi e nei movimenti) e si guadagna l'utilita'.

## Le 3 attivita' quotidiane proposte per l'MVP

1. **Buongiorno e routine.** La mattina ti viene incontro, ti saluta, dice meteo e impegni del giorno, ricorda farmaci/acqua/pause e chiede conferma ("fatto?"). La sera ripassa cosa resta da fare.
2. **Giro di guardia della casa.** Quando esci o prima di dormire fa un giro: controlla luci accese, finestre aperte, fornelli, porta d'ingresso, e ti manda un riepilogo con foto sul telefono. Puo' farlo anche a comando da fuori casa.
3. **"Dove ho lasciato...?"** Durante i giri memorizza dove vede gli oggetti abituali (chiavi, occhiali, telefono, telecomando, portafoglio). Quando chiedi, ti dice dov'erano l'ultima volta e ti accompagna li'.

Tutte e tre sfruttano il carattere (saluti, sguardo, animazioni) e richiedono solo camera, voce e mobilita' su un piano: niente braccio nell'MVP.

## Ruote e bipede insieme: architettura modulare

Portare avanti entrambe le forme non e' sbagliato, a patto di non costruire due robot da zero. Il robot si divide in due moduli:

- **Testa / cervello (comune)**: computer di bordo, camera, microfono, speaker, display occhi, collo a servo, tutto il software (voce, LLM, percezione, personalita'). Si sviluppa una volta sola.
- **Corpo (intercambiabile)**: stesso connettore meccanico ed elettrico e stessa interfaccia software ("muoviti con velocita' v, gira di w").
  - **Corpo a ruote**: per l'utilita' quotidiana. Si costruisce per primo.
  - **Corpo bipede**: per il fascino tipo Microduck. Si sviluppa **prima solo in simulazione** (MuJoCo, riusando il lavoro open source su Microduck / Open Duck), poi si costruisce quando la camminata in sim e' solida.

Ordine: testa -> corpo a ruote -> bipede in sim in parallelo -> bipede reale. Cosi' il lavoro sul bipede non rallenta l'MVP.

## Budget a tappe

Budget non ancora fissato, quindi si procede a tappe e si decide prima di ogni acquisto:

| Tappa | Cosa | Stima |
|---|---|---|
| 1 | Testa/cervello (Raspberry Pi 5 8 GB + AI HAT+ 2, camera, mic, speaker, display, 3-4 servo) | 330-500 EUR (200-350 senza AI HAT+ 2) |
| 2 | Corpo a ruote (motori con encoder, driver, batteria, lidar economico, base di ricarica) | 200-400 EUR |
| 3 | Corpo bipede (circa 10-14 servo tipo Feetech STS3215, IMU, batteria) | 250-450 EUR |

Hardware: stampante 3D e saldatore disponibili; scheda di bordo da comprare (Raspberry Pi 5 + AI HAT+ 2); niente GPU dedicata, il training si fa in cloud (Hugging Face Jobs). Competenze: Python, elettronica, CAD e ML a buon livello.

## Fasi e milestone

### Fase 0. Concept e requisiti (1-2 settimane)
- Elenco dei compiti quotidiani, in ordine di priorita' (massimo 3 per l'MVP).
- Conferma della forma (ipotesi D), design del personaggio (aspetto, voce, animazioni chiave), budget, vincoli di casa (scale, tappeti, soglie, Wi-Fi, animali).
- Requisiti misurabili: autonomia, velocita', peso, rumore, privacy (cosa resta in locale).
- **Milestone M0**: `docs/REQUISITI.md` approvato da Andrea, con 3 casi d'uso scritti come scenari. **Completata (bozza 1.0).**

### Fase 1. Architettura, hardware e BOM (2-3 settimane)
- Architettura a blocchi: computer di bordo (Raspberry Pi 5 o Jetson Orin Nano), microcontrollore per motori (ESP32 / RP2040), motori o servo (es. Feetech STS3215 come Microduck/LeRobot), IMU, camera, microfono array, speaker, batteria e BMS.
- Scelta di cosa gira a bordo e cosa su PC/cloud (LLM, riconoscimento).
- CAD della struttura (Fusion), parti stampabili in 3D.
- **Milestone M1**: `hardware/BOM.md` con prezzi e link, schema elettrico, primo CAD; costo totale entro budget.

### Fase 2. Simulazione (3-4 settimane, in parallelo agli ordini)
- Modello MJCF/URDF del robot esportato dal CAD (masse, inerzie, attuatori realistici).
- Ambiente MuJoCo con una stanza tipo (ostacoli, tappeto, soglia).
- Ruote: controllo di base, odometria, navigazione simulata. Animazioni espressive della testa e del corpo provate in sim. Upgrade wheel-legged: policy di bilanciamento allenata con RL (MuJoCo Playground) come fa Microduck.
- **Milestone M2**: video in simulazione del robot che va da A a B evitando ostacoli (o cammina per 2 minuti senza cadere), con codice in `sim/`.

### Fase 3. Assemblaggio e firmware (3-4 settimane)
- Montaggio meccanico ed elettrico, test di ogni motore e sensore.
- Firmware sul microcontrollore: controllo motori, lettura IMU ed encoder, sicurezza (arresto d'emergenza, limiti di corrente, batteria scarica).
- Software di bordo con ROS 2 (o un framework leggero in Python) e teleoperazione da telefono/PC.
- **Milestone M3**: il robot reale si guida a distanza per 10 minuti in casa, con arresto d'emergenza testato.

### Fase 4. Percezione (3-4 settimane)
- Camera: rilevamento persone e oggetti di casa (chiavi, telefono, tazza...) con modelli pronti, poi un dataset proprio annotato su Roboflow.
- Mappa della casa (SLAM con lidar economico o visione) e localizzazione.
- **Milestone M4**: il robot crea la mappa della casa e trova un oggetto richiesto in almeno 7 casi su 10.

### Fase 5. Voce e cervello (LLM) (2-3 settimane)
- Parola di attivazione, riconoscimento vocale (Whisper locale o servizio), sintesi vocale (ElevenLabs o locale).
- LLM come "orchestratore": capisce la richiesta e chiama azioni del robot come strumenti (vai_a, cerca_oggetto, ricorda, accendi_luce).
- Memoria di routine e promemoria; integrazione con domotica (es. Home Assistant).
- **Milestone M5**: conversazione in italiano di 5 turni con risposta in meno di 2 secondi, e almeno 3 azioni eseguite a comando vocale.

### Fase 6. Integrazione dei comportamenti (2-3 settimane)
- I 3 compiti dell'MVP diventano comportamenti completi (macchina a stati o behaviour tree): ricarica, gestione errori, ritorno alla base.
- Logging e dashboard di stato.
- **Milestone M6**: ognuno dei 3 compiti funziona dall'inizio alla fine 5 volte di fila senza intervento.

### Fase 7. Test in casa (4 settimane)
- Uso quotidiano reale, diario dei problemi, metriche (successi, interventi manuali, autonomia, falsi risvegli vocali).
- Correzioni e seconda versione delle parti meccaniche.
- **Milestone M7**: 2 settimane di uso quotidiano con meno di 1 intervento manuale al giorno.

### Fase 8. Espansioni (dopo l'MVP)
- Braccio manipolatore e apprendimento per imitazione con LeRobot.
- Nuovi compiti, aspetto ed espressivita', eventuale versione bipede.

## Tempi indicativi

Circa **5-7 mesi** per l'MVP lavorando a tempo parziale; le fasi 2 e 3 si sovrappongono (la sim procede mentre arrivano i pezzi).

## Strumenti gia' disponibili

Hugging Face (modelli, dataset, LeRobot), Roboflow (dataset e modelli di visione), ElevenLabs (voce), Context7 (documentazione), Fusion (CAD, in arrivo).

## Struttura del repo prevista

```
docs/       piano, requisiti, decisioni
hardware/   BOM, schemi, CAD esportati
sim/        modelli MuJoCo e training
firmware/   codice microcontrollore
robot/      software di bordo (controllo, percezione, voce)
```

## Domande aperte per Andrea (Fase 0)

1. ~~Quali 3 cose concrete?~~ Proposte sopra, da confermare.
2. ~~Ruote o bipede?~~ Risposta: un mix (ipotesi D). Scale o soglie: da verificare; il corpo a ruote parte per un solo piano.
3. Budget: non ancora definito, si procede a tappe (vedi tabella).
4. Hardware: Raspberry Pi 5 + AI HAT+ 2 da comprare; training in cloud (niente GPU locale).
5. Competenze: abbastanza su tutto.
