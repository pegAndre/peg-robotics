# Studio dei comportamenti: come si incastrano nel corpo

> Versione 1.1 (16 dicembre 2026). Robot: scimmietta v3 con visiera, proporzioni della foto 20 (`docs/concept/20-foto-ia-visiera-cammina.png`), 46 cm, 27 giunti (scheletro di `sim/`). Le mosse citate sono in `docs/MOVIMENTI.md` e nei video `docs/movimenti/video/`. Il vocabolario espressivo (visiera, LED, orecchie) e' codice: `movimenti/linguaggio.py`.

## In breve

- Il comportamento del robot e' organizzato in **cinque strati**: riflessi di sicurezza, stato interno, compiti, carattere, cervello LLM. Uno strato sopra puo' sempre interrompere quelli sotto.
- Il corpo ha **15 canali** (gambe, vita, braccia, pinze, collo, orecchie, coda, visiera, LED, voce, e i sensori). Ogni canale ha **un solo padrone alla volta**: il compito prende i canali "di lavoro" (gambe, braccio destro, collo quando serve la camera) e il carattere usa solo quelli liberi (visiera, orecchie, coda, LED).
- Tre vincoli del corpo decidono molte regole:
  1. **La camera e' nella visiera**: ogni gesto della testa sposta l'inquadratura. Quando un compito usa la camera (foto, ricerca, presa), il collo e' del compito e le emozioni passano solo da visiera, orecchie e coda.
  2. **I microfoni sono nelle orecchie, che si muovono**: mentre ascolta, le orecchie si fermano "attente" in avanti e la coda smette di scodinzolare (meno rumore dei servo, direzione del suono stabile).
  3. **La camminata e' lenta** (0,067 m/s, limitata dalle ginocchia, vedi `docs/MOVIMENTI.md`) e, senza rollio di caviglia, **fa dondolare il busto di circa 14 gradi**: mentre cammina le braccia restano vicine al corpo e fanno solo piccoli gesti, le foto si scattano da fermo e non si cammina mentre si raccoglie. Per i compiti conta piu' la pazienza che la velocita': 5 metri in poco piu' di un minuto.
- Le 4 attivita' quotidiane sono **alberi di comportamento** costruiti con le stesse 16 mosse; ogni attivita' ha la sua gestione degli errori (persona non trovata, oggetto non trovato, caduta, batteria bassa).

## 1. Architettura a strati

| Strato | Dove gira | Cosa fa | Puo' interrompere |
|---|---|---|---|
| 1. Riflessi di sicurezza | Raspberry Pi (ciclo a 50 Hz) + pulsante STOP cablato | STOP premuto o "stop" detto: servo morbidi, LED coda rosso. Caduta (IMU): servo morbidi, poi routine per rialzarsi. Ostacolo vicino (ToF petto, sotto 15 cm): si ferma. Servo sopra 65 gradi C o corrente alta: pausa. Pinza: limite di corrente. Batteria sotto il 10%: si siede dove si trova | tutto |
| 2. Stato interno | Pi | Variabili lente: **energia** (batteria), **socialita'** (tempo dall'ultima interazione), **attenzione** (c'e' una persona? c'e' un suono?). Modulano velocita' dei gesti, espressione di base e quando proporre qualcosa | strati 3-4 (es. batteria sotto 25%: va in carica) |
| 3. Compiti | Pi | Le 4 attivita' (Buongiorno, Giro di guardia, Dove ho lasciato, Riordino) piu' la ricarica, come alberi di comportamento | strato 4 |
| 4. Carattere | Pi | Respiro, sguardo che segue la stanza, scodinzolio, orecchie vive, sonnecchiare sulla base. Riempie i tempi morti e usa solo i canali liberi | niente |
| 5. Cervello (LLM) | cloud, chiamato dal Pi | Capisce la richiesta e sceglie il compito chiamando "strumenti": `saluta`, `vai_a`, `cerca_oggetto`, `scatta_foto`, `raccogli`, `porgi`, `indica`, `ricorda`. Non comanda mai i servo direttamente | avvia o annulla compiti (strato 3) |

Regola d'oro: **l'LLM propone, gli strati 1-3 decidono**. Un comando a voce non puo' scavalcare un riflesso di sicurezza o i limiti di una mossa.

## 2. I canali del corpo

| Canale | Hardware | Chi lo usa di solito | Note di convivenza |
|---|---|---|---|
| Gambe (10 giunti) | 10 STS3215, bus gambe | compito (camminare, accovacciarsi) | la camminata e' una policy RL che riceve solo `move(v, w)`; le altre mosse delle gambe sono keyframe |
| Vita (1) | 1 STS3215 | compito (raccogliere, guardare in alto) | serve a raccogliere da terra (60 gradi, al limite di coppia: restare giu' il meno possibile) e a guardare in alto (-8 gradi) |
| Braccio destro (4) + pinza | 4 STS3215 + 1 SCS0009 (polso) | compito: prendere, portare, porgere, indicare | e' il braccio "da lavoro" |
| Braccio sinistro (4) + pinza | idem | carattere e equilibrio: salutare, indicare, bilanciare | se il destro tiene un oggetto, i gesti li fa il sinistro |
| Collo (3) | 3 STS3215 | compito quando serve la camera, altrimenti carattere | **la camera si muove con la testa**; mentre cammina il rollio del collo compensa meta' del dondolio del busto |
| Orecchie (2) | 2 SCS0009 | carattere | ferme in avanti durante l'ascolto (microfoni dentro) |
| Coda (1 + LED) | 1 SCS0009 + LED in punta | carattere (servo), stato (LED) | il LED della coda e' il "cruscotto" visibile da dietro e da lontano |
| Visiera | display a barra ST7789 dietro l'acrilico fumé | carattere ed espressioni | sempre libera: e' il canale principale delle emozioni |
| LED antenna | LED RGB | stato della rete e del cervello | blu pulsante = sto chiedendo al cloud; flash = foto |
| Voce | altoparlante nella griglia dell'orecchio, amplificatore MAX98357A | compito e LLM | mentre parla non ascolta (niente eco), LED coda azzurro |
| Camera | Camera Module 3 Wide al centro della visiera | compito | persone, oggetti, foto del giro di guardia |
| Microfoni | 2 INMP441, uno per orecchio (22 cm di distanza) | sempre (parola di attivazione) | la distanza tra le orecchie da' la direzione del suono |
| IMU | BNO085 nel busto (+ uno nella testa) | sempre | caduta, equilibrio, odometria della camminata |
| ToF | VL53L8CX 8x8 sul petto | quando cammina | ostacoli vicini, gradini, soglie |
| Contatti dei piedi, corrente e temperatura dei servo | sensori nei piedi, lettura dal bus | sempre | presa riuscita (corrente pinza), piede a terra, surriscaldamento |

### Chi vince quando due comportamenti vogliono lo stesso canale

1. Sicurezza > compito > carattere.
2. Il compito "prenota" i canali che gli servono all'inizio di ogni mossa e li rilascia alla fine; il carattere si adatta (es. durante il giro di guardia la coda scodinzola solo quando il robot e' fermo).
3. I canali espressivi **si sommano**: visiera, LED e orecchie possono essere usati dal carattere anche durante un compito, purche' non disturbino un sensore (orecchie ferme durante l'ascolto, nessun flash dell'antenna mentre la camera cerca oggetti).
4. Mentre tiene un oggetto, il braccio destro e la pinza sono del compito fino al rilascio, anche se arriva un'altra richiesta.

## 3. Mappa comportamenti → corpo

Ogni riga e' un comportamento; le colonne dicono cosa lo fa partire, quali sensori usa e cosa fa ogni parte del corpo. Le mosse sono quelle dei video.

| Comportamento | Si attiva quando | Sensori | Gambe / vita | Braccia e pinze | Collo | Visiera | Orecchie | Coda (servo / LED) | Antenna | Voce |
|---|---|---|---|---|---|---|---|---|---|---|
| In attesa (`respiro`) | niente da fare | camera (persone), microfoni | piccolo respiro | rilassate | segue la stanza | neutro, sbatte le palpebre | vive, ogni tanto una "scatta" | onda lenta / verde tenue | tenue | - |
| Ascolta (`ascolta`) | parola di attivazione | microfoni (direzione), riconoscimento vocale | ferme | ferme | verso chi parla | ascolta (barre del suono) | **ferme in avanti** | ferma / azzurro respiro | tenue | - |
| Pensa (`curioso`) | attesa dell'LLM o ricerca in memoria | - | ferme | mano al mento | testa inclinata | curioso, poi pensa (puntini) | asimmetriche | lenta / azzurro | **blu pulsante** | - |
| Parla | risposta pronta | - | ferme | piccoli gesti col braccio libero | annuisce piano | felice o neutro | in avanti | lenta / azzurro respiro | tenue | si' |
| Saluta (`saluta`) | persona vista la prima volta nel giorno | camera (volto) | molleggio | braccio destro in alto, polso che saluta | inclinata | felice | in avanti | veloce / azzurro | tenue | "Buongiorno!" |
| Si' / no (`si_no`) | conferma o diniego | microfoni | ferme | ferme | beccheggio / imbardata | felice / triste | seguono il collo | lenta | tenue | breve |
| Cammina (`cammina`, `gira`) | `move(v, w)` dal compito | IMU, ToF, contatti piedi, camera (pavimento) | **policy RL**, busto che dondola | vicine al corpo, piccolo dondolio | guarda il pavimento davanti, compensa il dondolio | neutro o concentrato | neutre | segue l'oscillazione / verde o arancione | tenue | - |
| Cerca (`cerca`) | oggetto non in vista | camera (rilevamento oggetti), mappa | ferme | ferme | scansione 110 gradi | cerca (occhi che scorrono) | in avanti | ferma / arancione pulsante | tenue | - |
| Indica (`indica`) | sa dov'e' l'oggetto | memoria degli oggetti, mappa | ferme | braccio teso verso il punto | guarda il punto | felice | in avanti | lenta | tenue | "Sono li'!" |
| Scatta foto (`scatta_foto`) | punto di controllo raggiunto | camera, visione (stato manopole/porta) | vita indietro se il punto e' alto | ferme | verso il punto | otturatore | in avanti | ferma / bianco lampeggio | **flash** | esito |
| Raccoglie (`raccoglie`) | oggetto a terra da prendere | camera (posa di presa), corrente pinza, IMU | ginocchia 85-90 gradi, vita 60 gradi | destra prende, sinistra bilancia | guarda l'oggetto | concentrato, poi felice | in avanti | ferma / arancione | tenue | "Preso!" |
| Porta un oggetto | dopo `raccoglie` | IMU, ToF, corrente pinza | policy RL | **destra al petto, ferma** | avanti | concentrato | neutre | ferma / arancione | tenue | - |
| Posa nella cesta (`posa_cesta`) | cesta raggiunta | camera (cesta) | vita 35 gradi | mano sopra il bordo, apre | guarda la cesta | concentrato, felice | in avanti | lenta / verde | tenue | "Fatto" |
| Porge (`porge`) | consegna in mano | camera (mano della persona), **corrente pinza** | ferme | braccio avanti, apre solo quando sente la presa | in alto verso la persona | felice | in avanti | veloce dopo la consegna | tenue | "Ecco a te!" |
| Contento (`festa`) | compito riuscito | - | molleggio | braccia in alto | dondola | felice | in avanti | veloce / verde | tenue | "Evviva!" |
| Va in carica / dorme (`si_siede`) | batteria sotto il 25% o sera | contatti della base, IMU | si accovaccia | rilassate | giu' | assonnato, poi dorme | giu' | ferma / verde respiro | tenue | - |
| Si sveglia (`sveglia`) | orario della routine | orologio, contatti della base | si alza | stiracchiata | su | da dorme a felice | da giu' a avanti | riparte / verde | tenue | - |
| Allarme | fornello acceso, porta aperta, caduta di una persona | camera, visione | si ferma | ferme | verso il problema | allarme (rossi) | in avanti | ferma / rosso | tenue | avviso + notifica al telefono |
| Caduta | IMU: inclinazione oltre 45 gradi | IMU | servo morbidi, poi rialzata (policy RL) | proteggono la testa, poi spingono | in avanti | triste | indietro | ferma / rosso | tenue | "Ops" |
| Privacy | comando "privacy" o orario | - | - | - | - | privacy (linee viola) | giu' | ferma / viola | spento | - |

## 4. Le attivita' quotidiane come alberi di comportamento

Notazione: `->` sequenza (si va avanti se il passo riesce), `?` alternativa (si prova il primo, se fallisce il secondo), `||` in parallelo. Tra parentesi la mossa dei video.

### Buongiorno e routine (video `routine_buongiorno`)

```
-> ora della sveglia (7:30) e robot sulla base
-> si sveglia (sveglia)                                  || LED coda verde
-> ? trova la persona: camera vede un volto da qui
     ? va nella stanza abituale (cammina, gira) e guarda (cerca)
     ? chiama "Andrea?" e ascolta la direzione (ascolta)  -> va verso il suono
     ? rinuncia: notifica sul telefono "Buongiorno! Sono in salotto"
-> si avvicina a 1 m (cammina, gira)
-> saluta (saluta) || dice meteo e impegni (LLM + calendario)
-> per ogni promemoria: dice, indica l'oggetto se c'e' (indica), aspetta conferma (ascolta, si_no)
     ? se non confermato: lo ripete dopo 15 minuti
-> contento (festa) -> torna in attesa (respiro)
```

Corpo: gambe e collo del compito durante la ricerca, poi il collo torna al carattere mentre parla. La visiera passa da `dorme` a `felice`; il LED coda resta azzurro mentre parla.

### Giro di guardia (video `routine_giro_guardia`)

```
-> "esco" / "buonanotte" o comando dal telefono
-> per ogni punto di controllo (fornello, finestre, porta, luci; massimo 4-6):
     -> cammina fino al punto (cammina, gira)           || ToF ostacoli, IMU
     -> scatta foto (scatta_foto): collo e vita verso il punto, flash antenna
     -> visione: stato aperto/chiuso, acceso/spento
     ? se c'e' un problema: allarme (visiera rossa) + notifica immediata con foto
-> torna alla base (cammina, si_siede)
-> invia il riepilogo con le foto sul telefono
```

Corpo: il collo e' tutto del compito (la camera deve inquadrare); le emozioni passano solo dalla visiera. Per i punti alti (manopole a 74 cm) la vita va indietro di 8 gradi perche' il collo arriva solo a 35 gradi.

### "Dove ho lasciato...?" (video `routine_dove_ho_lasciato`)

```
-> parola di attivazione + domanda (ascolta)              || orecchie ferme, coda ferma
-> pensa (curioso): cerca nella memoria degli oggetti     || antenna blu se chiede all'LLM
-> ? oggetto in memoria:
     -> risponde con stanza e ora + indica la direzione (indica)
     -> ? la persona dice "accompagnami": cammina davanti (gira, cammina) controllando che la persona segua
     -> arrivato: cerca (cerca) -> indica l'oggetto (indica) -> contento (festa)
   ? oggetto non in memoria: triste + "Non l'ho visto, vuoi che lo cerchi?" -> ricerca stanza per stanza
```

Memoria degli oggetti: ogni volta che la camera vede chiavi, occhiali, telefono, telecomando o portafoglio (rilevamento a bordo o sul PC), salva oggetto, stanza, posizione sulla mappa e ora. Gira anche durante gli altri compiti, senza muovere niente: e' un comportamento "di fondo" che usa solo la camera.

### Riordino e "portami..." (video `routine_riordino`)

```
-> richiesta ("metti a posto", "portami il telecomando") o orario
-> trova l'oggetto (cerca, o memoria come sopra)
-> si avvicina fino a 5-8 cm dalle punte dei piedi (cammina, gira)   || precisione della camminata!
-> raccoglie (raccoglie)                                  || corrente della pinza = presa riuscita
     ? presa fallita: riprova al massimo 2 volte, poi chiede aiuto
-> cammina con l'oggetto al petto (cammina)               || braccio destro bloccato
-> ? cesta: posa (posa_cesta)
   ? persona: porge (porge) e apre solo quando sente la presa
-> contento (festa)
```

Corpo: e' l'attivita' piu' impegnativa per l'equilibrio. Raccogliere usa vita al massimo (60 gradi) e ginocchia a 85-90 gradi; per questo l'oggetto deve stare 3-4 cm davanti alle punte dei piedi e sotto la spalla destra: la camminata deve fermarsi nel punto giusto (errore massimo circa 2 cm, altrimenti un passettino di correzione).

## 5. Linguaggio del corpo

Le 14 espressioni della visiera (immagine generata da `movimenti/linguaggio.py`):

![Espressioni della visiera](movimenti/espressioni_visiera.png)

LED della coda (stato del robot, visibile da lontano):

| Colore | Schema | Significato |
|---|---|---|
| verde | fisso tenue | tutto bene, in attesa |
| azzurro | respiro | sta ascoltando o parlando |
| arancione | pulsa | sta eseguendo un compito (cerca, porta, controlla) |
| bianco | lampeggio | sta scattando foto |
| giallo | respiro | batteria sotto il 25%, va in carica |
| verde | respiro | in carica sulla base |
| rosso | fisso | caduta, STOP premuto, guasto |
| viola | fisso | privacy: camera e microfoni spenti |

LED dell'antenna: tenue = acceso e tutto in locale; **blu pulsante = sta usando un servizio cloud** (LLM, voce): cosi' chi e' in casa sa sempre quando qualcosa esce dalla casa; flash bianco = foto; spento = privacy.

Orecchie: in avanti = attenzione o felicita'; indietro = triste o scusa; giu' = sonno; asimmetriche = curiosita'. Coda: scodinzolio veloce = contento, lento = tranquillo, ferma = sta lavorando o ascoltando.

## 6. Dove sta nel corpo (cablaggio dei comportamenti)

- **Testa**: display della visiera (SPI), camera (CSI), 2 microfoni I2S nelle orecchie, altoparlante, LED dell'antenna, IMU della testa. Passano tutti dal collo: serve un fascio di cavi con un'ansa che regga +/-80 gradi di imbardata e +/-35 di beccheggio. Il computer resta nel busto (testa leggera).
- **Bus servo**: tre bus separati come da fattibilita' (gambe; braccia, vita e collo; micro servo a 6 V per polsi, orecchie e coda). Orecchie e coda, i canali piu' "chiacchieroni" del carattere, stanno sul bus a 6 V, quindi non rallentano il ciclo di controllo delle gambe; il rollio del collo e' un STS3215 sul bus di braccia e collo.
- **LED**: coda e antenna su un'unica linea di LED indirizzabili (WS2812), dal Pi.
- **Ciclo software**: riflessi e policy delle gambe a 50 Hz; mosse a keyframe a 50 Hz; espressioni (visiera, LED) a 30 Hz; albero dei compiti a 10 Hz; LLM a richiesta.

## 7. Software proposto

- Libreria delle mosse: quella di `movimenti/mosse.py`, con i keyframe che diventano obiettivi dei servo per busto, braccia, testa, orecchie e coda. Per le gambe la camminata e' la policy RL (`move(v, w)`); le mosse con le gambe (accovacciarsi, molleggio, sedersi) vanno prima verificate in fisica.
- Alberi di comportamento: `py_trees` sul Raspberry Pi, un albero per attivita' come nella sezione 4.
- Vocabolario espressivo: `movimenti/linguaggio.py` (stesso file usato per i video), che poi pilota il display ST7789 e i LED.
- Strumenti per l'LLM: un elenco piccolo e chiuso (`saluta`, `vai_a`, `cerca_oggetto`, `scatta_foto`, `raccogli`, `porgi`, `indica`, `ricorda`, `stop`), ciascuno mappato su un albero o una mossa.

## 8. Da verificare

1. Le mosse con le gambe (raccoglie, sveglia, festa) in simulazione fisica con gli attuatori veri, nel thread di simulazione: coppie e scivolamento dei piedi.
2. Rumore dei servo SCS0009 delle orecchie vicino ai microfoni: misurarlo sul banco (Tappa C) prima di decidere se le orecchie si possono muovere mentre ascolta.
3. Precisione con cui la camminata si ferma davanti a un oggetto (serve circa 2 cm per raccogliere).
4. Leggibilita' delle espressioni dietro l'acrilico fumé alla luce del giorno.
