# Requisiti Peg Robotics (MVP)

> Milestone **M0**, versione 1.0 (15 dicembre 2026). Approvati da Andrea: 3 attivita' quotidiane e architettura "testa comune + corpi intercambiabili".

## 1. Visione

Una "scimmietta di casa": simpatica come Microduck, utile ogni giorno. Una **testa/cervello** comune (percezione, voce, personalita') si aggancia a un **corpo a ruote** (MVP, utilita') o a un **corpo bipede** (fascino, prima solo in simulazione).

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

## 3. Requisiti di personalita'
- Occhi animati su display, con almeno 6 espressioni (felice, curioso, assonnato, triste, sorpreso, concentrato).
- Collo con almeno 3 gradi di liberta' (sì, no, inclinazione), segue il volto di chi parla.
- Voce propria in italiano, risposta vocale entro 2 secondi dalla fine della domanda.
- Orecchie mobili (1 servo piccolo ciascuna o 1 servo per entrambe) per esprimere attenzione e umore.
- Due braccine espressive con almeno 2 gradi di liberta' ciascuna (salutare, indicare l'oggetto trovato in UC3); nell'MVP senza presa.
- Movimento "dondolante" da scimmietta durante gli spostamenti (corpo a ruote).

## 4. Requisiti tecnici

| Requisito | Valore MVP |
|---|---|
| Altezza totale | 30-45 cm |
| Peso (testa + corpo ruote) | meno di 4 kg |
| Velocita' massima | 0,5 m/s (0,3 m/s vicino alle persone) |
| Autonomia | almeno 2 ore di uso misto, ritorno automatico alla base sotto il 20% |
| Ostacoli superabili | soglie fino a 1,5 cm, tappeti bassi |
| Ambiente | un piano della casa, Wi-Fi disponibile |
| Rumore | inferiore a 50 dB in movimento a 1 m |

## 5. Sicurezza e privacy
- Arresto d'emergenza: pulsante fisico sul robot e comando vocale "stop".
- Paraurti o sensori di prossimita': si ferma prima di urti con persone e animali.
- Limiti di coppia sui servo del collo (niente pizzichi).
- Audio e video elaborati in locale quando possibile; nessuna registrazione continua salvata. Le chiamate a servizi cloud (LLM, sintesi vocale) sono esplicite e configurabili.
- Le foto del giro di guardia restano in casa (server locale) salvo invio al telefono richiesto.

## 6. Interfaccia testa / corpo
- Connettore meccanico unico (attacco a baionetta o a 4 viti) e connettore elettrico (alimentazione + USB o UART).
- Interfaccia software comune: `move(v, w)`, `stop()`, `get_odometry()`, `get_battery()`, `get_imu()`. Il cervello non sa se il corpo ha ruote o gambe.

## 7. Fuori dallo scope dell'MVP
Braccio e manipolazione, scale, piu' piani, corpo bipede reale (solo simulazione), riconoscimento di piu' persone diverse.

## 8. Da definire
- Budget totale (si procede a tappe, vedi `docs/PIANO.md`).
- Scale e soglie in casa.
