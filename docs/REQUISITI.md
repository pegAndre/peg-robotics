# Requisiti Peg Robotics (MVP)

> Milestone **M0**, versione 1.5 (19 dicembre 2026). Approvati da Andrea: 3 attivita' quotidiane e architettura "testa comune + corpi intercambiabili". Aggiunti in v1.1: aspetto realistico da scimmietta, agilita' e manipolazione di oggetti nell'MVP (UC4). In v1.2: corpo **bipede piccolo tipo Microduck** al posto delle ruote (scelta di Andrea). In v1.3: allineati al design v3 con visiera approvato il 16 dicembre 2026 (`docs/concept/20-foto-ia-visiera-cammina.png`) e a `docs/FATTIBILITA.md`. In v1.4: proporzioni della foto 20 (46 cm) e giunto in vita. In v1.5: velocita' di camminata alzata (Andrea la vuole piu' veloce di Microduck), dopo la camminata allenata con RL.

## 1. Visione

Una "scimmietta di casa" dall'aspetto realistico: simpatica come Microduck, agile, capace di spostare oggetti, utile ogni giorno. Bipede di circa 46 cm con le proporzioni della foto 20 (testa grande, gambe corte, braccia lunghe) e due braccia leggere: testa e busto con braccia (percezione, voce, personalita', presa) sopra due gambe allenate in simulazione MuJoCo.

## 2. Casi d'uso (scenari)

### UC1. Buongiorno e routine
Alle 7:30 il robot si alza dalla base di ricarica, cammina fino alla stanza dove ti vede, ti guarda, inclina la testa e saluta. Dice meteo e impegni del giorno, ricorda i promemoria (farmaci, acqua, pause) e chiede conferma. Registra cosa e' stato fatto. La sera, su richiesta o a un orario, ripassa cosa resta.

Criteri di accettazione:
- parte da solo all'orario impostato e trova la persona in almeno 8 casi su 10 (casa su un piano, entro 8 m dalla base);
- legge meteo e calendario reali;
- i promemoria non confermati vengono ripetuti dopo un intervallo configurabile.

### UC2. Giro di guardia
Quando dici "esco" o "buonanotte" (o da remoto via telefono), il robot visita una lista di punti di controllo (fornelli, finestre, porta, luci). In ognuno scatta una foto, valuta lo stato e alla fine manda un riepilogo con foto sul telefono.

Criteri di accettazione:
- visita 4-6 punti di controllo e torna alla base in meno di 15 minuti;
- il riepilogo arriva sul telefono con una foto per punto;
- segnala correttamente lo stato (aperto/chiuso, acceso/spento) in almeno 8 casi su 10 sui punti dove e' verificabile a vista.

### UC3. "Dove ho lasciato...?"
Durante i giri e gli spostamenti il robot registra dove vede gli oggetti abituali (chiavi, occhiali, telefono, telecomando, portafoglio) con posizione sulla mappa e ora. Alla domanda risponde ("le chiavi erano sul tavolo della cucina alle 18:40") e, se chiesto, ti accompagna li'.

Criteri di accettazione:
- riconosce i 5 oggetti in almeno 7 casi su 10 a 1,5 m di distanza;
- risponde con stanza e ora dell'ultimo avvistamento;
- accompagna fino al punto con errore inferiore a 1 m.

### UC4. Riordino e "portami..."
Su richiesta ("metti a posto il soggiorno") o a orario, il robot individua oggetti leggeri fuori posto sul pavimento, si accovaccia, li prende e li porta camminando in una cesta bassa. Su comando ("portami il telecomando") trova l'oggetto (riusa UC3), lo prende e te lo porge.

Criteri di accettazione:
- prende oggetti fino a 100 g e 6 cm di larghezza da terra o da superfici fino a 15 cm di altezza;
- riordina 5 oggetti tipici in una cesta bassa con successo in almeno 7 casi su 10 per oggetto, camminando con l'oggetto in mano senza cadere;
- consegna in mano: si ferma a distanza sicura, porge l'oggetto e apre la pinza solo quando sente la presa della persona.

## 3. Requisiti di personalita' e aspetto
- Occhi animati su un display a barra dietro una visiera curva in acrilico fumé, con almeno 6 espressioni (felice, curioso, assonnato, triste, sorpreso, concentrato).
- Collo con almeno 3 gradi di liberta' (sì, no, inclinazione), segue il volto di chi parla.
- Voce propria in italiano, risposta vocale entro 2 secondi dalla fine della domanda.
- Orecchie mobili (1 servo piccolo ciascuna o 1 servo per entrambe) per esprimere attenzione e umore.
- Aspetto del design v3 approvato: gusci caramello e crema, muso crema, visiera nera lucida con camera al centro, orecchie tonde con griglie (microfoni e altoparlante), antenna con LED, busto snello con 4 barre in alluminio a vista e pulsante STOP rosso sul petto, coda segmentata con LED in punta (stato del robot), pinze a tre dita nere, piedi con suola in gomma.
- Due braccia con 4 gradi di liberta' + pinza a tre dita ciascuna, usate sia per prendere oggetti (UC4) sia per gesti espressivi (salutare, indicare).
- Movimenti agili "da scimmia": camminata con oscillazione naturale, accovacciarsi per prendere, rialzarsi da terra da solo, piccoli balzi, recupero da spinte leggere.

## 4. Requisiti tecnici

| Requisito | Valore MVP |
|---|---|
| Altezza totale | circa 46 cm (antenna inclusa), proporzioni della foto 20 |
| Peso totale | circa 2,7 kg (massimo 2,9 kg) |
| Gradi di liberta' | 27: gambe 2x5, vita 1, braccia 2x(4 + pinza), collo 3, orecchie 2, coda 1 |
| Velocita' di camminata | 0,3 m/s in casa, punta fino a 0,45 m/s (piu' veloce di Microduck, che si allena fino a 0,4 m/s; in simulazione 0,57 m/s); rotazione di 90 gradi in meno di 4 s |
| Carico | fino a 100 g per pinza |
| Autonomia | 45-60 minuti di uso misto, ritorno alla base sotto il 25% (si ricarica "sedendosi" sulla base) |
| Ostacoli superabili | soglie fino a 1 cm, tappeti bassi |
| Cadute | si rialza da solo in almeno 9 casi su 10; struttura che resiste a 50 cadute senza rotture |
| Ambiente | un piano della casa, Wi-Fi disponibile |
| Rumore | inferiore a 55 dB in camminata a 1 m |

## 5. Sicurezza e privacy
- Arresto d'emergenza: pulsante fisico sul robot e comando vocale "stop".
- Sensori di prossimita' (ToF): si ferma prima di urti con persone e animali; in caso di caduta i motori vanno in modalita' morbida.
- Limiti di coppia e velocita' su collo e braccia, pinze che non schiacciano le dita, braccia vicine al corpo durante la camminata.
- Audio e video elaborati in locale quando possibile; nessuna registrazione continua salvata. Le chiamate a servizi cloud (LLM, sintesi vocale) sono esplicite e configurabili.
- Le foto del giro di guardia restano in casa (server locale) salvo invio al telefono richiesto.

## 6. Interfaccia testa / corpo
- Il modulo comune e' testa + busto con braccia, montato sul bacino delle gambe con attacco a 4 viti e un unico bus servo + alimentazione.
- Interfaccia software comune: `move(v, w)`, `stop()`, `get_odometry()`, `get_battery()`, `get_imu()`. Il cervello non sa se il corpo ha ruote o gambe.

## 7. Fuori dallo scope dell'MVP
Oggetti oltre 100 g o fragili, piani alti come tavoli e mensole, aprire porte e cassetti, scale, piu' piani, corpo a ruote, riconoscimento di piu' persone diverse.

## 8. Da definire
- Budget totale (si procede a tappe, vedi `docs/PIANO.md`).
- Scale e soglie in casa.
