# Piano acquisti e stampa 3D: prototipo scimmietta v3

> Versione 1.1 (19 dicembre 2026; la 1.0 e' del 16 dicembre): STS3250 sulle caviglie, dalla camminata allenata con RL, comprati dalla tappa B: la gamba di prova usa solo STS3215 (scelte di Andrea del 19 dicembre 2026). Componenti e quantita' in `hardware/BOM.md`, motivazioni in `docs/FATTIBILITA.md`. Prezzi e disponibilita' **da ricontrollare al momento dell'ordine**. Regola: si compra una tappa alla volta, e si passa alla successiva solo quando la precedente ha superato la sua verifica.

## Dove comprare

| Categoria | Fornitore consigliato (Europa/Italia) | Alternative | Note |
|---|---|---|---|
| Servo Feetech STS3215 12 V, SCS0009 | [OpenELAB (sito italiano)](https://openelab.io/it/products/feetech-sts3215-c018-servo-12v), che ha anche l'[SCS0009](https://openelab.io/it/products/feetech-scs0009-ultra-compact-servo) | [RobotShop](https://www.robotshop.com/products/feetech-12v-30kgcm-magnetic-encoding-servo-sts3215), Seeed Studio, store Feetech ufficiale su AliExpress (piu' economico, 2-4 settimane) | verificare che sia la versione **12 V** (C018 o C047), non la 7,4 V |
| Servo Feetech STS3250 12 V (caviglie) | [OpenELAB (sito italiano)](https://openelab.io/it/products/feetech-sts3250-c001-ttl-servo), 103,95 EUR | store Feetech ufficiale su AliExpress | versione C001, 12 V; stesse misure dello STS3215 (45,2 x 24,7 x 35 mm) |
| Adattatore bus servo | Waveshare (sito ufficiale o Amazon) | OpenELAB, Seeed | "Bus Servo Adapter (A)" |
| Raspberry Pi 5 8 GB, Camera Module 3 Wide, AI HAT+ 2 | rivenditori ufficiali: [RS Components Italia](https://it.rs-online.com/web/p/raspberry-pi/0219255), Farnell Italia, Melopero | [OpenELAB](https://openelab.io/it/collections/boards-kits-ai), Kubii, The Pi Hut | evitare i rivenditori non ufficiali con sovrapprezzo |
| Celle Molicel P28A | [NKON](https://eu.nkon.nl/molicel-inr18650-p28a-2800mah-35a.html) (Paesi Bassi, specializzato) | negozi di batterie per svapo/modellismo affidabili | comprare celle originali: niente marketplace anonimi |
| BMS 3S, caricabatterie, step-down | Pololu (step-down D36V50F5 e D36V28F6) via distributori EU, BMS e caricatore su Amazon | AliExpress | |
| IMU BNO085, ToF VL53L8CX, microfoni INMP441, amplificatore MAX98357A | Mouser o DigiKey (Adafruit/SparkFun/Pololu), Melopero | Botland, Amazon | Mouser/DigiKey spediscono gratis sopra una soglia |
| Display a barra ST7789 | Waveshare | AliExpress, Amazon | scegliere formato allungato, 2-3 pollici |
| Filamento | Prusament, Bambu Lab, Sunlu | Amazon | PETG o PLA+ per gusci, TPU 95A per piedi e paraurti, PA-CF o PETG-CF per staffe dei giunti |
| Alluminio, acrilico fumé, viteria | ferramenta o Leroy Merlin per tubi da 6 mm; viteria inox e inserti a caldo su Amazon | negozi di plexiglass online | |

## Tappe di acquisto

### Tappa 0 (gratis): verifiche prima di comprare
- Modello MuJoCo della v3 con le proporzioni della foto 20: **fatto** (`sim/`), prove statiche superate.
- Camminata allenata con RL, gratis su CPU: **fatta** (19 dicembre 2026, `sim/risultati/camminata_rl.md`). Fino a 0,57 m/s senza cadute.
- Esito richiesto: coppie di picco sotto 1,8 N.m su tutti gli STS3215 delle gambe. **Superato con gli STS3250 sulle caviglie** (STS3215 sotto 1,7 N.m, caviglie al 53% dello stallo). Con soli STS3215 le caviglie arrivano a 2,6 N.m.

### Tappa A: gamba di prova al banco (circa 210-305 EUR)
- 6 STS3215 12 V (5 per una gamba, caviglia compresa, + 1 scorta), 1 adattatore bus servo, alimentatore da banco 12 V 10 A, 1 kg PETG + 0,5 kg TPU, viteria, inserti, cuscinetti.
- Servo economici di prova (scelta di Andrea): lo STS3250 della caviglia arriva con la tappa B, ha le stesse misure e si monta al posto dello STS3215, che poi passa alle braccia o fa da scorta. Per le prove al banco la caviglia con STS3215 basta: il limite si vede solo camminando veloce.
- Verifica: la gamba stampata regge il carico statico (zavorra di circa 1,2 kg) in accovacciata per 60 secondi senza superare 60 gradi C sui servo; misura di ritardi e attriti dei servo per la simulazione.

### Tappa B: il robot cammina (circa 765-1.010 EUR)
- 5 STS3215 12 V (seconda gamba senza caviglia, vita), 3 STS3250 12 V (le due caviglie + 1 scorta), 1 adattatore, Raspberry Pi 5 8 GB + dissipatore + microSD, IMU BNO085 busto, ToF, contatti piedi, 4 celle P28A + BMS + caricatore, step-down 5 V, pulsante STOP, alluminio, resto del filamento, cavi, base di ricarica.
- Verifica: milestone M3 (cammina guidato 10 minuti, si rialza).

### Tappa C: testa, collo, orecchie, coda (circa 240-350 EUR)
- 3 STS3215 (collo), 5 SCS0009 (orecchie, coda, 2 scorte), adattatore per il bus a 6 V, step-down 6 V, camera, display a barra, visiera, microfoni, altoparlante e amplificatore, LED, IMU testa.
- Verifica: espressioni sulla visiera, la testa segue un volto, voce in italiano.

### Tappa D: braccia e pinze (circa 265-390 EUR)
- 8 STS3215 (braccia e pinze), 2 SCS0009 (polsi), braccio leader per la teleoperazione.
- Verifica: milestone M4b (raccoglie 5 oggetti leggeri da terra).

### Tappa E: AI HAT+ 2 (circa 130-150 EUR)
- Solo all'inizio della Fase 4 percezione, se la visione via Wi-Fi sul PC non basta.

## Parti da stampare in 3D

Stime per una stampante FDM standard con ugello da 0,4 mm. I file arriveranno dal CAD Fusion in `hardware/cad/`.

| Parte | Q.ta' | Materiale | Impostazioni | Tempo stimato |
|---|---|---|---|---|
| Staffe giunti gamba (anca, coscia, stinco, caviglia) | 2 set | PA-CF o PETG-CF | 4 perimetri, 40% gyroid | 14-18 h |
| Piedi | 2 | PETG + suola TPU 95A | 3 perimetri, 25% | 5-6 h |
| Bacino | 1 | PA-CF o PETG-CF | 4 perimetri, 40% | 4-5 h |
| Telaio busto (piastre che tengono le barre in alluminio) | 2 | PETG | 4 perimetri, 40% | 3-4 h |
| Gusci busto (petto crema, schiena con vano batteria) | 2 | PETG o PLA+ | 2 perimetri, 15% | 7-9 h |
| Testa: guscio posteriore, muso crema, orecchie | 4 | PETG o PLA+ | 2 perimetri, 15% | 8-10 h |
| Visiera (se non termoformata) | 1 | PETG trasparente + pellicola fumé | 3 perimetri, 100% | 2-3 h |
| Staffe collo | 1 set | PETG-CF | 4 perimetri, 40% | 2-3 h |
| Braccia: spalla, braccio, avambraccio, polso | 2 set | PETG-CF | 4 perimetri, 35% | 10-12 h |
| Pinze a tre dita + punte morbide | 2 | PETG + TPU 95A | 3 perimetri, 30% | 4-5 h |
| Coda: segmenti e snodi | 8-10 | PETG + TPU per gli snodi | 2 perimetri, 20% | 3-4 h |
| Paraurti (ginocchia, gomiti, testa, schiena) | 6-8 | TPU 95A | 2 perimetri, 15% | 4-6 h |
| Base di ricarica | 1 | PLA+ | 2 perimetri, 15% | 5-6 h |
| **Totale** | | circa 1,8-2,2 kg di filamento | | **circa 70-90 ore di stampa** |

Consiglio pratico: stampare due volte le staffe delle gambe fin dall'inizio, perche' sono le parti che si rompono nelle prime cadute.
