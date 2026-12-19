# BOM: scimmietta bipede v3 (faccia a visiera)

> Versione 0.5 (19 dicembre 2026). Allineata alle proporzioni della foto 20 approvata da Andrea (`docs/concept/20-foto-ia-visiera-cammina.png`, robot alto 46 cm) e allo studio di fattibilita' v2.1 (`docs/FATTIBILITA.md`), che aggiunge il giunto in vita, il rollio del collo con servo grande e, dalla camminata allenata con RL, **STS3250 sulle caviglie**, comprati con la tappa B mentre la gamba di prova usa servo economici (scelte di Andrea del 19 dicembre 2026; confronto in `sim/risultati/camminata_rl.md`). **Prezzi indicativi** IVA inclusa, da verificare al momento dell'ordine: nel 2026 Raspberry Pi e Jetson sono rincarati per la crisi delle memorie. Fornitori e link in `hardware/ACQUISTI.md`.

## Riepilogo servo

| Giunto | Q.ta' | Servo |
|---|---|---|
| Gambe: anca imbardata, anca rollio, anca beccheggio, ginocchio | 2x4 = 8 | STS3215 12 V |
| Gambe: caviglia | 2 | **STS3250 12 V** (50 kg.cm, piu' veloce; stesse misure dello STS3215) |
| Braccia: spalla beccheggio, spalla rollio, gomito, pinza | 2x4 = 8 | STS3215 12 V |
| Braccia: rotazione polso | 2 | SCS0009 6 V |
| Vita (busto che si piega in avanti) | 1 | STS3215 12 V |
| Collo: imbardata, beccheggio, inclinazione laterale | 3 | STS3215 12 V |
| Orecchie | 2 | SCS0009 6 V |
| Coda (scodinzolio) | 1 | SCS0009 6 V |
| **Totale** | **27** | **20 STS3215 + 2 STS3250 + 5 SCS0009** (+ scorte: 2 STS3215, 1 STS3250, 2 SCS0009) |

## Lista componenti

| # | Parte | Componente | Q.ta' | Prezzo indicativo |
|---|---|---|---|---|
| 1 | Servo | Feetech STS3215 12 V 30 kg.cm (C018 o C047) | 22 | 20-30 EUR cad. (440-660) |
| 1b | Servo | Feetech STS3250 12 V 50 kg.cm (C001), caviglie | 3 (2 + 1 scorta) | 104 EUR cad. (312) |
| 2 | Servo | Feetech SCS0009 6 V 2,3 kg.cm | 7 | 8-14 EUR cad. (55-100) |
| 3 | Servo | Adattatore bus servo USB (Waveshare Bus Servo Adapter A) | 3 | 10-15 EUR cad. (30-45) |
| 4 | Calcolo | Raspberry Pi 5 8 GB + dissipatore attivo | 1 | 130-180 EUR |
| 5 | Calcolo | Raspberry Pi AI HAT+ 2 (Hailo-10H), **solo dalla Fase 4** | 1 | 130-150 EUR |
| 6 | Calcolo | microSD 64 GB A2 | 1 | 10-15 EUR |
| 7 | Testa | Raspberry Pi Camera Module 3 Wide + cavo lungo | 1 | 35-45 EUR |
| 8 | Testa | Display LCD a barra 2-3" (ST7789, SPI) | 1 | 15-25 EUR |
| 9 | Testa | Visiera: lastra acrilico fumé 2 mm da termoformare (o PETG trasparente stampato + pellicola fumé) | 1 | 10-15 EUR |
| 10 | Testa | Microfoni: 2x INMP441 I2S nelle orecchie (oppure scheda ReSpeaker XVF3800 per cancellazione eco) | 1 set | 10 EUR (o 50-60 EUR) |
| 11 | Testa | Altoparlante 28-40 mm 2-3 W + amplificatore MAX98357A | 1 | 10-15 EUR |
| 12 | Testa | LED antenna + LED coda (WS2812 mini) | 3 | 5 EUR |
| 13 | Sensori | IMU BNO085 (busto e testa) | 2 | 20-30 EUR cad. (40-60) |
| 14 | Sensori | ToF 8x8 VL53L8CX su breakout | 1 | 20-30 EUR |
| 15 | Sensori | Sensori di contatto piedi (microswitch o FSR) | 4 | 5-15 EUR |
| 16 | Energia | Celle Molicel P28A 18650 2.800 mAh | 4 (3 + 1 scorta) | 5-7 EUR cad. (20-28) |
| 17 | Energia | BMS 3S 20 A con bilanciamento + portacelle/nichel | 1 | 10-15 EUR |
| 18 | Energia | Caricabatterie bilanciato 3S (o alimentatore 12,6 V per la base) | 1 | 30-60 EUR |
| 19 | Energia | Step-down 5 V 5 A (Pololu D36V50F5 o equivalente) | 1 | 15-25 EUR |
| 20 | Energia | Step-down 6 V per micro servo (Pololu D36V28F6 o equivalente) | 1 | 10-20 EUR |
| 21 | Energia | Pulsante STOP rosso a fungo 16-22 mm + interruttore generale + fusibile | 1 set | 10-15 EUR |
| 22 | Banco | Alimentatore da banco 12 V 10 A (per sviluppo senza batteria) | 1 | 20-30 EUR |
| 23 | Struttura | Barre o tubi in alluminio 6 mm (busto), 1 m | 1 | 5-10 EUR |
| 23b | Struttura | Molla torsionale di compensazione per la vita (circa 1,25 N.m/rad, 60-70 gradi di corsa) | 1-2 | 5-15 EUR |
| 24 | Struttura | Cuscinetti 6x10x3 e 8x12x3.5 (giunti passivi) | 20 | 10-15 EUR |
| 25 | Struttura | Viteria M2/M2,5/M3 inox + inserti filettati a caldo | kit | 20-30 EUR |
| 26 | Struttura | Filamento PETG (o PLA+) 2 kg, TPU 95A 0,5 kg, PA-CF o PETG-CF 0,5 kg | - | 70-100 EUR |
| 27 | Cablaggi | Cavi servo di ricambio, JST, XT30, cavo siliconico | - | 20-30 EUR |
| 28 | Ricarica | Base di ricarica: contatti a molla, piastra stampata | 1 | 15-25 EUR |
| 29 | Teleoperazione | Braccio "leader" per insegnare le prese: 5x STS3215 7,4 V + adattatore | 1 | 90-120 EUR |

## Totali per tappa (vedi `hardware/ACQUISTI.md`)

| Tappa | Cosa | Stima |
|---|---|---|
| A | Gamba di prova al banco (solo STS3215, servo economici di prova) | 210-305 EUR |
| B | Robot che cammina (seconda gamba, vita, busto, batteria, Raspberry Pi, 3 STS3250 per le caviglie con 1 scorta) | 765-1.010 EUR |
| C | Testa, collo (3 STS3215), orecchie, coda | 240-350 EUR |
| D | Braccia, pinze, braccio leader | 265-390 EUR |
| E | AI HAT+ 2 (Fase 4 percezione) | 130-150 EUR |
| **Totale** | | **circa 1.610-2.210 EUR** |

Hardware gia' disponibile: stampante 3D e saldatore. La camminata si allena **gratis su CPU** (`sim/rl/`, fatto il 19 dicembre 2026); anche per le prese si parte da risorse gratuite.

## Alternative per i servo delle gambe

Dalla camminata allenata con RL (`sim/risultati/camminata_rl.md`). Costi in piu' rispetto alla BOM v0.4 (solo STS3215), con 1 STS3250 di scorta.

| Configurazione | Velocita' massima in simulazione | Caviglia (% dello stallo) | Costo in piu' |
|---|---|---|---|
| Tutte STS3215 (BOM v0.4) | 0,56 m/s | 90%, si scalda sopra 0,5 m/s | 0 |
| **STS3250 sulle caviglie (questa BOM)** | **0,57 m/s** | **53%** | **circa +260 EUR** |
| STS3250 su anca beccheggio, ginocchio e caviglia | 0,49 m/s, nessun giunto in saturazione | 60% | circa +580 EUR |
| Tutte STS3250 | 0,54 m/s | 65% | circa +890 EUR |
