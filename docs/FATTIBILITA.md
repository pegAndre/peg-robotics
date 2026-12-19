# Studio di fattibilita' ingegneristico: scimmietta bipede v3

> Versione 2.1 (19 dicembre 2026; la 2.0 e' del 16 dicembre). Proporzioni della **foto 20** approvata da Andrea (`docs/concept/20-foto-ia-visiera-cammina.png`). Calcoli in `tools/fattibilita.py`, verifica fisica in MuJoCo in `sim/` (risultati in `sim/risultati/prove_statiche.md`), camminata allenata con RL in `sim/rl/` (risultati in `sim/risultati/camminata_rl.md`).

## Esito

**Fattibile.** Con le proporzioni della foto 20 il robot sta in piedi, regge l'appoggio su un piede e raccoglie oggetti piatti da terra in simulazione, con coppie statiche sotto il 70% della nominale dei servo, e tutte le 20 mosse animate dello studio movimenti rientrano nei limiti di coppia e velocita' dei servo. Servono cinque scelte progettuali:

1. **Altezza 46 cm invece di 42**, mantenendo le proporzioni della foto: a 42 cm la coscia sarebbe di 5,2 cm, troppo corta per contenere il servo STS3215 (corpo di 45 mm). A 46 cm diventa 5,7 cm, al limite ma realizzabile.
2. **Un giunto in vita** (busto che si piega in avanti, 1 servo in piu'): senza, le gambe corte e la testa grande della foto 20 impediscono di arrivare a terra. In accovacciata stabile la punta delle dita resta a circa 4,5 cm dal suolo. Con la vita piegata di 60 gradi arriva a **1 cm**. In quella posa la gravita' chiede alla vita 1,36 N.m (sopra la nominale del servo): si aggiunge una **molla torsionale di compensazione** (circa 1,25 N.m/rad, scarica a busto dritto) che la riduce a quasi zero.
3. **Computer nel busto e servo grande anche per il rollio del collo**: la testa della foto 20 e' grande (13,5 x 16,3 cm), quindi va tenuta leggera e il collo deve reggerla anche quando il corpo si inclina.
4. **Pinze con servo STS3215** (un micro servo non stringe abbastanza).
5. **STS3250 sulle caviglie** (scelti da Andrea il 19 dicembre 2026): nella camminata allenata con RL le caviglie con STS3215 lavorano al 90% della coppia di stallo; con lo STS3250, stesse misure e 19,5 g in piu', scendono al 53%.

Budget: **circa 1.610-2.210 EUR** con gli STS3250 sulle caviglie (1.340-1.955 EUR con soli STS3215).

**Camminata dinamica verificata in simulazione** (19 dicembre 2026, sezione 4c): la policy allenata con RL cammina fino a **0,57 m/s** senza cadere, anche con spinte e parametri sbagliati di proposito. Microduck si allena fino a 0,4 m/s.

## 1. Proporzioni della foto 20

Misurate in pixel sulla foto (altezza totale con antenna = 690 px) e scalate a 46 cm.

| Parte | Misura |
|---|---|
| Altezza totale (con antenna) | 46 cm |
| Testa | 13,5 cm alta, 16,3 cm larga, 22,3 cm con le orecchie |
| Busto | 13,7 cm alto, 12 cm largo, spalle 21,7 cm |
| Anca da terra | 15,3 cm (coscia 5,7, stinco 6,3, caviglia 3,3) |
| Distanza tra le anche | 7,7 cm |
| Piede | 9,3 x 6 cm, suola in gomma |
| Braccio | 6,3 + avambraccio 5,3 + mano 5,3 cm |

Proporzioni chiave: testa circa un terzo dell'altezza, gambe corte (anca a un terzo dell'altezza), braccia lunghe che arrivano a meta' coscia. E' la "faccia" del personaggio, ma rende piu' difficile l'equilibrio e la raccolta da terra: da qui le scelte 1 e 2.

## 2. Bilancio di massa

| Parte | Massa |
|---|---|
| testa grande (foto 20): guscio, visiera, display, camera, audio | 260 g |
| collo: 3x STS3215 + staffe | 185 g |
| orecchie: 2x SCS0009 + gusci | 40 g |
| busto: Raspberry Pi 5 + AI HAT+ 2 + dissipatore | 110 g |
| busto: batteria 3S1P 18650 (Molicel P28A) + BMS | 160 g |
| busto: elettronica (bus servo, step-down, IMU, ToF, cablaggi) | 120 g |
| busto: telaio 4 barre alluminio + gusci + pulsante STOP | 220 g |
| vita: 1x STS3215 + staffa | 70 g |
| coda segmentata lunga + 1x SCS0009 + LED | 60 g |
| braccio sx: 4x STS3215 (pinza inclusa) + 1x SCS0009 + struttura | 305 g |
| braccio dx: 4x STS3215 (pinza inclusa) + 1x SCS0009 + struttura | 305 g |
| bacino: staffe anca + cablaggi | 90 g |
| gamba sx: 5x STS3215 + struttura + piede con gommino | 375 g |
| gamba dx: 5x STS3215 + struttura + piede con gommino | 375 g |
| **Totale** | **2675 g** |

I servo pesano circa 1,28 kg (22 STS3215 da circa 55 g e 5 SCS0009 da circa 13 g): quasi meta' del robot. Il modello MuJoCo usa le stesse masse (2,68 kg). Il bilancio va aggiornato con le masse reali del CAD.

## 3. Verifica in simulazione MuJoCo (prove statiche)

Modello `sim/scimmietta_v3.xml`: 27 giunti, attuatori di posizione con la coppia di stallo dei servo reali, attrito dei piedi in gomma. Coppie misurate a regime (N.m) contro la nominale dello STS3215 12 V (0,98 N.m):

| Prova | Esito | Giunto piu' caricato | Coppia | % nominale |
|---|---|---|---|---|
| In piedi, ginocchia piegate 30 gradi | stabile, baricentro a 21,8 cm | ginocchio | 0,16 | 16% |
| Appoggio su un piede (bacino inclinato, altra gamba sollevata di 5 cm) | stabile | ginocchio d'appoggio | 0,30 | 31% |
| Raccolta da terra: accovacciata + vita a 60 gradi, oggetto 100 g, con molla in vita | stabile, dita a 1,1 cm da terra | anca beccheggio | 0,68 | 69% |
| Stessa posa **senza** molla in vita | stabile | vita | 1,36 | 139% |
| Braccio teso in avanti con oggetto 100 g | stabile | vita | 0,38 | 39% |
| Testa inclinata in avanti al massimo | stabile | vita | 0,21 | 21% |

Immagini e video: `sim/risultati/` (in piedi, appoggio singolo, accovacciata con video della raccolta, braccio teso).

Cosa ci dice: da fermo il robot lavora con ampio margine. Due scoperte che hanno cambiato il progetto:
- **Raccolta da terra**: senza giunto in vita, la posa stabile piu' bassa (ricerca su 216 combinazioni di anca, ginocchio, caviglia, spalla e gomito) lascia le dita a 4,4-4,8 cm da terra. Con la vita: 1,1 cm. Correzione del 16 dicembre: nella prima versione la coppia della vita risultava bassa perche' il giunto era appoggiato al fine corsa e la reazione del fine corsa non veniva contata (segnalato dal thread movimenti). Contandola, la vita deve reggere 1,36 N.m: da qui la molla di compensazione, con cui la vita scende a circa 0 e il giunto piu' caricato diventa l'anca (0,68 N.m, 69%).
- **Appoggio singolo**: le caviglie della foto 20 (come Microduck e Open Duck) non hanno il rollio, quindi per stare su un piede il bacino si inclina di circa 25 gradi. In camminata succede in modo dinamico e molto meno marcato, ma il collo deve compensare: il rollio del collo con un micro servo arriva a meta' della sua coppia di stallo, per questo diventa uno STS3215.

## 4. Coppie in camminata (stima analitica, da confermare con RL)

Fattore dinamico x2 sui casi statici peggiori. Criterio: OK sotto la nominale (0,98 N.m); *margine ridotto* sotto il 60% dello stallo (1,76 N.m).

| Caso | Giunto | Statico (N.m) | Picco (N.m) | Esito |
|---|---|---|---|---|
| Appoggio singolo, ginocchio piegato 30 gradi | ginocchio (STS3215 12V) | 0.41 | 0.81 | OK |
| Appoggio singolo, baricentro a 2 cm avanti/indietro | caviglia beccheggio (STS3215 12V) | 0.52 | 1.03 | margine ridotto |
| Appoggio singolo, baricentro spostato sopra il piede d'appoggio | anca rollio (STS3215 12V) | 0.86 | 1.73 | margine ridotto |
| Accovacciata profonda per raccogliere (ginocchio 100 gradi), su 2 gambe | ginocchio (STS3215 12V) | 0.59 | 1.18 | margine ridotto |
| Busto piegato in avanti di 40 gradi per raccogliere, su 2 gambe | anca beccheggio (STS3215 12V) | 0.61 | 1.21 | margine ridotto |
| Rialzata da terra: braccia che spingono (40% del peso) | spalla beccheggio (STS3215 12V) | 0.43 | 0.87 | OK |
| Braccio teso orizzontale con oggetto da 100 g | spalla beccheggio (STS3215 12V) | 0.36 | 0.72 | OK |
| Avambraccio orizzontale con oggetto da 100 g | gomito (STS3215 12V) | 0.14 | 0.27 | OK |
| Polso con pinza e oggetto da 100 g | polso rotazione (SCS0009 6V) | 0.01 | 0.03 | OK |
| Collo: testa grande inclinata in avanti, baricentro testa a 4 cm | collo beccheggio (STS3215 12V) | 0.12 | 0.24 | OK |

Nessun caso critico. Il piu' delicato e' il **rollio d'anca** in appoggio singolo (picco stimato 1,7 N.m, sotto il 60% dello stallo). La simulazione statica mostra che, con il baricentro sopra il piede, la coppia reale e' molto piu' bassa: la policy RL dovra' imparare proprio questo. Contromisure: penalita' di coppia nella policy, controllo della temperatura dei servo, piano B con servo Feetech piu' forti su anca e caviglia.

### Presa
Per tenere 100 g servono circa 2.0 N di chiusura: un SCS0009 ne da' 2.5 N (margine troppo basso), uno STS3215 circa 25 N, da limitare in corrente per non stringere troppo.

## 4b. Verifica sulle mosse animate (dinamica inversa)

> Aggiunta il 16 dicembre 2026. Script `sim/coppie_mosse.py`, risultati completi in `sim/risultati/coppie_mosse.md`.

Le 16 mosse e 4 routine dello studio movimenti (`movimenti/traiettorie/`, PR 3) sono state passate nella dinamica inversa del modello: per ogni istante si calcola la coppia che ogni servo deve dare e la si confronta con quella che il servo riesce a dare **a quella velocita'** (curva coppia-velocita': lo STS3215 a 12 V fa 2,94 N.m da fermo e zero a 45 giri/min, cioe' 4,7 rad/s).

Risultato della prima passata: **le coppie andavano bene, il limite vero era la velocita' dei servo.** Il thread movimenti ha poi corretto le mosse (commit 548089b): con le nuove traiettorie e la molla in vita **tutte le 20 mosse e routine risultano OK** (uso massimo 51%, velocita' massima 78% di quella a vuoto).

Prima passata (traiettorie originali):

- **Coppie**: picchi sotto 0,92 N.m su tutti i giunti delle gambe (sotto la nominale), 1,8 N.m solo sulla vita nella mossa "raccoglie".
- **Camminata a 0,10 m/s**: le ginocchia girano al 94% della velocita' massima del servo, e a quella velocita' la coppia disponibile non basta (uso 139%). Cosi' com'e' non si puo' fare: va rallentato il passo (circa 0,06-0,07 m/s, oppure passi piu' corti a cadenza piu' bassa) o vanno valutati servo con rapporto di riduzione piu' basso (piu' veloci, meno coppia) per anche e ginocchia, da verificare con Feetech.
- **"Raccoglie"**: la vita regge 1,8 N.m di picco e 1,2 N.m medi (sopra la nominale: si scalderebbe). Con la posa di raccolta trovata in `sim/prove_statiche.py` (ginocchia piu' piegate, baricentro sopra i piedi) la vita scende sotto 0,1 N.m: conviene usare quella.
- **Orecchie**: gli scatti rapidi di "si/no" e delle routine superano la curva dei micro servo SCS0009 (uso 109%): basta renderli un po' piu' lenti.
- Tutte le altre mosse espressive (ascolta, cerca, curioso, indica, porge, scatta foto, si siede, sveglia, respiro) sono **OK**.

Correzioni applicate (seconda passata, tutte **OK**):
- camminata rallentata a 0,067 m/s con passi da 4 cm ogni 0,6 s: anca al 64% della velocita' a vuoto, uso 21%. Conta la lunghezza del passo piu' della cadenza;
- raccolta con la molla in vita: vita scarica, uso massimo 15%;
- scatti delle orecchie piu' morbidi.

Nota sulle caviglie: senza rollio di caviglia (come Microduck e Open Duck) la camminata animata fa dondolare il bacino fino a 17 gradi. La camminata allenata con RL (sezione 4c) non ne ha bisogno: cammina fino a 0,57 m/s e regge le spinte. Il rollio di caviglia per ora non si aggiunge.

## 4c. Camminata allenata con RL (19 dicembre 2026)

Allenamento gratuito su CPU con PPO in MuJoCo (`sim/rl/`): 10 servo delle gambe a 50 Hz, servo modellati come motori DC con la loro retta coppia-velocita', comandi fino a 0,6 m/s, disturbi casuali su masse, attrito, guadagno dei servo, tensione della batteria, ritardo e spinte. Valutazione sul modello completo a 2 ms, 35 episodi da 10 s per configurazione.

| Servo delle gambe | Velocita' massima senza cadute | Caviglia: picco (% stallo) | Caviglia: coppia media a 0,6 m/s | Costo in piu' |
|---|---|---|---|---|
| Tutte STS3215 | 0,56 m/s | 2,64 N.m (90%) | 1,09 N.m, sopra la nominale (0,98) | 0 |
| **STS3250 sulle caviglie** | **0,57 m/s** | **2,60 N.m (53%)** | **1,12 N.m, sotto la nominale (1,57)** | **circa +260 EUR** |
| STS3250 su anca beccheggio, ginocchio, caviglia | 0,49 m/s | 2,95 N.m (60%) | 1,03 N.m | circa +580 EUR |
| Tutte STS3250 | 0,54 m/s (1 caduta su 35) | 3,17 N.m (65%) | 1,04 N.m | circa +890 EUR |

- Tutte le configurazioni seguono i comandi fino a 0,4 m/s (errore massimo 0,035 m/s) e superano 0,49 m/s: **piu' veloce di Microduck** in simulazione.
- Il limite delle caviglie e' la **coppia**: con STS3215 si scalderebbero sopra 0,5 m/s. Anca beccheggio e ginocchio sono limitati dalla **velocita'** (saturano il 15-19% del tempo ad alta velocita') ma con coppie medie sotto la nominale. Anca imbardata e rollio sotto il 52% dello stallo.
- Con STS3250 sulle caviglie tutti gli STS3215 delle gambe restano sotto 1,7 N.m: il criterio della tappa 0 (picchi sotto 1,8 N.m) e' rispettato.
- Limiti: e' simulazione; le coppie da fermi sono piu' alte di quelle statiche perche' la policy si aggiusta di continuo; il ciclo del passo e' fisso a 0,5 s.


## 5. Energia e autonomia

| Consumo | Potenza media |
|---|---|
| Raspberry Pi 5 + AI HAT+ 2 (medio) | 8.0 W |
| Display, camera, audio, LED | 2.0 W |
| Servo in camminata (30% del tempo) | 10.5 W |
| Servo fermo in piedi o gesti (70% del tempo) | 5.6 W |
| **Totale medio** | **26.1 W** |

Batteria 3S1P Molicel P28A (18650, 2.800 mAh, fino a 35 A): 30 Wh, circa 160 g. Autonomia **circa 59 minuti** di uso misto. Con 3S2P (+150 g) circa 2 ore.

## 6. Elettronica e calcolo

- **Tre bus servo**: gambe e vita (9 STS3215 + 2 STS3250, stesso protocollo), braccia e collo (11 STS3215), micro servo SCS0009 a 6 V (polsi, orecchie, coda). Lettura e scrittura sincronizzate a 50 Hz.
- **Raspberry Pi 5 8 GB nel busto** per policy di camminata, controllo, sensori e logica. **AI HAT+ 2** dalla Fase 4 per la visione a bordo.
- **Voce e LLM** via cloud nell'MVP.
- **Sensori**: 2 IMU (busto e testa), ToF 8x8 sul petto, camera nella visiera, microfoni nelle orecchie, contatti nei piedi.
- **Visiera**: display LCD a barra dietro acrilico fumé curvo (un display curvo vero a questa scala e' raro e costoso).

## 7. Rischi principali

| Rischio | Probabilita' | Impatto | Mitigazione / piano B |
|---|---|---|---|
| Camminata reale diversa dalla simulazione | media | alto | partire da `microduck_rl` / Open Duck; misura di ritardi e attriti dei servo al banco; randomizzazione in sim; prove con robot appeso |
| Velocita' ottenuta solo in simulazione (0,57 m/s) | media | medio | gamba di prova per misurare ritardi, attriti e gioco dei servo veri, poi nuovo allenamento con quei numeri; in casa bastano 0,3 m/s |
| Spazio per i servo nella coscia da 5,7 cm | media | medio | servo montati in asse con la gamba, verifica nel CAD in Fase 1; piano B: altezza 48 cm |
| Testa grande: oscillazioni in camminata | media | medio | testa leggera (computer nel busto), IMU in testa, collo con servo grandi |
| Servo di anca e caviglia al limite in camminata | media | medio | STS3250 sulle caviglie (53% dello stallo in simulazione), controllo temperatura; se anca e ginocchio risultano lenti al banco, STS3250 anche li' (+320 EUR) |
| Rotture nelle cadute | alta | medio | paraurti in TPU, servo morbidi in caduta, parti stampate sostituibili, 2 servo di scorta |
| Costi oltre il budget | media | medio | acquisti a tappe, AI HAT+ 2 solo in Fase 4 |

## 8. Prossime verifiche

1. **Camminata RL in MuJoCo**: **fatta** (19 dicembre 2026, gratis su CPU, sezione 4c). Prossimo: rifare l'allenamento con i servo scelti e i dati misurati al banco, e aggiungere una modalita' "fermo" piu' tranquilla.
2. **Banco prova di una gamba** (5 servo + struttura stampata): temperatura e corrente in accovacciata.
3. **CAD in Fusion** con le masse reali: aggiornare `tools/fattibilita.py` e il modello di simulazione.
