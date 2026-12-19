# Distinta pezzi punto per punto: scimmietta v3

> Versione 1.3 (19 dicembre 2026: gamba di prova con motori economici, STS3250 sulle caviglie dalla tappa B). Generata da `tools/distinta.py` (stessi dati in `hardware/distinta_pezzi.csv`, da aprire con Excel o Google Sheets). Parte da `hardware/BOM.md` v0.5, `hardware/ACQUISTI.md` v1.2, `docs/FATTIBILITA.md` v2.1 e `sim/risultati/camminata_rl.md`. **Prezzi indicativi** IVA inclusa, da ricontrollare al momento dell'ordine. **Le parti da stampare sono provvisorie**: l'elenco definitivo, con grammi e tempi esatti dello slicer, esce dal CAD Fusion. Date di ordini e stampe in `docs/GANTT.md`.

## Riepilogo

- **Da acquistare: 58 voci, 124 pezzi, 1.651-2.317 EUR** in 5 tappe.
- **Da stampare in 3D: 50 parti diverse, 110 pezzi, circa 89-125 h di stampa.**
- **Prima motori economici, poi quelli performanti** (scelta di Andrea del 19 dicembre): la gamba di prova della tappa A monta solo STS3215, caviglia compresa. I 3 STS3250 delle caviglie (2 + 1 scorta, 104 EUR l'uno) arrivano con la tappa B e si montano al posto degli STS3215: hanno le stesse misure, quindi non si ristampa niente. Con soli STS3215 la camminata in simulazione scalda le caviglie: le alternative considerate sono in fondo.
- Già disponibili: stampante 3D, saldatore, PC. La camminata è stata allenata gratis su CPU e anche le prese useranno solo risorse gratuite: 0 EUR invece dei 30-100 EUR della BOM v0.4.

| Tappa | Acquisti | Stampa 3D | Si ordina quando |
|---|---|---|---|
| Tappa A · Gamba di prova al banco | 255-390 EUR | 14-20 h | subito: la camminata in simulazione è pronta |
| Tappa B · Robot che cammina | 759-1.005 EUR | 36-51 h | la gamba di prova ha superato il banco |
| Tappa C · Testa, collo, orecchie, coda | 223-352 EUR | 16-24 h | la gamba ha superato il banco e il CAD della testa è pronto |
| Tappa D · Braccia, pinze, braccio leader | 284-420 EUR | 18-24 h | il robot cammina guidato (milestone M3) |
| Tappa E · Visione a bordo (solo se serve) | 130-150 EUR | - | all'inizio della Fase 4, solo se la visione sul PC non basta |
| Base di ricarica (serve nella Fase 6) | - | 5-6 h | si stampa a maggio, quando la stampante è libera (contatti già comprati in B23) |
| **Totale** | **1.651-2.317 EUR** | **89-125 h** | |

Rispetto alla BOM v0.5 (1.610-2.210 EUR) il totale è 1.651-2.317 EUR: entrano alcune voci che mancavano (segnate con ✚, motivo in fondo) e la seconda bobina di PETG-CF. La tappa A costa un po' di più di quanto scritto in `hardware/ACQUISTI.md` perché anticipa il filamento caricato carbonio e l'ugello temprato, che servono già per le staffe della prima gamba.

## Parte 1. Da acquistare

### Tappa A · Gamba di prova al banco (255-390 EUR)

| # | Pezzo | Specifica | Q.tà | Dove va | Prezzo | Dove comprarlo | Note |
|---|---|---|---|---|---|---|---|
| A01 | Feetech STS3215 12 V 30 kg.cm | versione 12 V (C018 o C047), non la 7,4 V | 6 | gamba sx, caviglia compresa (5) + 1 scorta | 120-180 EUR | OpenELAB (IT), RobotShop, store Feetech su AliExpress | motori economici di prova: lo STS3215 della caviglia lascia il posto allo STS3250 nella tappa B e diventa una scorta |
| A02 | Adattatore bus servo | Waveshare Bus Servo Adapter (A), USB | 1 | bus 1: gambe e vita | 10-15 EUR | Waveshare (sito o Amazon), OpenELAB | - |
| A03 | Alimentatore da banco 12 V 10 A | uscita a morsetti, per lavorare senza batteria | 1 | banco prova | 20-30 EUR | Amazon, AliExpress | - |
| A04 | Filamento PETG-CF (o PA-CF) | bobina 0,5 kg, 1,75 mm | 1 | staffe dei giunti | 20-30 EUR | Prusament, Bambu Lab, Sunlu, Amazon | abrasivo: serve l'ugello A05; il PA-CF va asciugato e stampato chiuso |
| A05 | Ugello in acciaio temprato 0,4 mm ✚ | compatibile con la tua stampante | 1 | stampante 3D | 10-25 EUR | Prusa, E3D, store della stampante | i filamenti caricati carbonio consumano gli ugelli in ottone; saltalo se ce l'hai già |
| A06 | Filamento PETG (o PLA+) | bobina 1 kg, 1,75 mm | 1 | piedi, supporti, banco | 20-25 EUR | Prusament, Bambu Lab, Sunlu, Amazon | - |
| A07 | Filamento TPU 95A | bobina 0,5 kg, 1,75 mm | 1 | suole, paraurti, punte delle dita | 15-20 EUR | Prusament, Bambu Lab, Sunlu, Amazon | - |
| A08 | Cuscinetti MR106ZZ | 6x10x3 mm | 10 | lato folle dei giunti | 5-8 EUR | Amazon, AliExpress | - |
| A09 | Cuscinetti MR128ZZ | 8x12x3,5 mm | 10 | lato folle dei giunti | 5-7 EUR | Amazon, AliExpress | - |
| A10 | Viteria inox M2, M2,5, M3 | kit assortito, testa cilindrica esagono incassato | 1 | tutto il robot | 10-15 EUR | Amazon, AliExpress | - |
| A11 | Inserti filettati a caldo M2, M2,5, M3 | kit assortito in ottone | 1 | tutte le parti stampate | 10-15 EUR | Amazon, AliExpress | - |
| A12 | Punta per inserti a caldo ✚ | per il tuo saldatore | 1 | attrezzi | 5-10 EUR | Amazon, AliExpress | saltala se ce l'hai già |
| A13 | Cavi servo di ricambio | 3 pin, 10-20 cm | 10 | collegamenti tra servo | 5-10 EUR | OpenELAB (IT), RobotShop, store Feetech su AliExpress | - |

### Tappa B · Robot che cammina (759-1.005 EUR)

| # | Pezzo | Specifica | Q.tà | Dove va | Prezzo | Dove comprarlo | Note |
|---|---|---|---|---|---|---|---|
| B01 | Feetech STS3215 12 V 30 kg.cm | versione 12 V (C018 o C047), non la 7,4 V | 5 | gamba dx senza caviglia (4), vita (1) | 100-150 EUR | OpenELAB (IT), RobotShop, store Feetech su AliExpress | la scorta è lo STS3215 tolto dalla caviglia della gamba di prova |
| B01b | Feetech STS3250 12 V 50 kg.cm | versione C001; stesse misure dello STS3215, 19,5 g in più | 3 | caviglie sx e dx (2) + 1 scorta | 312 EUR | OpenELAB (IT) a 103,95 EUR, store Feetech su AliExpress | scelta di Andrea del 19 dicembre, dalla camminata RL: con soli STS3215 le caviglie arrivano al 90% dello stallo e si scaldano |
| B02 | Adattatore bus servo | Waveshare Bus Servo Adapter (A), USB | 1 | bus 2: braccia e collo (nei primi test divide le gambe) | 10-15 EUR | Waveshare (sito o Amazon), OpenELAB | - |
| B03 | Raspberry Pi 5 8 GB | rivenditore ufficiale | 1 | busto | 120-165 EUR | RS Components Italia, Farnell, Melopero, OpenELAB | - |
| B04 | Dissipatore attivo Raspberry Pi 5 | Active Cooler ufficiale | 1 | busto | 5-15 EUR | RS Components Italia, Farnell, Melopero, OpenELAB | - |
| B05 | Scheda microSD 64 GB | classe A2 | 1 | busto | 10-15 EUR | RS Components Italia, Farnell, Melopero, OpenELAB | - |
| B06 | Alimentatore Raspberry Pi 27 W USB-C ✚ | ufficiale | 1 | per lavorare sul Pi al banco | 12-15 EUR | RS Components Italia, Farnell, Melopero, OpenELAB | - |
| B07 | IMU BNO085 | breakout (Adafruit o SparkFun) | 1 | busto | 20-30 EUR | Mouser, DigiKey, Melopero, Botland | - |
| B08 | Sensore ToF 8x8 VL53L8CX | breakout | 1 | petto | 20-30 EUR | Mouser, DigiKey, Melopero, Botland | - |
| B09 | Sensori di contatto piedi | microswitch o FSR | 4 | 2 per piede | 5-15 EUR | Mouser, DigiKey, Melopero, Botland | - |
| B10 | Celle Molicel P28A 18650 | 2.800 mAh, 35 A, meglio con linguette a saldare | 4 | pacco 3S nel busto (3 + 1 scorta) | 20-28 EUR | NKON (NL) | senza saldatrice a punti non saldare sulle celle: prendile con linguette già saldate |
| B11 | BMS 3S 20 A con bilanciamento | con portacelle o strisce di nichel | 1 | pacco batteria | 10-15 EUR | Amazon, AliExpress | - |
| B12 | Caricabatterie bilanciato 3S | oppure alimentatore 12,6 V CC/CV per la base | 1 | ricarica | 30-60 EUR | Amazon, AliExpress | - |
| B13 | Step-down 5 V 5 A | Pololu D36V50F5 o equivalente | 1 | alimenta il Raspberry Pi | 15-25 EUR | Pololu tramite distributori EU (Mouser, Robot-Italy) | - |
| B14 | Pulsante STOP rosso a fungo | 16-22 mm, contatto NC | 1 | petto | 5-8 EUR | Amazon, AliExpress | - |
| B15 | Interruttore generale | almeno 20 A | 1 | schiena | 2-4 EUR | Amazon, AliExpress | - |
| B16 | Portafusibile e fusibili | taglia da fissare nello schema elettrico | 1 | uscita batteria | 3-5 EUR | Amazon, AliExpress | - |
| B17 | Tubi o barre in alluminio 6 mm | 1 m | 1 | 4 barre del busto | 5-10 EUR | ferramenta, Leroy Merlin, Amazon | - |
| B18 | Molla torsionale di compensazione | circa 1,25 N.m/rad, 60-70 gradi di corsa | 2 | vita (1 + 1 scorta) | 5-15 EUR | cataloghi molle, Amazon | se non si trova pronta si stringe con la rigidezza misurata a banco |
| B19 | Filamento PETG (o PLA+) | bobina 1 kg, 1,75 mm | 1 | busto e gusci | 20-25 EUR | Prusament, Bambu Lab, Sunlu, Amazon | - |
| B20 | Connettori XT30 e JST | kit | 1 | batteria e sensori | 5-8 EUR | Amazon, AliExpress | - |
| B21 | Cavo siliconico | 14-16 AWG (potenza) e 22-24 AWG (segnali) | 1 | cablaggi | 7-10 EUR | Amazon, AliExpress | - |
| B22 | Guaina termorestringente e fascette | kit | 1 | cablaggi | 3-5 EUR | Amazon, AliExpress | - |
| B23 | Contatti a molla (pogo pin) e piastrine | per la base di ricarica | 1 | base e piedi o sedere del robot | 15-25 EUR | Amazon, AliExpress | - |

### Tappa C · Testa, collo, orecchie, coda (223-352 EUR)

| # | Pezzo | Specifica | Q.tà | Dove va | Prezzo | Dove comprarlo | Note |
|---|---|---|---|---|---|---|---|
| C01 | Feetech STS3215 12 V 30 kg.cm | versione 12 V (C018 o C047), non la 7,4 V | 3 | collo: imbardata, beccheggio, rollio | 60-90 EUR | OpenELAB (IT), RobotShop, store Feetech su AliExpress | - |
| C02 | Feetech SCS0009 6 V | micro servo 2,3 kg.cm | 5 | orecchie (2), coda (1), 2 scorte | 40-70 EUR | OpenELAB (IT), RobotShop, store Feetech su AliExpress | - |
| C03 | Adattatore bus servo | Waveshare Bus Servo Adapter (A), USB | 1 | bus 3: micro servo a 6 V | 10-15 EUR | Waveshare (sito o Amazon), OpenELAB | - |
| C04 | Step-down 6 V | Pololu D36V28F6 o equivalente | 1 | bus 3 | 10-20 EUR | Pololu tramite distributori EU (Mouser, Robot-Italy) | - |
| C05 | Raspberry Pi Camera Module 3 Wide | obiettivo grandangolare | 1 | visiera, al centro | 30-40 EUR | RS Components Italia, Farnell, Melopero, OpenELAB | - |
| C06 | Cavo camera per Raspberry Pi 5 ✚ | 22 pin -> 15 pin, 500 mm | 1 | dalla testa al busto attraverso il collo | 2-5 EUR | Waveshare, Adafruit, SparkFun | il Pi 5 ha il connettore piccolo: il cavo in dotazione con la camera non si collega |
| C07 | Display LCD a barra 2-3 pollici | ST7789, SPI, formato allungato | 1 | occhi dietro la visiera | 15-25 EUR | Waveshare, AliExpress | - |
| C08 | Lastra acrilico fumé 2 mm | da termoformare con lo stampo S35 | 1 | visiera | 10-15 EUR | negozi plexiglass online | alternativa: visiera stampata in PETG trasparente + pellicola fumé |
| C09 | Microfoni INMP441 | I2S | 2 | orecchie | 8-12 EUR | Mouser, DigiKey, Melopero, Botland | alternativa con cancellazione d'eco: ReSpeaker XVF3800, 50-60 EUR |
| C10 | Altoparlante 28-40 mm | 2-3 W | 1 | testa | 4-7 EUR | Amazon, AliExpress | - |
| C11 | Amplificatore MAX98357A | I2S | 1 | testa | 6-8 EUR | Mouser, DigiKey, Melopero, Botland | - |
| C12 | LED WS2812 mini | indirizzabili | 3 | antenna (1), punta coda (2) | 3-5 EUR | Amazon, AliExpress | - |
| C13 | IMU BNO085 | breakout | 1 | testa | 20-30 EUR | Mouser, DigiKey, Melopero, Botland | - |
| C14 | Cavetto siliconico sottile e guaina spiralata ✚ | 26-28 AWG, molto flessibile | 1 | cavi che passano nei 3 giunti del collo | 5-10 EUR | Amazon, AliExpress | - |

### Tappa D · Braccia, pinze, braccio leader (284-420 EUR)

| # | Pezzo | Specifica | Q.tà | Dove va | Prezzo | Dove comprarlo | Note |
|---|---|---|---|---|---|---|---|
| D01 | Feetech STS3215 12 V 30 kg.cm | versione 12 V (C018 o C047), non la 7,4 V | 8 | spalle (4), gomiti (2), pinze (2) | 160-240 EUR | OpenELAB (IT), RobotShop, store Feetech su AliExpress | - |
| D02 | Feetech SCS0009 6 V | micro servo 2,3 kg.cm | 2 | rotazione dei polsi | 16-28 EUR | OpenELAB (IT), RobotShop, store Feetech su AliExpress | - |
| D03 | Feetech STS3215 7,4 V per braccio leader | come il leader del braccio SO-101 | 5 | braccio leader per insegnare le prese | 70-95 EUR | OpenELAB (IT), RobotShop, store Feetech su AliExpress | - |
| D04 | Adattatore bus servo | Waveshare Bus Servo Adapter (A), USB | 1 | braccio leader | 10-15 EUR | Waveshare (sito o Amazon), OpenELAB | - |
| D05 | Alimentatore 5 V 3-4 A ✚ | jack o morsetti | 1 | braccio leader | 8-12 EUR | Amazon, AliExpress | - |
| D06 | Filamento PETG-CF (o PA-CF) ✚ | seconda bobina 0,5 kg | 1 | braccia, collo, ricambi | 20-30 EUR | Prusament, Bambu Lab, Sunlu, Amazon | comprala prima se la prima bobina finisce con la tappa B |

### Tappa E · Visione a bordo (solo se serve) (130-150 EUR)

| # | Pezzo | Specifica | Q.tà | Dove va | Prezzo | Dove comprarlo | Note |
|---|---|---|---|---|---|---|---|
| E01 | Raspberry Pi AI HAT+ 2 | Hailo-10H | 1 | sopra il Raspberry Pi 5 | 130-150 EUR | RS Components Italia, Farnell, Melopero, OpenELAB | solo dalla Fase 4, se la visione via Wi-Fi sul PC non basta |

## Parte 2. Da stampare in 3D

Stampante FDM con ugello da 0,4 mm. Le staffe dei giunti in PETG-CF o PA-CF (ugello temprato A05), i gusci in PETG o PLA+ nei colori caramello e crema, le parti morbide in TPU 95A. La colonna Tappa dice quanti pezzi stampare in ogni tappa: per le gambe la tappa B comprende la seconda gamba **e un set di ricambio**, perché le staffe sono le prime a rompersi nelle cadute.

### Gambe (26-38 h)

| # | Parte | Q.tà | Tappa | Materiale | Impostazioni | Tempo totale | Note |
|---|---|---|---|---|---|---|---|
| S01 | Staffa anca imbardata (dal bacino al servo) | 3 | A: 1, B: 2 | PETG-CF o PA-CF | 4 perimetri, 40% gyroid | 3-4,5 h | - |
| S02 | Staffa a U anca rollio | 3 | A: 1, B: 2 | PETG-CF o PA-CF | 4 perimetri, 40% gyroid | 3-4,5 h | - |
| S03 | Staffa anca beccheggio | 3 | A: 1, B: 2 | PETG-CF o PA-CF | 4 perimetri, 40% gyroid | 3-4,5 h | - |
| S04 | Coscia (contiene il servo del ginocchio, 5,7 cm) | 3 | A: 1, B: 2 | PETG-CF o PA-CF | 4 perimetri, 40% gyroid | 4,5-6 h | - |
| S05 | Stinco (contiene il servo della caviglia) | 3 | A: 1, B: 2 | PETG-CF o PA-CF | 4 perimetri, 40% gyroid | 4,5-6 h | - |
| S06 | Staffa caviglia (attacco del piede) | 3 | A: 1, B: 2 | PETG-CF o PA-CF | 4 perimetri, 40% gyroid | 1,5-3 h | - |
| S07 | Coperchio lato folle con sede cuscinetto | 12 | A: 4, B: 8 | PETG-CF o PA-CF | 4 perimetri, 40% gyroid | 1,8-3 h | - |
| S08 | Piede (struttura rigida, sedi dei microswitch) | 2 | A: 1, B: 1 | PETG | 3 perimetri, 25% | 3-4 h | - |
| S09 | Suola antiscivolo | 2 | A: 1, B: 1 | TPU 95A | 3 perimetri, 25% | 2-3 h | - |

### Banco prova (4-5,5 h)

| # | Parte | Q.tà | Tappa | Materiale | Impostazioni | Tempo totale | Note |
|---|---|---|---|---|---|---|---|
| S10 | Supporto banco per la gamba (si fissa al tavolo) ✚ | 1 | A: 1 | PLA o PETG | 3 perimetri, 25% | 3-4 h | - |
| S11 | Porta-zavorra da 1,2 kg sopra l'anca ✚ | 1 | A: 1 | PETG | 3 perimetri, 25% | 1-1,5 h | - |

### Bacino e vita (5-6 h)

| # | Parte | Q.tà | Tappa | Materiale | Impostazioni | Tempo totale | Note |
|---|---|---|---|---|---|---|---|
| S12 | Bacino (2 servo anca imbardata + attacco vita) | 1 | B: 1 | PETG-CF o PA-CF | 4 perimetri, 40% gyroid | 4-5 h | - |
| S13 | Staffa servo vita con sede della molla ✚ | 1 | B: 1 | PETG-CF o PA-CF | 4 perimetri, 40% gyroid | 1-1,5 h | - |

### Busto (12-17 h)

| # | Parte | Q.tà | Tappa | Materiale | Impostazioni | Tempo totale | Note |
|---|---|---|---|---|---|---|---|
| S14 | Piastra telaio inferiore (barre in alluminio + vita) | 1 | B: 1 | PETG | 4 perimetri, 40% gyroid | 1,5-2 h | - |
| S15 | Piastra telaio superiore (spalle e base del collo) | 1 | B: 1 | PETG | 4 perimetri, 40% gyroid | 1,5-2 h | - |
| S16 | Supporto Raspberry Pi 5 ed elettronica ✚ | 1 | B: 1 | PETG | 3 perimetri, 20% | 1-1,5 h | - |
| S17 | Vano batteria 3S ✚ | 1 | B: 1 | PETG | 3 perimetri, 25% | 1-1,5 h | - |
| S18 | Guscio petto crema (finestra ToF, foro STOP) | 1 | B: 1 | PETG o PLA+ | 2 perimetri, 15% | 3-4 h | - |
| S19 | Guscio schiena caramello | 1 | B: 1 | PETG o PLA+ | 2 perimetri, 15% | 3-4 h | - |
| S20 | Sportello batteria | 1 | B: 1 | PETG | 2 perimetri, 15% | 0,5-1 h | - |
| S21 | Attacco per l'imbracatura (prove da appeso) ✚ | 1 | B: 1 | PETG | 4 perimetri, 40% gyroid | 0,5-1 h | - |

### Paraurti (3,3-5,2 h)

| # | Parte | Q.tà | Tappa | Materiale | Impostazioni | Tempo totale | Note |
|---|---|---|---|---|---|---|---|
| S22 | Paraurti ginocchio | 2 | B: 2 | TPU 95A | 2 perimetri, 15% | 1-1,5 h | - |
| S23 | Paraurti schiena | 1 | B: 1 | TPU 95A | 2 perimetri, 15% | 1-1,5 h | - |
| S24 | Paraurti nuca | 1 | C: 1 | TPU 95A | 2 perimetri, 15% | 0,5-1 h | - |
| S25 | Paraurti gomito | 2 | D: 2 | TPU 95A | 2 perimetri, 15% | 0,8-1,2 h | - |

### Collo (2,2-3 h)

| # | Parte | Q.tà | Tappa | Materiale | Impostazioni | Tempo totale | Note |
|---|---|---|---|---|---|---|---|
| S26 | Staffa collo imbardata (sul busto) | 1 | C: 1 | PETG-CF o PA-CF | 4 perimetri, 40% gyroid | 0,8-1 h | - |
| S27 | Staffa collo beccheggio | 1 | C: 1 | PETG-CF o PA-CF | 4 perimetri, 40% gyroid | 0,8-1 h | - |
| S28 | Staffa collo rollio (attacco della testa) | 1 | C: 1 | PETG-CF o PA-CF | 4 perimetri, 40% gyroid | 0,8-1 h | - |

### Testa (11-16 h)

| # | Parte | Q.tà | Tappa | Materiale | Impostazioni | Tempo totale | Note |
|---|---|---|---|---|---|---|---|
| S29 | Telaio interno (display, camera, IMU, altoparlante) ✚ | 1 | C: 1 | PETG | 3 perimetri, 25% | 1-1,5 h | - |
| S30 | Guscio posteriore caramello | 1 | C: 1 | PETG o PLA+ | 2 perimetri, 15% | 3-4 h | - |
| S31 | Muso crema | 1 | C: 1 | PETG o PLA+ | 2 perimetri, 15% | 2-2,5 h | - |
| S32 | Orecchio con sede del micro servo e del microfono | 2 | C: 2 | PETG o PLA+ | 2 perimetri, 15% | 2-3 h | - |
| S33 | Cornice della visiera | 1 | C: 1 | PETG | 3 perimetri, 20% | 0,5-1 h | - |
| S34 | Antenna con diffusore LED ✚ | 1 | C: 1 | PETG trasparente | 2 perimetri, 15% | 0,2-0,5 h | - |
| S35 | Stampo per termoformare la visiera ✚ | 1 | C: 1 | PLA | 3 perimetri, 30% | 2-3 h | oppure visiera stampata in PETG trasparente al 100%, stesso tempo |

### Coda (2,8-4,4 h)

| # | Parte | Q.tà | Tappa | Materiale | Impostazioni | Tempo totale | Note |
|---|---|---|---|---|---|---|---|
| S36 | Base della coda con sede del micro servo | 1 | C: 1 | PETG | 3 perimetri, 25% | 0,5-1 h | - |
| S37 | Segmento della coda | 9 | C: 9 | PETG | 2 perimetri, 20% | 1,3-1,8 h | - |
| S38 | Snodo flessibile tra i segmenti | 9 | C: 9 | TPU 95A | 3 perimetri, 25% | 0,7-1,1 h | - |
| S39 | Punta della coda con diffusore LED | 1 | C: 1 | PETG trasparente | 2 perimetri, 15% | 0,2-0,5 h | - |

### Braccia (8-10 h)

| # | Parte | Q.tà | Tappa | Materiale | Impostazioni | Tempo totale | Note |
|---|---|---|---|---|---|---|---|
| S40 | Staffa spalla beccheggio (sul busto) | 2 | D: 2 | PETG-CF o PA-CF | 4 perimetri, 35% gyroid | 1,5-2 h | - |
| S41 | Staffa spalla rollio | 2 | D: 2 | PETG-CF o PA-CF | 4 perimetri, 35% gyroid | 1,5-2 h | - |
| S42 | Braccio (contiene il servo del gomito) | 2 | D: 2 | PETG-CF o PA-CF | 4 perimetri, 35% gyroid | 2-2,5 h | - |
| S43 | Avambraccio | 2 | D: 2 | PETG-CF o PA-CF | 4 perimetri, 35% gyroid | 1,5-2 h | - |
| S44 | Polso (sede del micro servo) | 2 | D: 2 | PETG-CF o PA-CF | 4 perimetri, 35% gyroid | 1-1,2 h | - |

### Pinze (3,7-5 h)

| # | Parte | Q.tà | Tappa | Materiale | Impostazioni | Tempo totale | Note |
|---|---|---|---|---|---|---|---|
| S45 | Palmo (sede del servo della pinza) | 2 | D: 2 | PETG | 3 perimetri, 30% | 2-2,5 h | - |
| S46 | Dito | 6 | D: 6 | PETG | 3 perimetri, 30% | 1,2-1,8 h | - |
| S47 | Punta morbida del dito | 6 | D: 6 | TPU 95A | 3 perimetri, 25% | 0,5-0,7 h | - |

### Braccio leader (6-8 h)

| # | Parte | Q.tà | Tappa | Materiale | Impostazioni | Tempo totale | Note |
|---|---|---|---|---|---|---|---|
| S48 | Parti del braccio leader (5 giunti + impugnatura a grilletto) ✚ | 1 | D: 1 | PLA | 3 perimetri, 20% | 6-8 h | un set completo |

### Base di ricarica (5-6 h)

| # | Parte | Q.tà | Tappa | Materiale | Impostazioni | Tempo totale | Note |
|---|---|---|---|---|---|---|---|
| S49 | Piastra della base con guide d'invito | 1 | base: 1 | PLA+ | 2 perimetri, 15% | 4-5 h | - |
| S50 | Supporto dei contatti a molla | 1 | base: 1 | PETG | 3 perimetri, 25% | 1-1,5 h | - |

## Voci nuove rispetto alla BOM (✚)

- **Ugello temprato (A05)**: i filamenti caricati carbonio consumano l'ottone in poche ore.
- **Punta per inserti a caldo (A12)**: tutte le viti delle parti stampate vanno su inserti filettati.
- **Alimentatore 27 W per il Raspberry Pi (B06)**: per lavorare sul software al banco senza batteria.
- **Cavo camera da 500 mm per Pi 5 (C06)**: il Pi 5 ha il connettore piccolo e la camera è nella testa, il computer nel busto.
- **Cavetto sottile per il collo (C14)**: i cavi di camera, display, audio e IMU passano in 3 giunti che ruotano.
- **Alimentatore 5 V per il braccio leader (D05)** e **seconda bobina PETG-CF (D06)**.
- **Stampe di supporto**: banco prova e porta-zavorra (S10, S11), staffa e sede della molla in vita (S13, la vita è arrivata con la fattibilità v2), supporto elettronica e vano batteria (S16, S17), attacco per le prove da appeso (S21), telaio interno della testa (S29), antenna (S34), stampo della visiera (S35), braccio leader (S48).

## Cose da decidere strada facendo

- ~~Servo delle caviglie~~: **deciso il 19 dicembre**, STS3250 solo sulle caviglie, dalla tappa B. Le opzioni considerate (da `sim/risultati/camminata_rl.md`, costi rispetto a tutte STS3215):
  - tutte STS3215: 0,56 m/s, caviglie al 90% dello stallo e calde sopra 0,5 m/s, 0 EUR in più;
  - **STS3250 solo sulle caviglie (scelta)**: 0,57 m/s, caviglie al 53%, circa +260 EUR;
  - STS3250 su anca beccheggio, ginocchio e caviglia: 0,49 m/s, nessun giunto saturo, circa +580 EUR;
  - tutte STS3250: 0,54 m/s, circa +890 EUR.
- **Rollio di caviglia**: 2 servo in più (circa +110 g e +50 EUR), si decide dopo la prima camminata RL (`docs/FATTIBILITA.md` sezione 4b). Non è nella distinta.
- **Microfoni**: 2 INMP441 (10 EUR) oppure ReSpeaker XVF3800 (50-60 EUR) se l'eco dell'altoparlante disturba il riconoscimento vocale.
- **Visiera**: acrilico termoformato sullo stampo S35, oppure PETG trasparente stampato con pellicola fumé.
