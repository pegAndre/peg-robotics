# Requisiti Peg Robotics (MVP)

> Milestone **M0**, versione 1.1 (15 dicembre 2026). Approvati da Andrea: 3 attivita' quotidiane e architettura "testa comune + corpi intercambiabili". Aggiunti in v1.1: aspetto realistico da scimmietta, agilita' e manipolazione di oggetti nell'MVP (UC4).

## 1. Visione

Una "scimmietta di casa" dall'aspetto realistico: simpatica come Microduck, agile, capace di spostare oggetti, utile ogni giorno. Una **testa/cervello** comune (percezione, voce, personalita') si aggancia a un **corpo a ruote** (MVP, utilita') o a un **corpo bipede** (fascino, prima solo in simulazione).

## 2. Casi d'uso (scenari)

### UC1. Buongiorno e routine
Alle 7:30 il robot lascia la base, raggiunge la stanza dove ti vede, ti guarda, inclina la testa e saluta. Dice meteo e impegni del giorno, ricorda i promemoria (farmaci, acqua, pause) e chiede conferma. Registra cosa e' stato fatto. La sera, su richiesta o a un orario, ripassa cosa resta.

Criteri di accettazione:
- parte da solo all'orario impostato e trova la persona in almeno 8 casi su 10 (casa su un piano);
- legge meteo e calendario reali;
- i promemoria non confermati vengono ripetuti dopo un intervallo configurabile.

### UC2. Giro di guardia
Quando dici "esco" o "buonanotte" (o da remoto via telefono), il robot visita una lista di punti di controllo (fornelli, finestre, porta, luci). In ognuno scatta una foto, valuta lo stato e alla fine manda un riepilogo con foto sul telefono.

Criteri di accettazione:
- visita tutti i punti di controllo e torna alla base in meno di 10 minuti;
- il riepilogo arriva sul telefono con una foto per punto;
- segnala correttamente lo stato (aperto/chiuso, acceso/spento) in almeno 8 casi su 10 sui punti dove e' verificabile a vista.

### UC3. "Dove ho lasciato...?"
Durante i giri e gli spostamenti il robot registra dove vede gli oggetti abituali (chiavi, occhiali, telefono, telecomando, portafoglio) con posizione sulla mappa e ora. Alla domanda risponde ("le chiavi erano sul tavolo della cucina alle 18:40") e, se chiesto, ti accompagna li'.

Criteri di accettazione:
- riconosce i 5 oggetti in almeno 7 casi su 10 a 1,5 m di distanza;
- risponde con stanza e ora dell'ultimo avvistamento;
- accompagna fino al punto con errore inferiore a 1 m.

### UC4. Riordino e "portami..."
Su richiesta ("metti a posto il soggiorno") o a orario, il robot individua oggetti piccoli fuori posto sul pavimento o sul tavolo basso, li prende e li mette in una cesta o nel posto assegnato. Su comando ("portami il telecomando") trova l'oggetto (riusa UC3), lo prende e te lo consegna in mano.

Criteri di accettazione:
- prende oggetti fino a 300 g e 10 cm di larghezza da pavimento e piani fino a 75 cm;
- riordina 5 oggetti tipici in una cesta con successo in almeno 7 casi su 10 per oggetto;
- consegna in mano: si ferma a distanza sicura, porge l'oggetto e apre la pinza solo quando sente la presa della persona.

## 3. Requisiti di personalita' e aspetto
- Occhi animati su display, con almeno 6 espressioni (felice, curioso, assonnato, triste, sorpreso, concentrato).
- Collo con almeno 3 gradi di liberta' (sì, no, inclinazione), segue il volto di chi parla.
- Voce propria in italiano, risposta vocale entro 2 secondi dalla fine della domanda.
- Orecchie mobili (1 servo piccolo ciascuna o 1 servo per entrambe) per esprimere attenzione e umore.
- Aspetto **realistico** da scimmietta (proporzioni, colori e pelo/rivestimento morbido credibili), non cartoon.
- Due braccia con 5 gradi di liberta' + pinza ciascuna, usate sia per prendere oggetti (UC4) sia per gesti espressivi (salutare, indicare).
- Movimenti agili e fluidi "da scimmia": accelerazioni rapide ma morbide, rotazione sul posto, busto che si abbassa per guardare e prendere.

## 4. Requisiti tecnici

| Requisito | Valore MVP |
|---|---|
| Altezza totale | 55-70 cm, busto sollevabile di circa 25 cm (portata da terra a 75 cm) |
| Peso (testa + braccia + corpo ruote) | meno di 9 kg |
| Velocita' massima | 1 m/s (0,3 m/s vicino alle persone), rotazione sul posto in meno di 2 s |
| Carico per braccio | 300 g a braccio steso |
| Autonomia | almeno 2 ore di uso misto, ritorno automatico alla base sotto il 20% |
| Ostacoli superabili | soglie fino a 1,5 cm, tappeti bassi |
| Ambiente | un piano della casa, Wi-Fi disponibile |
| Rumore | inferiore a 50 dB in movimento a 1 m |

## 5. Sicurezza e privacy
- Arresto d'emergenza: pulsante fisico sul robot e comando vocale "stop".
- Paraurti o sensori di prossimita': si ferma prima di urti con persone e animali.
- Limiti di coppia e velocita' su collo e braccia, pinze che non schiacciano le dita, braccia rientrate durante gli spostamenti veloci.
- Audio e video elaborati in locale quando possibile; nessuna registrazione continua salvata. Le chiamate a servizi cloud (LLM, sintesi vocale) sono esplicite e configurabili.
- Le foto del giro di guardia restano in casa (server locale) salvo invio al telefono richiesto.

## 6. Interfaccia testa / corpo
- Il modulo comune e' testa + busto con braccia. Connettore meccanico unico (attacco a 4 viti) e connettore elettrico (alimentazione + USB o UART) verso il corpo.
- Interfaccia software comune: `move(v, w)`, `stop()`, `get_odometry()`, `get_battery()`, `get_imu()`. Il cervello non sa se il corpo ha ruote o gambe.

## 7. Fuori dallo scope dell'MVP
Oggetti pesanti (oltre 300 g) o fragili di valore, aprire porte e cassetti, scale, piu' piani, corpo bipede reale (solo simulazione), riconoscimento di piu' persone diverse.

## 8. Da definire
- Budget totale (si procede a tappe, vedi `docs/PIANO.md`).
- Scale e soglie in casa.
