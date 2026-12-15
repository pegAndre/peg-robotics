# BOM: testa / cervello e braccia (tappe 1 e 1b)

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

## Busto e braccia (tappa 1b)

Due braccia ispirate al **SO-101 di LeRobot** (open source, 5 gradi di liberta' + pinza, servo STS3215), adattate all'aspetto da scimmietta, piu' due braccia "leader" economiche per insegnare i movimenti in teleoperazione.

| # | Componente | Q.ta' | Esempio | Prezzo indicativo | Note |
|---|---|---|---|---|---|
| 14 | Servo braccia "follower" | 12 | Feetech STS3215 12 V 30 kg.cm | 20-30 EUR cad. (240-360 EUR) | versione 12 V per piu' coppia |
| 15 | Servo braccia "leader" | 12 | Feetech STS3215 7,4 V | 15-20 EUR cad. (180-240 EUR) | solo per insegnare, restano sul banco |
| 16 | Driver bus servo | 2 | Waveshare Bus Servo Adapter | 20-30 EUR | uno per coppia follower/leader |
| 17 | Camera sul polso | 2 | Modulo camera USB piccolo grandangolare | 30-50 EUR | aiuta molto le policy di presa |
| 18 | Pinze / dita | 2 | stampate 3D in TPU + PETG | 5-10 EUR | punte morbide antiscivolo |
| 19 | Struttura busto e braccia | - | PETG, cuscinetti, viteria | 30-50 EUR | |

**Totale stimato tappa 1b**: circa **500-740 EUR**.

## Prossimi passi
1. Andrea ordina Raspberry Pi 5 8 GB, camera, servo per collo e un primo braccio follower + leader (kit SO-101) per iniziare i test di presa con LeRobot.
2. Schema elettrico della testa (`hardware/schema-testa`).
3. Primo CAD della testa in Fusion e modello MuJoCo del collo per provare le animazioni.
