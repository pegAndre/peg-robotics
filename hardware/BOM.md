# BOM: scimmietta bipede (testa, gambe, braccia)

> Versione 0.1 (15 dicembre 2026). **Prezzi indicativi**, da verificare al momento dell'acquisto: nel 2026 i prezzi di Raspberry Pi sono aumentati per la crisi delle memorie DRAM. Le voci gia' in possesso di Andrea non vanno ricomprate.

## Scelta del computer di bordo

Andrea non ha ancora ne' scheda ne' GPU dedicata: si comprano. **Scelta: Raspberry Pi 5 8 GB + Raspberry Pi AI HAT+ 2 (Hailo-10H, 40 TOPS).**

| Opzione | Pro | Contro |
|---|---|---|
| **Raspberry Pi 5 8 GB + AI HAT+ 2** (scelta) | Rilevamento oggetti/persone accelerato a bordo, piccoli modelli vocali/LLM locali, consumi bassi (piu' autonomia), community enorme, stesso ecosistema di molti progetti open source di robotica | Meno potente di un Jetson per modelli grandi |
| Jetson Orin Nano Super 8 GB | GPU CUDA a bordo, piu' potenza | Prezzi Jetson aumentati fino al +101% a luglio 2026, consuma di piu', setup piu' complesso |
| Raspberry Pi 5 senza acceleratore | Economico | Visione lenta: non basta per UC2 e UC3 |

L'AI HAT+ 2 si puo' comprare in un secondo momento: per i primi test della testa (servo, occhi, voce via cloud) basta il Pi 5.

### Calcolo pesante senza GPU sul PC
- **Training RL** (camminata bipede, policy di bilanciamento) e fine-tuning dei modelli di visione: GPU in cloud a consumo, con **Hugging Face Jobs** (account gia' collegato) o Roboflow per i modelli di visione.
- **Simulazione MuJoCo** per provare animazioni e controllo: gira bene su CPU sul PC di Andrea.
- **LLM conversazionale**: via API cloud nell'MVP; piccoli modelli locali sull'AI HAT+ 2 per comandi semplici e funzionamento offline.
- Un PC con GPU NVIDIA non e' necessario per l'MVP; si rivaluta se i costi cloud diventano alti.

## Lista componenti

| # | Componente | Q.ta' | Esempio | Prezzo indicativo | Note |
|---|---|---|---|---|---|
| 1 | Computer di bordo | 1 | Raspberry Pi 5 8 GB + alimentatore ufficiale 27 W + dissipatore attivo | 130-180 EUR | prezzi Pi aumentati nel 2026 per la crisi DRAM |
| 1b | Acceleratore AI | 1 | Raspberry Pi AI HAT+ 2 (Hailo-10H) | 130-150 EUR | acquistabile in un secondo momento |
| 2 | Memoria | 1 | microSD 64 GB A2 | 10-15 EUR | l'AI HAT+ 2 occupa il PCIe, quindi niente SSD NVMe insieme senza HAT multiplo |
| 3 | Camera grandangolare | 1 | Raspberry Pi Camera Module 3 Wide | 35-45 EUR | autofocus, HDR |
| 4 | Microfono array | 1 | ReSpeaker USB 4-Mic Array (o XVF3800) | 40-80 EUR | direzione della voce, cancellazione eco |
| 5 | Speaker + amplificatore | 1 | Speaker 3 W + modulo MAX98357A I2S | 8-15 EUR | |
| 6 | Display occhi | 1-2 | Display rotondo 1,28" GC9A01 (x2) o OLED/LCD 2" | 10-25 EUR | due occhi rotondi = piu' espressivo |
| 7 | Servo collo | 3-4 | Feetech STS3215 (stessi di Microduck e LeRobot SO-101) | 15-25 EUR cad. | servo seriali con encoder magnetico e feedback |
| 7b | Servo orecchie | 2 | Micro servo seriali (es. Feetech SCS0009) | 15-25 EUR | |
| 8 | Scheda driver servo | 1 | Waveshare Bus Servo Adapter (o simile) | 10-15 EUR | collega i servo via USB/UART |
| 9 | IMU | 1 | BNO085 / BNO055 | 15-30 EUR | serve anche al corpo bipede |
| 10 | Alimentazione testa | 1 | Step-down 5 V 5 A + 7,4 V per i servo | 15-25 EUR | in tappa 1 da alimentatore da banco o batteria temporanea |
| 11 | Pulsante d'emergenza + LED | 1 | pulsante a fungo piccolo, LED RGB | 5-10 EUR | |
| 12 | Struttura stampata 3D | - | PLA/PETG, viteria M2/M3, cuscinetti | 20-30 EUR | progettata in Fusion |
| 13 | Cavi e connettori | - | JST, XT30, cavi servo | 10-15 EUR | |

**Totale stimato tappa 1** (testa con orecchie): circa **345-525 EUR** con Pi 5 e AI HAT+ 2, oppure circa **215-375 EUR** rimandando l'AI HAT+ 2.

## Gambe (tappa 2)

Gambe a 5 gradi di liberta' ciascuna (anca imbardata, rollio, beccheggio, ginocchio, caviglia), stessa impostazione di Microduck / Open Duck Mini, scalata per un robot di 35-45 cm e 2-3 kg.

| # | Componente | Q.ta' | Esempio | Prezzo indicativo | Note |
|---|---|---|---|---|---|
| 14 | Servo gambe | 10 (+2 di scorta) | Feetech STS3215 12 V 30 kg.cm | 20-30 EUR cad. (240-360 EUR) | coppia da verificare in simulazione: se non basta per anca e ginocchio si passa a servo piu' forti (es. Feetech STS3250 / HLS) |
| 15 | IMU corpo | 1 | BNO085 sul bacino | 15-30 EUR | la seconda IMU e' quella della testa |
| 16 | Sensori di contatto piedi | 4 | microswitch o FSR | 5-15 EUR | sapere quando il piede tocca terra |
| 17 | Batteria | 1-2 | Li-ion 3S o 4S 2.500-3.500 mAh + BMS | 35-60 EUR | portata in basso nel bacino per stabilita' |
| 18 | Base di ricarica | 1 | contatti a molla + alimentatore | 15-25 EUR | il robot si "siede" sopra |
| 19 | Sensore di distanza | 1 | ToF 8x8 (VL53L8CX) | 15-25 EUR | come Microduck, per ostacoli vicini |
| 20 | Struttura gambe | - | PETG/nylon caricato carbonio, cuscinetti, viteria, piedi in TPU | 30-50 EUR | deve sopportare le cadute |

**Totale stimato tappa 2**: circa **355-565 EUR** (budget di piano 300-450 EUR se si usano servo gia' acquistati per i test).

## Braccia leggere (tappa 3)

Due braccia corte da scimmietta, 4 gradi di liberta' + pinza a tre dita, piu' un braccio "leader" per insegnare le prese con LeRobot.

| # | Componente | Q.ta' | Esempio | Prezzo indicativo | Note |
|---|---|---|---|---|---|
| 21 | Servo spalla e gomito | 6 | Feetech STS3215 7,4 V | 15-20 EUR cad. (90-120 EUR) | spalle anche per rialzarsi da terra |
| 22 | Servo polso e pinza | 4 | Feetech SCS0009 o STS3032 (micro) | 8-15 EUR cad. (32-60 EUR) | leggeri per non sbilanciare |
| 23 | Camera sul polso | 1 | micro camera USB grandangolare | 20-35 EUR | almeno sul braccio "principale" |
| 24 | Braccio leader | 1 | 5 servo economici + struttura | 60-100 EUR | resta sul banco, per teleoperazione |
| 25 | Pinze a tre dita | 2 | stampate in TPU + PETG | 5-10 EUR | punte morbide |
| 26 | Struttura busto e braccia | - | PETG, viteria | 20-40 EUR | |

**Totale stimato tappa 3**: circa **230-365 EUR**.

## Nota sul computer di bordo per il bipede

Raspberry Pi 5 + AI HAT+ 2 pesa circa 100 g e consuma 8-15 W: si puo' usare, ma riduce l'autonomia. Alternativa da valutare in Fase 1: un computer piu' leggero a bordo (come la scheda RK3566 di Microduck) per camminata e sensori, con visione e LLM spostati sul PC o in cloud via Wi-Fi.

## Prossimi passi
1. Prima di comprare: modello MuJoCo della scimmietta e verifica in simulazione della coppia necessaria ai servo delle gambe.
2. Poi si ordinano Raspberry Pi 5 8 GB, camera e 12 servo STS3215 12 V per una prima gamba di prova e il collo.
3. Schema elettrico (`hardware/schema`).
4. Primo CAD della testa in Fusion e modello MuJoCo del collo per provare le animazioni.
