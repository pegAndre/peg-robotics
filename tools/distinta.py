"""Distinta pezzi punto per punto della scimmietta v3: cosa si compra e cosa si stampa.

Uso: python3 tools/distinta.py
Scrive hardware/DISTINTA_PEZZI.md e hardware/distinta_pezzi.csv (apribile con
Excel o Google Sheets). I totali si calcolano qui: per cambiare un pezzo si
modificano le liste ACQUISTI e STAMPE e si rilancia lo script.

Fonti: hardware/BOM.md v0.5, hardware/ACQUISTI.md v1.2, docs/FATTIBILITA.md v2.1,
sim/risultati/camminata_rl.md.
Prezzi indicativi IVA inclusa, da ricontrollare al momento dell'ordine.
Le parti stampate sono provvisorie: l'elenco definitivo esce dal CAD Fusion.
"""
from __future__ import annotations

import csv
from dataclasses import dataclass
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent

TAPPE = {
    "A": "Tappa A · Gamba di prova al banco",
    "B": "Tappa B · Robot che cammina",
    "C": "Tappa C · Testa, collo, orecchie, coda",
    "D": "Tappa D · Braccia, pinze, braccio leader",
    "E": "Tappa E · Visione a bordo (solo se serve)",
    "F6": "Base di ricarica (serve nella Fase 6)",
}

# Fornitori (dettagli e link in hardware/ACQUISTI.md)
F_SERVO = "OpenELAB (IT), RobotShop, store Feetech su AliExpress"
F_WAVE = "Waveshare (sito o Amazon), OpenELAB"
F_PI = "RS Components Italia, Farnell, Melopero, OpenELAB"
F_SENS = "Mouser, DigiKey, Melopero, Botland"
F_POLOLU = "Pololu tramite distributori EU (Mouser, Robot-Italy)"
F_AMZ = "Amazon, AliExpress"
F_FIL = "Prusament, Bambu Lab, Sunlu, Amazon"
F_FERR = "ferramenta, Leroy Merlin, Amazon"


@dataclass
class Acquisto:
    codice: str
    tappa: str
    pezzo: str
    specifica: str
    qta: int
    dove_va: str
    prezzo: tuple[float, float]  # totale della riga, EUR
    fornitore: str
    nuovo: bool = False  # non c'era nella BOM v0.4
    note: str = ""


@dataclass
class Stampa:
    codice: str
    gruppo: str
    pezzo: str
    qta: dict[str, int]  # tappa -> pezzi
    materiale: str
    impostazioni: str
    ore_pezzo: tuple[float, float]
    nuovo: bool = False
    note: str = ""

    @property
    def qta_tot(self) -> int:
        return sum(self.qta.values())

    @property
    def ore(self) -> tuple[float, float]:
        n = self.qta_tot
        return (self.ore_pezzo[0] * n, self.ore_pezzo[1] * n)


STS = "Feetech STS3215 12 V 30 kg.cm"
STS50 = "Feetech STS3250 12 V 50 kg.cm"
STS50_SPEC = "versione C001; stesse misure dello STS3215, 19,5 g in più"
STS50_NOTE = ("scelta di Andrea del 19 dicembre, dalla camminata RL: con soli STS3215 le caviglie arrivano"
              " al 90% dello stallo e si scaldano")
F_STS50 = "OpenELAB (IT) a 103,95 EUR, store Feetech su AliExpress"
STS_SPEC = "versione 12 V (C018 o C047), non la 7,4 V"
SCS = "Feetech SCS0009 6 V"
BUS = "Adattatore bus servo"
BUS_SPEC = "Waveshare Bus Servo Adapter (A), USB"

ACQUISTI = [
    # ---------------- Tappa A ----------------
    Acquisto("A01", "A", STS, STS_SPEC, 6, "gamba sx, caviglia compresa (5) + 1 scorta", (120, 180), F_SERVO,
             note="motori economici di prova: lo STS3215 della caviglia lascia il posto allo STS3250 nella"
                  " tappa B e diventa una scorta"),
    Acquisto("A02", "A", BUS, BUS_SPEC, 1, "bus 1: gambe e vita", (10, 15), F_WAVE),
    Acquisto("A03", "A", "Alimentatore da banco 12 V 10 A", "uscita a morsetti, per lavorare senza batteria", 1,
             "banco prova", (20, 30), F_AMZ),
    Acquisto("A04", "A", "Filamento PETG-CF (o PA-CF)", "bobina 0,5 kg, 1,75 mm", 1, "staffe dei giunti",
             (20, 30), F_FIL, note="abrasivo: serve l'ugello A05; il PA-CF va asciugato e stampato chiuso"),
    Acquisto("A05", "A", "Ugello in acciaio temprato 0,4 mm", "compatibile con la tua stampante", 1,
             "stampante 3D", (10, 25), "Prusa, E3D, store della stampante", nuovo=True,
             note="i filamenti caricati carbonio consumano gli ugelli in ottone; saltalo se ce l'hai già"),
    Acquisto("A06", "A", "Filamento PETG (o PLA+)", "bobina 1 kg, 1,75 mm", 1, "piedi, supporti, banco",
             (20, 25), F_FIL),
    Acquisto("A07", "A", "Filamento TPU 95A", "bobina 0,5 kg, 1,75 mm", 1, "suole, paraurti, punte delle dita",
             (15, 20), F_FIL),
    Acquisto("A08", "A", "Cuscinetti MR106ZZ", "6x10x3 mm", 10, "lato folle dei giunti", (5, 8), F_AMZ),
    Acquisto("A09", "A", "Cuscinetti MR128ZZ", "8x12x3,5 mm", 10, "lato folle dei giunti", (5, 7), F_AMZ),
    Acquisto("A10", "A", "Viteria inox M2, M2,5, M3", "kit assortito, testa cilindrica esagono incassato", 1,
             "tutto il robot", (10, 15), F_AMZ),
    Acquisto("A11", "A", "Inserti filettati a caldo M2, M2,5, M3", "kit assortito in ottone", 1,
             "tutte le parti stampate", (10, 15), F_AMZ),
    Acquisto("A12", "A", "Punta per inserti a caldo", "per il tuo saldatore", 1, "attrezzi", (5, 10), F_AMZ,
             nuovo=True, note="saltala se ce l'hai già"),
    Acquisto("A13", "A", "Cavi servo di ricambio", "3 pin, 10-20 cm", 10, "collegamenti tra servo",
             (5, 10), F_SERVO),
    # ---------------- Tappa B ----------------
    Acquisto("B01", "B", STS, STS_SPEC, 5, "gamba dx senza caviglia (4), vita (1)", (100, 150), F_SERVO,
             note="la scorta è lo STS3215 tolto dalla caviglia della gamba di prova"),
    Acquisto("B01b", "B", STS50, STS50_SPEC, 3, "caviglie sx e dx (2) + 1 scorta", (312, 312), F_STS50,
             note=STS50_NOTE),
    Acquisto("B02", "B", BUS, BUS_SPEC, 1, "bus 2: braccia e collo (nei primi test divide le gambe)",
             (10, 15), F_WAVE),
    Acquisto("B03", "B", "Raspberry Pi 5 8 GB", "rivenditore ufficiale", 1, "busto", (120, 165), F_PI),
    Acquisto("B04", "B", "Dissipatore attivo Raspberry Pi 5", "Active Cooler ufficiale", 1, "busto",
             (5, 15), F_PI),
    Acquisto("B05", "B", "Scheda microSD 64 GB", "classe A2", 1, "busto", (10, 15), F_PI),
    Acquisto("B06", "B", "Alimentatore Raspberry Pi 27 W USB-C", "ufficiale", 1, "per lavorare sul Pi al banco",
             (12, 15), F_PI, nuovo=True),
    Acquisto("B07", "B", "IMU BNO085", "breakout (Adafruit o SparkFun)", 1, "busto", (20, 30), F_SENS),
    Acquisto("B08", "B", "Sensore ToF 8x8 VL53L8CX", "breakout", 1, "petto", (20, 30), F_SENS),
    Acquisto("B09", "B", "Sensori di contatto piedi", "microswitch o FSR", 4, "2 per piede", (5, 15), F_SENS),
    Acquisto("B10", "B", "Celle Molicel P28A 18650", "2.800 mAh, 35 A, meglio con linguette a saldare", 4,
             "pacco 3S nel busto (3 + 1 scorta)", (20, 28), "NKON (NL)",
             note="senza saldatrice a punti non saldare sulle celle: prendile con linguette già saldate"),
    Acquisto("B11", "B", "BMS 3S 20 A con bilanciamento", "con portacelle o strisce di nichel", 1, "pacco batteria",
             (10, 15), F_AMZ),
    Acquisto("B12", "B", "Caricabatterie bilanciato 3S", "oppure alimentatore 12,6 V CC/CV per la base", 1,
             "ricarica", (30, 60), F_AMZ),
    Acquisto("B13", "B", "Step-down 5 V 5 A", "Pololu D36V50F5 o equivalente", 1, "alimenta il Raspberry Pi",
             (15, 25), F_POLOLU),
    Acquisto("B14", "B", "Pulsante STOP rosso a fungo", "16-22 mm, contatto NC", 1, "petto", (5, 8), F_AMZ),
    Acquisto("B15", "B", "Interruttore generale", "almeno 20 A", 1, "schiena", (2, 4), F_AMZ),
    Acquisto("B16", "B", "Portafusibile e fusibili", "taglia da fissare nello schema elettrico", 1,
             "uscita batteria", (3, 5), F_AMZ),
    Acquisto("B17", "B", "Tubi o barre in alluminio 6 mm", "1 m", 1, "4 barre del busto", (5, 10), F_FERR),
    Acquisto("B18", "B", "Molla torsionale di compensazione", "circa 1,25 N.m/rad, 60-70 gradi di corsa", 2,
             "vita (1 + 1 scorta)", (5, 15), "cataloghi molle, Amazon",
             note="se non si trova pronta si stringe con la rigidezza misurata a banco"),
    Acquisto("B19", "B", "Filamento PETG (o PLA+)", "bobina 1 kg, 1,75 mm", 1, "busto e gusci", (20, 25), F_FIL),
    Acquisto("B20", "B", "Connettori XT30 e JST", "kit", 1, "batteria e sensori", (5, 8), F_AMZ),
    Acquisto("B21", "B", "Cavo siliconico", "14-16 AWG (potenza) e 22-24 AWG (segnali)", 1, "cablaggi",
             (7, 10), F_AMZ),
    Acquisto("B22", "B", "Guaina termorestringente e fascette", "kit", 1, "cablaggi", (3, 5), F_AMZ),
    Acquisto("B23", "B", "Contatti a molla (pogo pin) e piastrine", "per la base di ricarica", 1,
             "base e piedi o sedere del robot", (15, 25), F_AMZ),
    # ---------------- Tappa C ----------------
    Acquisto("C01", "C", STS, STS_SPEC, 3, "collo: imbardata, beccheggio, rollio", (60, 90), F_SERVO),
    Acquisto("C02", "C", SCS, "micro servo 2,3 kg.cm", 5, "orecchie (2), coda (1), 2 scorte", (40, 70), F_SERVO),
    Acquisto("C03", "C", BUS, BUS_SPEC, 1, "bus 3: micro servo a 6 V", (10, 15), F_WAVE),
    Acquisto("C04", "C", "Step-down 6 V", "Pololu D36V28F6 o equivalente", 1, "bus 3", (10, 20), F_POLOLU),
    Acquisto("C05", "C", "Raspberry Pi Camera Module 3 Wide", "obiettivo grandangolare", 1, "visiera, al centro",
             (30, 40), F_PI),
    Acquisto("C06", "C", "Cavo camera per Raspberry Pi 5", "22 pin -> 15 pin, 500 mm", 1,
             "dalla testa al busto attraverso il collo", (2, 5), "Waveshare, Adafruit, SparkFun", nuovo=True,
             note="il Pi 5 ha il connettore piccolo: il cavo in dotazione con la camera non si collega"),
    Acquisto("C07", "C", "Display LCD a barra 2-3 pollici", "ST7789, SPI, formato allungato", 1,
             "occhi dietro la visiera", (15, 25), "Waveshare, AliExpress"),
    Acquisto("C08", "C", "Lastra acrilico fumé 2 mm", "da termoformare con lo stampo S35", 1, "visiera",
             (10, 15), "negozi plexiglass online",
             note="alternativa: visiera stampata in PETG trasparente + pellicola fumé"),
    Acquisto("C09", "C", "Microfoni INMP441", "I2S", 2, "orecchie", (8, 12), F_SENS,
             note="alternativa con cancellazione d'eco: ReSpeaker XVF3800, 50-60 EUR"),
    Acquisto("C10", "C", "Altoparlante 28-40 mm", "2-3 W", 1, "testa", (4, 7), F_AMZ),
    Acquisto("C11", "C", "Amplificatore MAX98357A", "I2S", 1, "testa", (6, 8), F_SENS),
    Acquisto("C12", "C", "LED WS2812 mini", "indirizzabili", 3, "antenna (1), punta coda (2)", (3, 5), F_AMZ),
    Acquisto("C13", "C", "IMU BNO085", "breakout", 1, "testa", (20, 30), F_SENS),
    Acquisto("C14", "C", "Cavetto siliconico sottile e guaina spiralata", "26-28 AWG, molto flessibile", 1,
             "cavi che passano nei 3 giunti del collo", (5, 10), F_AMZ, nuovo=True),
    # ---------------- Tappa D ----------------
    Acquisto("D01", "D", STS, STS_SPEC, 8, "spalle (4), gomiti (2), pinze (2)", (160, 240), F_SERVO),
    Acquisto("D02", "D", SCS, "micro servo 2,3 kg.cm", 2, "rotazione dei polsi", (16, 28), F_SERVO),
    Acquisto("D03", "D", "Feetech STS3215 7,4 V per braccio leader", "come il leader del braccio SO-101", 5,
             "braccio leader per insegnare le prese", (70, 95), F_SERVO),
    Acquisto("D04", "D", BUS, BUS_SPEC, 1, "braccio leader", (10, 15), F_WAVE),
    Acquisto("D05", "D", "Alimentatore 5 V 3-4 A", "jack o morsetti", 1, "braccio leader", (8, 12), F_AMZ,
             nuovo=True),
    Acquisto("D06", "D", "Filamento PETG-CF (o PA-CF)", "seconda bobina 0,5 kg", 1, "braccia, collo, ricambi",
             (20, 30), F_FIL, nuovo=True,
             note="comprala prima se la prima bobina finisce con la tappa B"),
    # ---------------- Tappa E ----------------
    Acquisto("E01", "E", "Raspberry Pi AI HAT+ 2", "Hailo-10H", 1, "sopra il Raspberry Pi 5", (130, 150), F_PI,
             note="solo dalla Fase 4, se la visione via Wi-Fi sul PC non basta"),
]

CF = "PETG-CF o PA-CF"
STRUTT = "4 perimetri, 40% gyroid"
STRUTT35 = "4 perimetri, 35% gyroid"
GUSCIO = "2 perimetri, 15%"
MEDIO = "3 perimetri, 25%"

STAMPE = [
    # ---------------- Gambe ----------------
    Stampa("S01", "Gambe", "Staffa anca imbardata (dal bacino al servo)", {"A": 1, "B": 2}, CF, STRUTT, (1, 1.5)),
    Stampa("S02", "Gambe", "Staffa a U anca rollio", {"A": 1, "B": 2}, CF, STRUTT, (1, 1.5)),
    Stampa("S03", "Gambe", "Staffa anca beccheggio", {"A": 1, "B": 2}, CF, STRUTT, (1, 1.5)),
    Stampa("S04", "Gambe", "Coscia (contiene il servo del ginocchio, 5,7 cm)", {"A": 1, "B": 2}, CF, STRUTT,
           (1.5, 2)),
    Stampa("S05", "Gambe", "Stinco (contiene il servo della caviglia)", {"A": 1, "B": 2}, CF, STRUTT, (1.5, 2)),
    Stampa("S06", "Gambe", "Staffa caviglia (attacco del piede)", {"A": 1, "B": 2}, CF, STRUTT, (0.5, 1)),
    Stampa("S07", "Gambe", "Coperchio lato folle con sede cuscinetto", {"A": 4, "B": 8}, CF, STRUTT,
           (0.15, 0.25)),
    Stampa("S08", "Gambe", "Piede (struttura rigida, sedi dei microswitch)", {"A": 1, "B": 1}, "PETG", MEDIO,
           (1.5, 2)),
    Stampa("S09", "Gambe", "Suola antiscivolo", {"A": 1, "B": 1}, "TPU 95A", MEDIO, (1, 1.5)),
    # ---------------- Banco prova ----------------
    Stampa("S10", "Banco prova", "Supporto banco per la gamba (si fissa al tavolo)", {"A": 1}, "PLA o PETG",
           MEDIO, (3, 4), nuovo=True),
    Stampa("S11", "Banco prova", "Porta-zavorra da 1,2 kg sopra l'anca", {"A": 1}, "PETG", MEDIO, (1, 1.5),
           nuovo=True),
    # ---------------- Bacino e vita ----------------
    Stampa("S12", "Bacino e vita", "Bacino (2 servo anca imbardata + attacco vita)", {"B": 1}, CF, STRUTT, (4, 5)),
    Stampa("S13", "Bacino e vita", "Staffa servo vita con sede della molla", {"B": 1}, CF, STRUTT, (1, 1.5),
           nuovo=True),
    # ---------------- Busto ----------------
    Stampa("S14", "Busto", "Piastra telaio inferiore (barre in alluminio + vita)", {"B": 1}, "PETG", STRUTT,
           (1.5, 2)),
    Stampa("S15", "Busto", "Piastra telaio superiore (spalle e base del collo)", {"B": 1}, "PETG", STRUTT,
           (1.5, 2)),
    Stampa("S16", "Busto", "Supporto Raspberry Pi 5 ed elettronica", {"B": 1}, "PETG", "3 perimetri, 20%",
           (1, 1.5), nuovo=True),
    Stampa("S17", "Busto", "Vano batteria 3S", {"B": 1}, "PETG", MEDIO, (1, 1.5), nuovo=True),
    Stampa("S18", "Busto", "Guscio petto crema (finestra ToF, foro STOP)", {"B": 1}, "PETG o PLA+", GUSCIO, (3, 4)),
    Stampa("S19", "Busto", "Guscio schiena caramello", {"B": 1}, "PETG o PLA+", GUSCIO, (3, 4)),
    Stampa("S20", "Busto", "Sportello batteria", {"B": 1}, "PETG", GUSCIO, (0.5, 1)),
    Stampa("S21", "Busto", "Attacco per l'imbracatura (prove da appeso)", {"B": 1}, "PETG", STRUTT, (0.5, 1),
           nuovo=True),
    # ---------------- Paraurti ----------------
    Stampa("S22", "Paraurti", "Paraurti ginocchio", {"B": 2}, "TPU 95A", GUSCIO, (0.5, 0.75)),
    Stampa("S23", "Paraurti", "Paraurti schiena", {"B": 1}, "TPU 95A", GUSCIO, (1, 1.5)),
    Stampa("S24", "Paraurti", "Paraurti nuca", {"C": 1}, "TPU 95A", GUSCIO, (0.5, 1)),
    Stampa("S25", "Paraurti", "Paraurti gomito", {"D": 2}, "TPU 95A", GUSCIO, (0.4, 0.6)),
    # ---------------- Collo ----------------
    Stampa("S26", "Collo", "Staffa collo imbardata (sul busto)", {"C": 1}, CF, STRUTT, (0.75, 1)),
    Stampa("S27", "Collo", "Staffa collo beccheggio", {"C": 1}, CF, STRUTT, (0.75, 1)),
    Stampa("S28", "Collo", "Staffa collo rollio (attacco della testa)", {"C": 1}, CF, STRUTT, (0.75, 1)),
    # ---------------- Testa ----------------
    Stampa("S29", "Testa", "Telaio interno (display, camera, IMU, altoparlante)", {"C": 1}, "PETG", MEDIO,
           (1, 1.5), nuovo=True),
    Stampa("S30", "Testa", "Guscio posteriore caramello", {"C": 1}, "PETG o PLA+", GUSCIO, (3, 4)),
    Stampa("S31", "Testa", "Muso crema", {"C": 1}, "PETG o PLA+", GUSCIO, (2, 2.5)),
    Stampa("S32", "Testa", "Orecchio con sede del micro servo e del microfono", {"C": 2}, "PETG o PLA+", GUSCIO,
           (1, 1.5)),
    Stampa("S33", "Testa", "Cornice della visiera", {"C": 1}, "PETG", "3 perimetri, 20%", (0.5, 1)),
    Stampa("S34", "Testa", "Antenna con diffusore LED", {"C": 1}, "PETG trasparente", GUSCIO, (0.25, 0.5),
           nuovo=True),
    Stampa("S35", "Testa", "Stampo per termoformare la visiera", {"C": 1}, "PLA", "3 perimetri, 30%", (2, 3),
           nuovo=True, note="oppure visiera stampata in PETG trasparente al 100%, stesso tempo"),
    # ---------------- Coda ----------------
    Stampa("S36", "Coda", "Base della coda con sede del micro servo", {"C": 1}, "PETG", MEDIO, (0.5, 1)),
    Stampa("S37", "Coda", "Segmento della coda", {"C": 9}, "PETG", "2 perimetri, 20%", (0.15, 0.2)),
    Stampa("S38", "Coda", "Snodo flessibile tra i segmenti", {"C": 9}, "TPU 95A", MEDIO, (0.08, 0.12)),
    Stampa("S39", "Coda", "Punta della coda con diffusore LED", {"C": 1}, "PETG trasparente", GUSCIO, (0.25, 0.5)),
    # ---------------- Braccia ----------------
    Stampa("S40", "Braccia", "Staffa spalla beccheggio (sul busto)", {"D": 2}, CF, STRUTT35, (0.75, 1)),
    Stampa("S41", "Braccia", "Staffa spalla rollio", {"D": 2}, CF, STRUTT35, (0.75, 1)),
    Stampa("S42", "Braccia", "Braccio (contiene il servo del gomito)", {"D": 2}, CF, STRUTT35, (1, 1.25)),
    Stampa("S43", "Braccia", "Avambraccio", {"D": 2}, CF, STRUTT35, (0.75, 1)),
    Stampa("S44", "Braccia", "Polso (sede del micro servo)", {"D": 2}, CF, STRUTT35, (0.5, 0.6)),
    # ---------------- Pinze ----------------
    Stampa("S45", "Pinze", "Palmo (sede del servo della pinza)", {"D": 2}, "PETG", "3 perimetri, 30%", (1, 1.25)),
    Stampa("S46", "Pinze", "Dito", {"D": 6}, "PETG", "3 perimetri, 30%", (0.2, 0.3)),
    Stampa("S47", "Pinze", "Punta morbida del dito", {"D": 6}, "TPU 95A", MEDIO, (0.08, 0.12)),
    # ---------------- Braccio leader ----------------
    Stampa("S48", "Braccio leader", "Parti del braccio leader (5 giunti + impugnatura a grilletto)", {"D": 1},
           "PLA", "3 perimetri, 20%", (6, 8), nuovo=True, note="un set completo"),
    # ---------------- Base di ricarica ----------------
    Stampa("S49", "Base di ricarica", "Piastra della base con guide d'invito", {"F6": 1}, "PLA+", GUSCIO, (4, 5)),
    Stampa("S50", "Base di ricarica", "Supporto dei contatti a molla", {"F6": 1}, "PETG", MEDIO, (1, 1.5)),
]


def eur(a: float, b: float) -> str:
    if a == b:
        return f"{a:,.0f} EUR".replace(",", ".")
    return f"{a:,.0f}-{b:,.0f} EUR".replace(",", ".")


def ore(a: float, b: float) -> str:
    if a >= 5:  # i totali si arrotondano all'ora: sono stime
        return f"{a:.0f}-{b:.0f} h"

    def f(x: float) -> str:
        return f"{x:.1f}".rstrip("0").rstrip(".").replace(".", ",")
    return f"{f(a)}-{f(b)} h"


def totali_acquisti(tappa: str | None = None) -> tuple[float, float]:
    righe = [a for a in ACQUISTI if tappa is None or a.tappa == tappa]
    return sum(a.prezzo[0] for a in righe), sum(a.prezzo[1] for a in righe)


def ore_per_tappa(tappa: str) -> tuple[float, float]:
    lo = sum(s.ore_pezzo[0] * s.qta.get(tappa, 0) for s in STAMPE)
    hi = sum(s.ore_pezzo[1] * s.qta.get(tappa, 0) for s in STAMPE)
    return lo, hi


def qta_tappe(s: Stampa) -> str:
    return ", ".join(f"{'base' if t == 'F6' else t}: {n}" for t, n in s.qta.items())


def markdown() -> str:
    n_pezzi_comprati = sum(a.qta for a in ACQUISTI)
    n_pezzi_stampati = sum(s.qta_tot for s in STAMPE)
    tot = totali_acquisti()
    ore_tot = (sum(s.ore[0] for s in STAMPE), sum(s.ore[1] for s in STAMPE))
    r = [
        "# Distinta pezzi punto per punto: scimmietta v3",
        "",
        "> Versione 1.3 (19 dicembre 2026: gamba di prova con motori economici, STS3250 sulle caviglie dalla tappa B). Generata da `tools/distinta.py` (stessi dati in"
        " `hardware/distinta_pezzi.csv`, da aprire con Excel o Google Sheets). Parte da `hardware/BOM.md` v0.5,"
        " `hardware/ACQUISTI.md` v1.2, `docs/FATTIBILITA.md` v2.1 e `sim/risultati/camminata_rl.md`. **Prezzi indicativi** IVA inclusa, da"
        " ricontrollare al momento dell'ordine. **Le parti da stampare sono provvisorie**: l'elenco definitivo,"
        " con grammi e tempi esatti dello slicer, esce dal CAD Fusion. Date di ordini e stampe in `docs/GANTT.md`.",
        "",
        "## Riepilogo",
        "",
        f"- **Da acquistare: {len(ACQUISTI)} voci, {n_pezzi_comprati} pezzi, {eur(*tot)}** in 5 tappe.",
        f"- **Da stampare in 3D: {len(STAMPE)} parti diverse, {n_pezzi_stampati} pezzi, circa"
        f" {ore(*ore_tot)} di stampa.**",
        "- **Prima motori economici, poi quelli performanti** (scelta di Andrea del 19 dicembre): la gamba di prova"
        " della tappa A monta solo STS3215, caviglia compresa. I 3 STS3250 delle caviglie (2 + 1 scorta, 104 EUR"
        " l'uno) arrivano con la tappa B e si montano al posto degli STS3215: hanno le stesse misure, quindi non"
        " si ristampa niente. Con soli STS3215 la camminata in simulazione scalda le caviglie: le alternative"
        " considerate sono in fondo.",
        "- Già disponibili: stampante 3D, saldatore, PC. La camminata è stata allenata gratis su CPU e anche le"
        " prese useranno solo risorse gratuite: 0 EUR invece dei 30-100 EUR della BOM v0.4.",
        "",
        "| Tappa | Acquisti | Stampa 3D | Si ordina quando |",
        "|---|---|---|---|",
    ]
    quando = {
        "A": "subito: la camminata in simulazione è pronta",
        "B": "la gamba di prova ha superato il banco",
        "C": "la gamba ha superato il banco e il CAD della testa è pronto",
        "D": "il robot cammina guidato (milestone M3)",
        "E": "all'inizio della Fase 4, solo se la visione sul PC non basta",
        "F6": "si stampa a maggio, quando la stampante è libera (contatti già comprati in B23)",
    }
    for t, nome in TAPPE.items():
        acq = totali_acquisti(t)
        acq_s = eur(*acq) if acq[1] else "-"
        h = ore_per_tappa(t)
        h_s = ore(*h) if h[1] else "-"
        r.append(f"| {nome} | {acq_s} | {h_s} | {quando[t]} |")
    r.append(f"| **Totale** | **{eur(*tot)}** | **{ore(*ore_tot)}** | |")
    r += [
        "",
        f"Rispetto alla BOM v0.5 (1.610-2.210 EUR) il totale è {eur(*tot)}: entrano alcune voci che"
        " mancavano (segnate con ✚, motivo in fondo) e la seconda bobina di PETG-CF. La tappa A costa un po'"
        " di più di quanto scritto in `hardware/ACQUISTI.md` perché anticipa il filamento caricato carbonio e"
        " l'ugello temprato, che servono già per le staffe della prima gamba.",
        "",
        "## Parte 1. Da acquistare",
    ]
    for t, nome in TAPPE.items():
        righe = [a for a in ACQUISTI if a.tappa == t]
        if not righe:
            continue
        r += ["", f"### {nome} ({eur(*totali_acquisti(t))})", "",
              "| # | Pezzo | Specifica | Q.tà | Dove va | Prezzo | Dove comprarlo | Note |",
              "|---|---|---|---|---|---|---|---|"]
        for a in righe:
            segno = " ✚" if a.nuovo else ""
            r.append(f"| {a.codice} | {a.pezzo}{segno} | {a.specifica} | {a.qta} | {a.dove_va} | "
                     f"{eur(*a.prezzo)} | {a.fornitore} | {a.note or '-'} |")
    r += [
        "",
        "## Parte 2. Da stampare in 3D",
        "",
        "Stampante FDM con ugello da 0,4 mm. Le staffe dei giunti in PETG-CF o PA-CF (ugello temprato A05),"
        " i gusci in PETG o PLA+ nei colori caramello e crema, le parti morbide in TPU 95A. La colonna Tappa dice"
        " quanti pezzi stampare in ogni tappa: per le gambe la tappa B comprende la seconda gamba **e un set di"
        " ricambio**, perché le staffe sono le prime a rompersi nelle cadute.",
    ]
    gruppo = None
    for s in STAMPE:
        if s.gruppo != gruppo:
            gruppo = s.gruppo
            g = [x for x in STAMPE if x.gruppo == gruppo]
            g_ore = (sum(x.ore[0] for x in g), sum(x.ore[1] for x in g))
            r += ["", f"### {gruppo} ({ore(*g_ore)})", "",
                  "| # | Parte | Q.tà | Tappa | Materiale | Impostazioni | Tempo totale | Note |",
                  "|---|---|---|---|---|---|---|---|"]
        segno = " ✚" if s.nuovo else ""
        r.append(f"| {s.codice} | {s.pezzo}{segno} | {s.qta_tot} | {qta_tappe(s)} | {s.materiale} | "
                 f"{s.impostazioni} | {ore(*s.ore)} | {s.note or '-'} |")
    r += [
        "",
        "## Voci nuove rispetto alla BOM (✚)",
        "",
        "- **Ugello temprato (A05)**: i filamenti caricati carbonio consumano l'ottone in poche ore.",
        "- **Punta per inserti a caldo (A12)**: tutte le viti delle parti stampate vanno su inserti filettati.",
        "- **Alimentatore 27 W per il Raspberry Pi (B06)**: per lavorare sul software al banco senza batteria.",
        "- **Cavo camera da 500 mm per Pi 5 (C06)**: il Pi 5 ha il connettore piccolo e la camera è nella testa,"
        " il computer nel busto.",
        "- **Cavetto sottile per il collo (C14)**: i cavi di camera, display, audio e IMU passano in 3 giunti che"
        " ruotano.",
        "- **Alimentatore 5 V per il braccio leader (D05)** e **seconda bobina PETG-CF (D06)**.",
        "- **Stampe di supporto**: banco prova e porta-zavorra (S10, S11), staffa e sede della molla in vita"
        " (S13, la vita è arrivata con la fattibilità v2), supporto elettronica e vano batteria (S16, S17),"
        " attacco per le prove da appeso (S21), telaio interno della testa (S29), antenna (S34), stampo della"
        " visiera (S35), braccio leader (S48).",
        "",
        "## Cose da decidere strada facendo",
        "",
        "- ~~Servo delle caviglie~~: **deciso il 19 dicembre**, STS3250 solo sulle caviglie, dalla tappa B. Le"
        " opzioni"
        " considerate (da `sim/risultati/camminata_rl.md`, costi rispetto a tutte STS3215):",
        "  - tutte STS3215: 0,56 m/s, caviglie al 90% dello stallo e calde sopra 0,5 m/s, 0 EUR in più;",
        "  - **STS3250 solo sulle caviglie (scelta)**: 0,57 m/s, caviglie al 53%, circa +260 EUR;",
        "  - STS3250 su anca beccheggio, ginocchio e caviglia: 0,49 m/s, nessun giunto saturo, circa +580 EUR;",
        "  - tutte STS3250: 0,54 m/s, circa +890 EUR.",
        "- **Rollio di caviglia**: 2 servo in più (circa +110 g e +50 EUR), si decide dopo la prima camminata"
        " RL (`docs/FATTIBILITA.md` sezione 4b). Non è nella distinta.",
        "- **Microfoni**: 2 INMP441 (10 EUR) oppure ReSpeaker XVF3800 (50-60 EUR) se l'eco dell'altoparlante"
        " disturba il riconoscimento vocale.",
        "- **Visiera**: acrilico termoformato sullo stampo S35, oppure PETG trasparente stampato con pellicola"
        " fumé.",
        "",
    ]
    return "\n".join(r)


def scrivi_csv(percorso: Path) -> None:
    campi = ["codice", "tipo", "tappa", "gruppo", "pezzo", "specifica", "quantita", "quantita_per_tappa",
             "dove_va", "materiale", "impostazioni_stampa", "ore_stampa_min", "ore_stampa_max",
             "prezzo_min_eur", "prezzo_max_eur", "dove_comprarlo", "nuovo_rispetto_bom", "note", "stato"]
    with percorso.open("w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=campi)
        w.writeheader()
        for a in ACQUISTI:
            w.writerow({"codice": a.codice, "tipo": "acquisto", "tappa": a.tappa, "gruppo": "",
                        "pezzo": a.pezzo, "specifica": a.specifica, "quantita": a.qta,
                        "quantita_per_tappa": f"{a.tappa}: {a.qta}", "dove_va": a.dove_va,
                        "prezzo_min_eur": a.prezzo[0], "prezzo_max_eur": a.prezzo[1],
                        "dove_comprarlo": a.fornitore, "nuovo_rispetto_bom": "si" if a.nuovo else "",
                        "note": a.note, "stato": "da ordinare"})
        for s in STAMPE:
            w.writerow({"codice": s.codice, "tipo": "stampa 3D", "tappa": "/".join(s.qta), "gruppo": s.gruppo,
                        "pezzo": s.pezzo, "quantita": s.qta_tot, "quantita_per_tappa": qta_tappe(s),
                        "materiale": s.materiale, "impostazioni_stampa": s.impostazioni,
                        "ore_stampa_min": round(s.ore[0], 2), "ore_stampa_max": round(s.ore[1], 2),
                        "nuovo_rispetto_bom": "si" if s.nuovo else "", "note": s.note, "stato": "da stampare"})


def main() -> None:
    (ROOT / "hardware").mkdir(exist_ok=True)
    (ROOT / "hardware" / "DISTINTA_PEZZI.md").write_text(markdown(), encoding="utf-8")
    scrivi_csv(ROOT / "hardware" / "distinta_pezzi.csv")
    for t in TAPPE:
        print(f"{t:3} acquisti {eur(*totali_acquisti(t)):>16}   stampa {ore(*ore_per_tappa(t))}")
    print("TOT", eur(*totali_acquisti()), ore(sum(s.ore[0] for s in STAMPE), sum(s.ore[1] for s in STAMPE)))


if __name__ == "__main__":
    main()
