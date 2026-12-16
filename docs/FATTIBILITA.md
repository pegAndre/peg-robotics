# Studio di fattibilita' ingegneristico: scimmietta bipede v3

> Versione 1.0 (16 dicembre 2026). Riferimento visivo approvato da Andrea: v3 con faccia a visiera (`docs/concept/20-foto-ia-visiera-cammina.png`, render 17-19 nella PR 2). Calcoli riproducibili con `python tools/fattibilita.py`.

## Esito

**Fattibile, con tre modifiche rispetto al render** e con alcune verifiche obbligatorie in simulazione prima di comprare tutti i servo.

1. **Il computer va nel busto, non nella testa.** La testa resta leggera (guscio, visiera, display, camera, audio): un Raspberry Pi in testa alza il baricentro e carica il collo.
2. **Pinze con servo STS3215**, non con micro servo: un micro servo SCS0009 da' appena 2,5 N di presa contro i 2 N necessari, margine troppo basso.
3. **Budget rivisto: circa 1.300-1.900 EUR** per il robot completo (prima stima 1.000-1.400). Il motivo e' il numero di servo: ne servono 20 grandi e 6 piccoli.

Il rischio principale e' la **camminata reale** (sim-to-real), non la forza dei motori: lo riduciamo partendo dal codice open source di Microduck / Open Duck Mini, che usano la stessa famiglia di servo.

## 1. Specifica di riferimento

| Voce | Valore |
|---|---|
| Altezza | circa 42 cm (antenna inclusa), testa in cima a circa 39 cm |
| Massa stimata | **2,5 kg** |
| Gradi di liberta' | 26: gambe 2x5, braccia 2x(spalla x2, gomito, polso, pinza), collo 3, orecchie 2, coda 1 |
| Gambe | anca imbardata, anca rollio, anca beccheggio, ginocchio, caviglia (come Open Duck Mini); coscia 7,5 cm, stinco 7,5 cm, caviglia a 3,5 cm da terra |
| Piedi | 11,5 x 6 cm, suola in gomma/TPU (il "gommino" del render) |
| Busto | snello, telaio con 4 barre in alluminio da 6 mm, gusci stampati, pulsante STOP rosso sul petto |
| Testa | visiera in acrilico fumé curvo con un display a barra dietro, camera al centro, orecchie con microfoni e griglia altoparlante, antenna LED |
| Coda | segmentata, passiva con un micro servo per lo scodinzolio, LED in punta (stato del robot) |
| Pinze | tre dita, punte morbide in TPU |

## 2. Bilancio di massa

| Parte | Massa |
|---|---|
| testa: guscio, visiera, display, camera, audio | 200 g |
| collo: 2x STS3215 + 1x SCS0009 + staffe | 140 g |
| orecchie: 2x SCS0009 + gusci | 40 g |
| busto: Raspberry Pi 5 + AI HAT+ 2 + dissipatore | 110 g |
| busto: batteria 3S1P 18650 (Molicel P28A) + BMS | 160 g |
| busto: elettronica (bus servo, step-down, IMU, ToF, cablaggi) | 120 g |
| busto: telaio 4 barre alluminio + gusci + pulsante STOP | 220 g |
| coda segmentata + 1x SCS0009 + LED | 50 g |
| braccio sx: 4x STS3215 (pinza inclusa) + 1x SCS0009 + struttura | 305 g |
| braccio dx: 4x STS3215 (pinza inclusa) + 1x SCS0009 + struttura | 305 g |
| bacino: staffe anca + cablaggi | 90 g |
| gamba sx: 5x STS3215 + struttura + piede con gommino | 390 g |
| gamba dx: 5x STS3215 + struttura + piede con gommino | 390 g |
| **Totale** | **2520 g** |

I servo da soli pesano circa 1,15 kg (20 STS3215 da circa 55 g e 6 SCS0009 da circa 9 g): quasi meta' del robot. Il bilancio va aggiornato con le masse reali del CAD in Fase 1.

## 3. Coppie ai giunti

Servo di riferimento: **Feetech STS3215 12 V** (stallo 30 kg.cm = 2,94 N.m, nominale 10 kg.cm = 0,98 N.m) e **Feetech SCS0009 6 V** (stallo 2,3 kg.cm). Fattore dinamico per i picchi di camminata e rialzata: **x2**.

Criterio: OK se il picco sta sotto la coppia nominale; *margine ridotto* se sta sotto il 60% dello stallo (accettabile per picchi brevi, da verificare in simulazione); *critico* sopra.

| Caso | Giunto | Statico (N.m) | Picco (N.m) | Esito |
|---|---|---|---|---|
| In piedi, appoggio singolo, ginocchio piegato 30 gradi | ginocchio (STS3215 12V) | 0.45 | 0.90 | OK |
| Appoggio singolo, baricentro sul bordo esterno del piede | caviglia rollio (STS3215 12V) | 0.73 | 1.45 | margine ridotto |
| Appoggio singolo, baricentro a 2 cm avanti/indietro | caviglia beccheggio (STS3215 12V) | 0.48 | 0.97 | OK |
| Appoggio singolo, bacino che oscilla di lato | anca rollio (STS3215 12V) | 0.84 | 1.67 | margine ridotto |
| Accovacciata profonda per raccogliere (ginocchio 100 gradi), su 2 gambe | ginocchio (STS3215 12V) | 0.65 | 1.30 | margine ridotto |
| Busto piegato in avanti di 40 gradi per raccogliere, su 2 gambe | anca beccheggio (STS3215 12V) | 0.55 | 1.10 | margine ridotto |
| Rialzata da terra: braccia che spingono (40% del peso) | spalla beccheggio (STS3215 12V) | 0.47 | 0.94 | OK |
| Braccio teso orizzontale con oggetto da 100 g | spalla beccheggio (STS3215 12V) | 0.37 | 0.75 | OK |
| Avambraccio orizzontale con oggetto da 100 g | gomito (STS3215 12V) | 0.14 | 0.29 | OK |
| Polso con pinza e oggetto da 100 g | polso rotazione (SCS0009 6V) | 0.01 | 0.03 | OK |
| Collo: testa inclinata in avanti, baricentro testa a 3 cm | collo beccheggio (STS3215 12V) | 0.07 | 0.14 | OK |

Nessun caso critico. Quattro casi a **margine ridotto** (rollio di anca e caviglia in appoggio singolo, ginocchio in accovacciata profonda, anca col busto piegato): i picchi stanno tra 1,1 e 1,7 N.m, sotto il 60% dello stallo ma sopra la coppia nominale. Vuol dire che il robot ce la fa, ma i servo si scaldano se resta a lungo in quelle posizioni.

Contromisure gia' previste:
- nella policy RL si penalizza la coppia, cosi' la camminata impara a tenere il baricentro sopra il piede;
- l'accovacciata per raccogliere si fa piegando anche il busto, non solo le ginocchia, e dura pochi secondi;
- monitoraggio della temperatura dei servo (gli STS3215 la leggono da soli) con pausa automatica;
- **piano B**: servo Feetech piu' forti della stessa famiglia (classe 40-50 kg.cm) su anca e caviglia, oppure gambe piu' corte di 1 cm.

### Presa
Per tenere 100 g con attrito 0,5 e fattore dinamico x2 servono circa 2.0 N di forza di chiusura. Un SCS0009 ne da' circa 2.5 N (troppo poco margine); un STS3215 con leva di 4 cm circa 25 N, quindi **pinza con STS3215 e limite di corrente** per non stringere troppo (anche per la sicurezza delle dita).

## 4. Stabilita'
- Baricentro a circa 20 cm da terra, nel busto basso: la batteria va messa in basso nel busto, il computer dietro al petto.
- Piede lungo 11.5 cm: margine di +/-5.8 cm avanti/indietro per il baricentro. Un oggetto da 100 g tenuto a 15 cm davanti sposta il baricentro di circa 6 mm: trascurabile.
- La coda (50 g) dietro compensa in parte la testa e le braccia davanti.
- Cadute: con 2,5 kg e baricentro a 20 cm l'energia d'impatto e' bassa (circa 5 J), ma gli ingranaggi dei servo sono il punto debole. Contromisure: servo in modalita' morbida appena l'IMU rileva la caduta, paraurti in TPU su ginocchia, gomiti, testa e schiena, e routine per rialzarsi con le braccia (verificata sopra: 0,94 N.m di picco alla spalla, OK).

## 5. Energia e autonomia

| Consumo | Potenza media |
|---|---|
| Raspberry Pi 5 + AI HAT+ 2 (medio) | 8.0 W |
| Display, camera, audio, LED | 2.0 W |
| Servo in camminata (30% del tempo) | 10.5 W |
| Servo fermo in piedi o gesti (70% del tempo) | 5.6 W |
| **Totale medio** | **26.1 W** |

Batteria **3S1P con celle Molicel P28A** (18650, 2.800 mAh, scarica fino a 35 A, utile per i picchi dei servo): 30 Wh, circa 160 g con BMS. Autonomia stimata **circa 59 minuti** di uso misto: in linea con il requisito di 45-60 minuti. Con 3S2P (+150 g) si arriva a circa 2 ore, ma aumentano le coppie del 6% circa.

La tensione 3S (11,1-12,6 V) alimenta direttamente gli STS3215 da 12 V. Due convertitori step-down: 5 V 5 A per Raspberry Pi e periferiche, 6 V per i micro servo SCS0009.

## 6. Elettronica e calcolo

- **Tre bus servo separati** per tenere bassa la latenza: gambe (10 STS3215), braccia e collo (10 STS3215), micro servo SCS0009 a 6 V. Ogni bus con un adattatore USB (Waveshare Bus Servo Adapter). Lettura e scrittura sincronizzate a 50 Hz: ampiamente nei limiti del bus a 1 Mbit/s.
- **Raspberry Pi 5 8 GB nel busto**: esegue la policy di camminata (una piccola rete neurale, meno di 1 ms per passo), il controllo, i sensori e la logica. La CPU basta largamente.
- **AI HAT+ 2**: riconoscimento persone e oggetti a bordo. Si aggiunge in Fase 4; fino ad allora la visione puo' girare sul PC via Wi-Fi.
- **Voce e LLM**: riconoscimento vocale e LLM via cloud nell'MVP, sintesi vocale ElevenLabs o locale.
- **Sensori**: 2 IMU (busto e testa), ToF 8x8 sul petto per gli ostacoli vicini, camera grandangolare nella visiera, microfoni nelle orecchie, sensori di contatto nei piedi.
- **Display della visiera**: un pannello curvo vero a questa dimensione e' raro e costoso. Soluzione: un display LCD a barra (circa 2-3 pollici, formato allungato) dietro una visiera in acrilico fumé termoformato: da fuori si vede un'unica fascia nera curva con gli occhi luminosi, come nel render.

## 7. Rischi principali

| Rischio | Probabilita' | Impatto | Mitigazione / piano B |
|---|---|---|---|
| La camminata allenata in sim non funziona sul robot reale | media | alto | partire da `microduck_rl` / Open Duck; identificazione dei servo sul banco (ritardi, attriti); randomizzazione in sim; prima prova su una gamba, poi su robot appeso a un supporto |
| Servo di anca e caviglia al limite | media | medio | penalita' di coppia nella policy, controllo temperatura, piano B servo piu' forti |
| Camminare portando un oggetto | media | medio | prima si allena la camminata con masse variabili nelle mani in sim; MVP con oggetti fino a 100 g |
| Rotture nelle cadute | alta | medio | paraurti in TPU, servo morbidi in caduta, parti stampate sostituibili, 2 servo di scorta |
| Peso oltre 2,7 kg | media | medio | aggiornare il bilancio di massa dal CAD a ogni versione; alleggerire i gusci (pareti sottili, riempimento basso) |
| Autonomia sotto i 45 minuti | bassa | basso | batteria 3S2P o base di ricarica a contatti |
| Costi oltre il budget | media | medio | acquisti a tappe, AI HAT+ 2 solo in Fase 4, una gamba di prova prima del resto |

## 8. Verifiche obbligatorie prima del grosso degli acquisti

1. **Modello MuJoCo** della v3 con le masse di questo documento (in `sim/`): far camminare il robot con una policy RL e misurare le coppie massime per giunto. Esito atteso: picchi sotto 1,8 N.m.
2. **Banco prova di una gamba** (5 servo + struttura stampata): misurare temperatura e corrente in accovacciata e in appoggio simulato.
3. **CAD in Fusion** con masse reali dei pezzi: aggiornare il bilancio di massa e rifare i conti con `tools/fattibilita.py`.

Se le tre verifiche passano, si ordina il resto (vedi `hardware/ACQUISTI.md`).
