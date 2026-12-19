# Piano di lavoro Peg Robotics

> Stato: **v0.9** (19 dicembre 2026). Andrea vuole un mix: simpatico come Microduck ma utile. Direzione scelta: **ipotesi D, versione con le gambe** (scimmietta bipede tipo Microduck, realistica, agile, che sposta oggetti leggeri). Andrea ha scelto il **bipede piccolo** (15 dicembre 2026) e ha approvato il **design v3 con visiera** (16 dicembre 2026, `docs/concept/20-foto-ia-visiera-cammina.png`). Andrea vuole le **proporzioni della foto 20**. Studio di fattibilita' v2: **fattibile** a 46 cm con un giunto in vita (`docs/FATTIBILITA.md`); modello MuJoCo in `sim/`. Andrea vuole che cammini **piu' veloce di Microduck** e per ora solo risorse gratuite: la camminata allenata con RL gratis su CPU arriva a **0,57 m/s** in simulazione (Microduck si allena fino a 0,4 m/s), con **STS3250 sulle caviglie** (scelti da Andrea il 19 dicembre 2026) (`sim/risultati/camminata_rl.md`).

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

### D. "Scimmietta di casa" con le gambe (scelta di Andrea, v0.6)

Andrea vuole le **gambe come Microduck**, piu' braccia per spostare oggetti e agilita'. Proposta: una **scimmietta bipede piccola**, la "sorella maggiore" di Microduck.

Riferimento: [Microduck](https://cnx-software.com/2026/08/28/microduck-a-duck-like-biped-robot-designed-for-physical-ai-experimentation-and-fun) e' alto 25 cm, pesa meno di 800 g, ha 15 gradi di liberta', circa 1 ora di autonomia, e il suo training RL in simulazione e' open source (`microduck_rl`).

- **Forma**: bipede di circa 46 cm e 2,7 kg con le proporzioni della foto 20 (testa grande, gambe corte, braccia lunghe), giunto in vita per raccogliere da terra, design v3 approvato: busto snello con barre in alluminio, gusci caramello e crema, coda segmentata con LED, piedi con suola in gomma. Gambe a 5 gradi di liberta' ciascuna (anca x3, ginocchio, caviglia) come Microduck/Open Duck, ma con servo piu' forti.
- **Braccia**: due braccia a 4 gradi di liberta' + pinza a tre dita. Spostano oggetti leggeri (fino a circa 100 g) presi da terra o da superfici basse, e servono per gesti espressivi e per rialzarsi dopo una caduta.
- **Agilita'**: camminata e rotazione allenate con RL in MuJoCo, piu' movimenti "da scimmia": accovacciarsi per prendere, rialzarsi da terra, piccoli balzi in avanti, recupero dalle spinte.
- **Testa**: visiera curva fumé con un display a barra per gli occhi, camera al centro, orecchie mobili con microfoni e altoparlante, antenna LED. Il computer sta nel busto per tenere leggera la testa.
- **Budget indicativo**: 1.610-2.210 EUR con gli STS3250 sulle caviglie (1.340-1.955 EUR con soli STS3215; servono 22 servo grandi e 5 piccoli).
- **Tempi**: 8-10 mesi.

### Compromessi onesti delle gambe

Rispetto alla versione a ruote, con le gambe si guadagna molto fascino ma si perde utilita' pratica:

| | Ruote (v0.5) | Bipede piccolo (v0.6) |
|---|---|---|
| Velocita' | fino a 1 m/s | circa 0,3-0,5 m/s (0,57 m/s in simulazione) |
| Autonomia | 2+ ore | 45-60 minuti |
| Oggetti | fino a 300 g, anche dal tavolo | fino a circa 100 g, solo da terra o superfici basse |
| Tappeti e soglie | ok fino a 1,5 cm | tappeti bassi ok, soglie oltre 1 cm difficili |
| Cadute | quasi mai | capitano: serve un corpo robusto e la capacita' di rialzarsi |
| Difficolta' | media | alta (camminare portando un oggetto e' la parte piu' difficile) |
| Fascino | buono | altissimo |

Alternative considerate e scartate per la prima versione:
- **Bipede grande (60-70 cm) con braccia vere**: servono motori da umanoide (attuatori brushless "quasi direct drive"), 3.000-6.000 EUR, 12-18 mesi e un robot pesante che cade in casa e' pericoloso. Sconsigliato come prima versione.
- **Gambe con ruote ai piedi** (*wheel-legged*): gambe vere che si piegano, si accovacciano e saltellano, ma si sposta rotolando; piu' veloce e autonomo. 1.500-2.500 EUR. Buon compromesso se l'utilita' conta piu' della camminata.

## Le 4 attivita' quotidiane dell'MVP (adattate al bipede)

1. **Buongiorno e routine.** Ti viene incontro camminando, saluta con la mano, dice meteo e impegni, ricorda farmaci/acqua/pause.
2. **Giro di guardia.** Giro breve dei punti di controllo (fornelli, finestre, porta, luci) con riepilogo e foto sul telefono. Con la camminata lenta, conviene limitarlo a 4-6 punti o a una zona della casa.
3. **"Dove ho lasciato...?"** Ricorda dove ha visto chiavi, occhiali, telefono, telecomando; ti dice dov'erano e ti accompagna.
4. **Riordino leggero e "portami...".** Raccoglie da terra oggetti leggeri (calzini, giochi, telecomando, chiavi) e li porta in una cesta bassa o a te.

## Architettura modulare

- **Testa e busto con braccia (comune)**: computer di bordo, camera, microfoni, speaker, occhi, collo, braccia e tutto il software (voce, LLM, percezione, personalita'). Si progettano gia' leggeri, per stare sopra le gambe.
- **Gambe**: il corpo principale. Si sviluppano **prima in simulazione** (MuJoCo, partendo da `microduck_rl` / Open Duck), poi sul robot reale.
- Interfaccia software comune `move(v, w)`: se in futuro si vuole un corpo a ruote o wheel-legged, la testa e il software restano gli stessi.

## Budget a tappe

| Tappa | Cosa | Stima |
|---|---|---|
| A | Gamba di prova al banco (servo economici STS3215) | 210-305 EUR |
| B | Robot che cammina (seconda gamba, vita, busto, batteria, Raspberry Pi 5, STS3250 sulle caviglie) | 765-1.010 EUR |
| C | Testa, collo, orecchie, coda | 240-350 EUR |
| D | Braccia, pinze e braccio "leader" per insegnare le prese | 265-390 EUR |
| E | AI HAT+ 2 (solo in Fase 4) | 130-150 EUR |
| - | Training: camminata gratis su CPU (fatto); prese con risorse gratuite finche' bastano | 0 EUR |

Hardware: stampante 3D e saldatore disponibili; scheda di bordo da comprare (Raspberry Pi 5 + AI HAT+ 2); niente GPU dedicata: la camminata si allena gratis su CPU (`sim/rl/`). Competenze: Python, elettronica, CAD e ML a buon livello.

## Fasi e milestone

### Fase 0. Concept e requisiti (1-2 settimane)
- Elenco dei compiti quotidiani, in ordine di priorita' (4 per l'MVP).
- Conferma della forma (ipotesi D), design del personaggio (aspetto, voce, animazioni chiave), budget, vincoli di casa (scale, tappeti, soglie, Wi-Fi, animali).
- Requisiti misurabili: autonomia, velocita', peso, rumore, privacy (cosa resta in locale).
- **Milestone M0**: `docs/REQUISITI.md` approvato da Andrea, con 3 casi d'uso scritti come scenari. **Completata (bozza 1.0).**

### Fase 1. Architettura, hardware e BOM (2-3 settimane)
- **Si parte dall'immagine di riferimento approvata da Andrea.**
- **Studio di fattibilita' ingegneristico** (`docs/FATTIBILITA.md`): bilancio di massa per ogni parte, calcolo delle coppie a ogni giunto (statico e in camminata, accovacciata e rialzata da terra) confrontato con i servo candidati, centro di massa e stabilita', bilancio energetico e autonomia, budget di calcolo a bordo, rischi principali con piano B. Esito: fattibile / fattibile con modifiche / non fattibile.
- **Piano di approvvigionamento** (`hardware/ACQUISTI.md`): per ogni pezzo fornitore consigliato in Europa con link e prezzo, alternative, tempi di consegna; elenco delle parti da stampare in 3D con materiale, impostazioni e tempo di stampa; ordine di acquisto a tappe (prima i pezzi per una gamba di prova).
- Architettura a blocchi: computer di bordo (Raspberry Pi 5 + AI HAT+ 2, o scheda piu' leggera tipo Microduck), microcontrollore per motori (ESP32 / RP2040), motori o servo (es. Feetech STS3215 come Microduck/LeRobot), IMU, camera, microfono array, speaker, batteria e BMS.
- Scelta di cosa gira a bordo e cosa su PC/cloud (LLM, riconoscimento).
- CAD della struttura (Fusion), parti stampabili in 3D.
- **Milestone M1**: studio di fattibilita' con esito positivo, `hardware/BOM.md` e `hardware/ACQUISTI.md` con fornitori e link, schema elettrico, primo CAD; costo totale entro budget. Stato: fattibilita', BOM e piano acquisti **fatti** (16 dicembre 2026); mancano schema elettrico e CAD.

### Fase 2. Simulazione (3-4 settimane, in parallelo agli ordini)
- Modello MJCF/URDF del robot esportato dal CAD (masse, inerzie, attuatori realistici).
- Ambiente MuJoCo con una stanza tipo (ostacoli, tappeto, soglia).
- Policy di camminata del bipede allenata con RL partendo da `microduck_rl` (MuJoCo Playground), con randomizzazione di masse, attriti e ritardi dei servo per il passaggio al reale. Animazioni espressive della testa e del corpo provate in sim.
- **Milestone M2**: video in simulazione: la scimmietta cammina per 2 minuti senza cadere, recupera da spinte laterali, si accovaccia e si rialza; codice in `sim/`.
- Stato (19 dicembre 2026): modello MuJoCo v3 con le proporzioni della foto 20 **fatto** (`sim/scimmietta_v3.xml`), prove statiche superate (in piedi, su un piede, raccolta da terra). **Camminata RL fatta**, gratis su CPU (`sim/rl/`): fino a 0,57 m/s senza cadute, regge le spinte, confronto dei servo in `sim/risultati/camminata_rl.md`. Mancano: stanza con ostacoli, accovacciata e rialzata con la policy, nuovo allenamento con i dati del banco.

### Fase 3. Assemblaggio e firmware (3-4 settimane)
- Montaggio meccanico ed elettrico, test di ogni motore e sensore.
- Firmware sul microcontrollore: controllo motori, lettura IMU ed encoder, sicurezza (arresto d'emergenza, limiti di corrente, batteria scarica).
- Software di bordo con ROS 2 (o un framework leggero in Python) e teleoperazione da telefono/PC.
- **Milestone M3**: il robot reale cammina guidato a distanza per 10 minuti in casa, cade al massimo 2 volte e si rialza da solo; arresto d'emergenza testato.

### Fase 4. Percezione (3-4 settimane)
- Camera: rilevamento persone e oggetti di casa (chiavi, telefono, tazza...) con modelli pronti, poi un dataset proprio annotato su Roboflow.
- Mappa della casa (SLAM visivo con camera + ToF) e localizzazione.
- **Milestone M4**: il robot crea la mappa della casa e trova un oggetto richiesto in almeno 7 casi su 10.

### Fase 4b. Manipolazione (4-6 settimane)
- Braccia in simulazione MuJoCo (modello dal CAD), poi sul robot reale.
- Teleoperazione con braccia "leader" e raccolta di dimostrazioni (50-100 per compito) con **LeRobot** di Hugging Face.
- Training (gratis finche' basta; cloud a pagamento solo con l'ok di Andrea) di policy di imitazione (es. ACT o modelli visione-linguaggio-azione come SmolVLA) per: accovacciarsi e prendere da terra, posare in una cesta bassa, porgere un oggetto.
- **Milestone M4b**: il robot si accovaccia, prende e posa in una cesta bassa 5 oggetti leggeri diversi da terra con successo in almeno 7 casi su 10, e cammina 3 m tenendo un oggetto in mano.

### Fase 5. Voce e cervello (LLM) (2-3 settimane)
- Parola di attivazione, riconoscimento vocale (Whisper locale o servizio), sintesi vocale (ElevenLabs o locale).
- LLM come "orchestratore": capisce la richiesta e chiama azioni del robot come strumenti (vai_a, cerca_oggetto, ricorda, accendi_luce).
- Memoria di routine e promemoria; integrazione con domotica (es. Home Assistant).
- **Milestone M5**: conversazione in italiano di 5 turni con risposta in meno di 2 secondi, e almeno 3 azioni eseguite a comando vocale.

### Fase 6. Integrazione dei comportamenti (2-3 settimane)
- I 4 compiti dell'MVP diventano comportamenti completi (macchina a stati o behaviour tree): ricarica, gestione errori, ritorno alla base.
- Logging e dashboard di stato.
- **Milestone M6**: ognuno dei 4 compiti funziona dall'inizio alla fine 5 volte di fila senza intervento.

### Fase 7. Test in casa (4 settimane)
- Uso quotidiano reale, diario dei problemi, metriche (successi, interventi manuali, autonomia, falsi risvegli vocali).
- Correzioni e seconda versione delle parti meccaniche.
- **Milestone M7**: 2 settimane di uso quotidiano con meno di 1 intervento manuale al giorno.

### Fase 8. Espansioni (dopo l'MVP)
- Mani a piu' dita, oggetti piu' pesanti, aprire cassetti e porte.
- Nuovi compiti, aspetto ed espressivita', versione piu' grande o con gambe a ruote.

## Tempi indicativi

Circa **8-10 mesi** per l'MVP lavorando a tempo parziale (gambe e manipolazione sono le parti piu' lunghe); le fasi 2 e 3 si sovrappongono (la sim procede mentre arrivano i pezzi).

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

1. ~~Quali cose concrete?~~ 3 attivita' approvate + riordino/"portami" aggiunto (richiesta: spostare oggetti, essere agile).
2. ~~Ruote o bipede?~~ Risposta: gambe tipo Microduck. Scelto il bipede piccolo (35-45 cm). Scale o soglie: da verificare; si lavora su un piano.
3. Budget: non ancora definito, si procede a tappe (vedi tabella).
4. Hardware: Raspberry Pi 5 + AI HAT+ 2 da comprare; niente GPU locale, training gratis (la camminata gira su CPU).
5. Competenze: abbastanza su tutto.
