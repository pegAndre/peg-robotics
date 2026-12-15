# BOM: testa / cervello (tappa 1)

> Versione 0.1 (15 dicembre 2026). **Prezzi indicativi**, da verificare al momento dell'acquisto: nel 2026 i prezzi di Raspberry Pi sono aumentati per la crisi delle memorie DRAM. Le voci gia' in possesso di Andrea non vanno ricomprate.

## Scelta del computer di bordo

| Opzione | Pro | Contro | Quando sceglierla |
|---|---|---|---|
| **Raspberry Pi 5 (8 GB)** + eventuale AI HAT (Hailo) | Economico, consumi bassi, enorme community, ottimo per servo e sensori | Visione e voce locali piu' lente senza acceleratore | Se Andrea ha gia' un Pi 5: si parte da qui |
| **Jetson Orin Nano (8 GB)** | GPU a bordo: rilevamento oggetti e riconoscimento vocale locali veloci | Costa di piu', consuma di piu', setup piu' complesso | Se Andrea ha gia' un Jetson, o se vogliamo piu' AI in locale |

Il calcolo pesante (LLM grande, training) gira comunque sul PC con GPU NVIDIA di Andrea o in cloud; il robot fa da client.

## Lista componenti

| # | Componente | Q.ta' | Esempio | Prezzo indicativo | Note |
|---|---|---|---|---|---|
| 1 | Computer di bordo | 1 | Raspberry Pi 5 8 GB (o Jetson Orin Nano) | 0 se gia' presente / 120-160 EUR (Pi 5) | vedi tabella sopra |
| 2 | Memoria | 1 | microSD 64 GB A2 o SSD NVMe + HAT | 10-35 EUR | SSD consigliato per affidabilita' |
| 3 | Camera grandangolare | 1 | Raspberry Pi Camera Module 3 Wide | 35-45 EUR | autofocus, HDR |
| 4 | Microfono array | 1 | ReSpeaker USB 4-Mic Array (o XVF3800) | 40-80 EUR | direzione della voce, cancellazione eco |
| 5 | Speaker + amplificatore | 1 | Speaker 3 W + modulo MAX98357A I2S | 8-15 EUR | |
| 6 | Display occhi | 1-2 | Display rotondo 1,28" GC9A01 (x2) o OLED/LCD 2" | 10-25 EUR | due occhi rotondi = piu' espressivo |
| 7 | Servo collo | 3-4 | Feetech STS3215 (stessi di Microduck e LeRobot SO-101) | 15-25 EUR cad. | servo seriali con encoder magnetico e feedback |
| 8 | Scheda driver servo | 1 | Waveshare Bus Servo Adapter (o simile) | 10-15 EUR | collega i servo via USB/UART |
| 9 | IMU | 1 | BNO085 / BNO055 | 15-30 EUR | serve anche al corpo bipede |
| 10 | Alimentazione testa | 1 | Step-down 5 V 5 A + 7,4 V per i servo | 15-25 EUR | in tappa 1 da alimentatore da banco o batteria temporanea |
| 11 | Pulsante d'emergenza + LED | 1 | pulsante a fungo piccolo, LED RGB | 5-10 EUR | |
| 12 | Struttura stampata 3D | - | PLA/PETG, viteria M2/M3, cuscinetti | 20-30 EUR | progettata in Fusion |
| 13 | Cavi e connettori | - | JST, XT30, cavi servo | 10-15 EUR | |

**Totale stimato tappa 1**: circa **150-300 EUR** se il computer di bordo e' gia' disponibile, circa 300-450 EUR se va comprato.

## Prossimi passi
1. Andrea conferma quale scheda e quale GPU ha.
2. Schema elettrico della testa (`hardware/schema-testa`).
3. Primo CAD della testa in Fusion e modello MuJoCo del collo per provare le animazioni.
