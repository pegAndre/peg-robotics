# Studio dei movimenti: cosa puo' fare la scimmietta

> Versione 1.2 (16 dicembre 2026): camminata rallentata dopo la verifica delle coppie con la dinamica inversa, e molla di compensazione in vita. Robot: scimmietta v3 con visiera, proporzioni della foto 20 (`docs/concept/20-foto-ia-visiera-cammina.png`), 46 cm, 2,7 kg, 27 giunti con lo stesso scheletro della simulazione (`sim/scimmietta_v3.xml`). Video, GIF e numeri sono generati dal codice in `movimenti/` (istruzioni in `movimenti/README.md`). Come i comportamenti usano queste mosse: `docs/COMPORTAMENTI.md`.

## In breve

- **16 mosse e 4 routine** (le attivita' quotidiane) animate in MuJoCo, ognuna con un video di pochi secondi. Tutte restano in equilibrio: il punto di appoggio dinamico (ZMP) non esce mai dai piedi, con almeno **13 mm di margine**.
- **I servo ce la fanno**: con la dinamica inversa (coppie richieste confrontate con la curva coppia-velocita' dei servo, [COPPIE_MOSSE.md](movimenti/COPPIE_MOSSE.md)) **tutte le 20 mosse e routine sono OK**, a patto di mettere una **molla di compensazione in vita** (1,25 N.m/rad, gia' nel modello di simulazione e nella BOM): senza, la raccolta da terra chiede al servo della vita 1,7 N.m (sezione 4.4).
- **La camminata va a 0,067 m/s** (passi da 4 cm ogni 0,6 s). A 0,10 m/s le ginocchia non ce la facevano: chiedevano il 139% della coppia disponibile a quella velocita'. A limitare e' la lunghezza del passo, non la cadenza (sezione 4.2).
- **Le gambe non hanno il rollio di caviglia** (5 giunti per gamba, come Open Duck). Quindi il piede resta piatto solo se la gamba sta nel suo piano verticale, e il peso si sposta da un piede all'altro **dondolando bacino e busto di circa 14 gradi**: un'andatura "a pinguino". Il collo compensa meta' del dondolio, cosi' la camera resta piu' dritta. E' la scoperta piu' importante per il disegno delle gambe (sezione 4.1).
- **Raccogliere da terra si puo'**: vita a 60 gradi (il massimo), ginocchia a 91 gradi, bacino 5,6 cm piu' basso. Senza molla il servo della vita dovrebbe reggere 1,7 N.m per circa 3 secondi (sopra la coppia nominale); con la molla usa al massimo il 15% della coppia disponibile.
- Testa, orecchie e coda hanno margine: nessun servo della parte espressiva supera il 61% della velocita'.
- Tre piccole modifiche ai fine corsa renderebbero le mosse piu' comode: collo in giu' fino a 45 gradi, spalla verso l'interno fino a -20 gradi, vita fino a 65 gradi (sezione 4.6).

## 1. Come sono fatti i video

Ogni video e' un'**animazione cinematica** in MuJoCo, non ancora una simulazione fisica:

1. `movimenti/modello.py` costruisce il robot con le misure della foto 20 e lo stesso scheletro di `sim/scimmietta_v3.xml` (posizione, asse e limiti di tutti i 27 giunti verificati da `movimenti/verifica_allineamento.py`: allineati), con sopra i gusci, la visiera, la coda a segmenti e le pinze a tre dita.
2. `movimenti/mosse.py` descrive ogni mossa come obiettivi nel tempo: dove vanno i piedi, le mani, il baricentro, lo sguardo, piu' gli angoli diretti di vita, collo, orecchie e coda.
3. `movimenti/cinematica.py` trova gli angoli dei giunti istante per istante (cinematica inversa di tutto il corpo), tenendo i piedi piatti a terra e il baricentro dove serve.
4. `movimenti/render.py` disegna il video e, per ogni istante, controlla tre cose: baricentro e ZMP dentro il poligono dei piedi (ZMP dal moto del baricentro, modello carrello-tavolo), velocita' richiesta a ogni servo rispetto a quella a vuoto (STS3215 270 gradi/s, SCS0009 600 gradi/s), giunti a fine corsa.
5. Lo script del thread di simulazione `sim/coppie_mosse.py` legge le traiettorie esportate e calcola con la dinamica inversa la coppia che ogni servo deve dare, confrontandola con quella disponibile a quella velocita' (curva coppia-velocita' lineare: STS3215 2,94 N.m da fermo, 0 a 4,7 rad/s). Risultato in [COPPIE_MOSSE.md](movimenti/COPPIE_MOSSE.md): OK se il servo usa meno del 60% della coppia disponibile e meno dell'80% della velocita' a vuoto.

Nel video, a sinistra c'e' la scimmietta; a destra il pannello del linguaggio del corpo: la **visiera** con l'espressione, i **LED** di coda e antenna, quali **parti del corpo** si muovono (barre di attivita'), i **sensori** in uso, la mappa dell'**equilibrio** (poligono dei piedi, baricentro e ZMP) e la **frase** che dice.

Cosa non dice questo studio: contatti, scivolamenti e il comportamento del servo vero (giochi, calore). Quelli si vedono in simulazione fisica e al banco; le traiettorie di tutte le mosse sono esportate in `movimenti/traiettorie/` (sezione 5).

## 2. Catalogo delle mosse

Le GIF mostrano solo il robot; i video completi (1280x720, con il pannello) sono in `docs/movimenti/video/`. I numeri completi di ogni mossa sono in [VERIFICA_MOSSE.md](movimenti/VERIFICA_MOSSE.md).

| | | | |
|---|---|---|---|
| ![respiro](movimenti/gif/respiro.gif)<br>**Respira** | ![cammina](movimenti/gif/cammina.gif)<br>**Cammina** | ![gira](movimenti/gif/gira.gif)<br>**Gira sul posto** | ![saluta](movimenti/gif/saluta.gif)<br>**Saluta** |
| ![si_no](movimenti/gif/si_no.gif)<br>**Si' e no** | ![curioso](movimenti/gif/curioso.gif)<br>**Curioso** | ![ascolta](movimenti/gif/ascolta.gif)<br>**Ascolta** | ![cerca](movimenti/gif/cerca.gif)<br>**Cerca** |
| ![indica](movimenti/gif/indica.gif)<br>**Indica** | ![scatta_foto](movimenti/gif/scatta_foto.gif)<br>**Scatta una foto** | ![raccoglie](movimenti/gif/raccoglie.gif)<br>**Raccoglie** | ![posa_cesta](movimenti/gif/posa_cesta.gif)<br>**Posa nella cesta** |
| ![porge](movimenti/gif/porge.gif)<br>**Porge** | ![sveglia](movimenti/gif/sveglia.gif)<br>**Si sveglia** | ![si_siede](movimenti/gif/si_siede.gif)<br>**Si siede e dorme** | ![festa](movimenti/gif/festa.gif)<br>**Festa** |

| Mossa | Cosa fa | Attivita' | Durata | Parti usate | Video |
|---|---|---|---|---|---|
| Respira (`respiro`) | Fermo in piedi: piccolo respiro, sguardo che segue la stanza, orecchie e coda vive. E' la posa di riposo tra un compito e l'altro. | tutte | 6,0 s | collo, orecchie, coda | [mp4](movimenti/video/respiro.mp4) |
| Cammina (`cammina`) | 10 passi da 4 cm, 0,067 m/s, piedi sempre piatti; il peso passa da un piede all'altro dondolando il bacino; braccia vicine al corpo, testa che guarda il pavimento davanti. | tutte | 7,3 s | gambe, braccia, coda | [mp4](movimenti/video/cammina.mp4) |
| Gira (`gira`) | Rotazione sul posto di 90 gradi in 6 passi: l'imbardata delle anche ruota un piede alla volta, con lo stesso dondolio della camminata. | tutte | 4,9 s | gambe, collo, coda | [mp4](movimenti/video/gira.mp4) |
| Saluta (`saluta`) | Alza il braccio destro e saluta con avambraccio e polso; testa inclinata, occhi felici, orecchie in avanti, coda che scodinzola. | Buongiorno | 5,0 s | braccia, pinze, collo, orecchie, coda | [mp4](movimenti/video/saluta.mp4) |
| Si' e no (`si_no`) | Annuisce (collo in beccheggio) e scuote la testa (imbardata), con le orecchie che accompagnano. | Buongiorno | 4,4 s | collo, orecchie, coda | [mp4](movimenti/video/si_no.mp4) |
| Curioso (`curioso`) | Inclina la testa e porta una mano al mento mentre pensa; antenna blu mentre chiede all'LLM. | Dove ho lasciato | 4,5 s | braccia, collo, orecchie, coda | [mp4](movimenti/video/curioso.mp4) |
| Ascolta (`ascolta`) | Sente la parola di attivazione: gira la testa verso chi parla (direzione dai microfoni nelle orecchie), orecchie ferme in avanti, LED azzurro. | Dove ho lasciato | 3,6 s | collo, orecchie, coda | [mp4](movimenti/video/ascolta.mp4) |
| Cerca (`cerca`) | Scansiona la stanza girando la testa da un lato all'altro e confronta quello che vede con la memoria degli oggetti. | Dove ho lasciato, Riordino | 4,5 s | collo, orecchie, coda | [mp4](movimenti/video/cerca.mp4) |
| Indica (`indica`) | Guarda e indica con il braccio teso il punto dove ha visto l'oggetto, poi torna in posa. | Dove ho lasciato, Buongiorno | 4,2 s | braccia, pinze, collo, orecchie, coda | [mp4](movimenti/video/indica.mp4) |
| Scatta una foto (`scatta_foto`) | Davanti al punto di controllo alza la testa (e porta indietro la vita di 8 gradi), scatta con il flash dell'antenna e controlla l'esito. | Giro di guardia | 4,6 s | gambe, vita, collo, orecchie, coda | [mp4](movimenti/video/scatta_foto.mp4) |
| Raccoglie (`raccoglie`) | Guarda l'oggetto, si accovaccia piegando ginocchia e vita, allunga la mano destra (la sinistra va indietro come contrappeso), chiude la pinza e si rialza tenendolo davanti al petto. | Riordino | 8,3 s | gambe, vita, braccia, pinze, collo, coda | [mp4](movimenti/video/raccoglie.mp4) |
| Posa nella cesta (`posa_cesta`) | Davanti alla cesta bassa si piega in avanti, porta la mano sopra il bordo, apre la pinza. | Riordino | 6,0 s | gambe, vita, braccia, pinze, collo, coda | [mp4](movimenti/video/posa_cesta.mp4) |
| Porge (`porge`) | Allunga il braccio verso la mano della persona, aspetta di sentire la presa (corrente della pinza) e solo allora apre. | Riordino, "portami..." | 5,4 s | braccia, pinze, coda | [mp4](movimenti/video/porge.mp4) |
| Si sveglia (`sveglia`) | Accovacciato sulla base di ricarica: apre gli occhi, alza la testa, si alza e si stiracchia con le braccia in alto. | Buongiorno | 6,5 s | gambe, vita, braccia, collo, orecchie, coda | [mp4](movimenti/video/sveglia.mp4) |
| Si siede e dorme (`si_siede`) | Si accovaccia sulla base, abbassa testa e orecchie e chiude gli occhi. | Ricarica | 4,5 s | gambe, braccia, collo, orecchie, coda | [mp4](movimenti/video/si_siede.mp4) |
| Festa (`festa`) | Compito riuscito: due molleggi sulle ginocchia, braccia in alto, coda veloce, occhi felici. | tutte | 3,6 s | gambe, braccia, pinze, collo, orecchie, coda | [mp4](movimenti/video/festa.mp4) |

## 3. Le quattro routine

Ogni routine e' una catena delle mosse qui sopra, nello stesso ordine dell'albero di comportamento descritto in `docs/COMPORTAMENTI.md` (sezione 4). Gli oggetti di scena (base di ricarica, fornello, porta, divano, chiavi, cesta) sono solo segnaposto.

| Routine | Sequenza | Durata | Video (clic sull'anteprima) |
|---|---|---|---|
| **Buongiorno** | si sveglia sulla base e si stiracchia, cammina verso la persona, si gira, saluta ("Buongiorno Andrea!"), dice meteo e impegni annuendo, indica il bicchiere d'acqua, festa | 35 s | [![routine_buongiorno](movimenti/video/routine_buongiorno.jpg)](movimenti/video/routine_buongiorno.mp4) |
| **Giro di guardia** | cammina fino al fornello, foto alle manopole, si gira, cammina fino alla porta, foto alla serratura, annuisce, resta in attesa | 38 s | [![routine_giro_guardia](movimenti/video/routine_giro_guardia.jpg)](movimenti/video/routine_giro_guardia.mp4) |
| **Dove ho lasciato...?** | ascolta la domanda, ci pensa, indica la direzione ("Le ho viste vicino al divano alle 18:40"), si gira, cammina, cerca con lo sguardo, indica le chiavi ("Eccole!"), festa | 37 s | [![routine_dove_ho_lasciato](movimenti/video/routine_dove_ho_lasciato.jpg)](movimenti/video/routine_dove_ho_lasciato.mp4) |
| **Riordino e "portami..."** | cerca le chiavi a terra, cammina, le raccoglie, si gira e cammina con l'oggetto in mano, lo posa nella cesta, festa | 37 s | [![routine_riordino](movimenti/video/routine_riordino.jpg)](movimenti/video/routine_riordino.mp4) |

Tutte e quattro passano la verifica: ZMP sempre dentro i piedi con almeno 13 mm di margine, e coppie OK nella dinamica inversa (con la molla in vita).

## 4. Cosa abbiamo imparato sul corpo

### 4.1 Camminare senza rollio di caviglia: il dondolio

Ogni gamba ha anca (imbardata, rollio, beccheggio), ginocchio e caviglia (solo beccheggio). Gli ultimi tre giunti hanno assi paralleli, quindi la gamba si piega solo nel suo piano. Se il piede e' piatto, quel piano e' verticale e l'anca sta sempre sopra il suo piede: il bacino non puo' scivolare di lato. L'unico modo di portare il peso sul piede d'appoggio e' **inclinare bacino e busto** con il rollio d'anca, come fanno Open Duck e i robot Disney della stessa famiglia.

I piedi sono larghi 6 cm, a 7,7 cm di distanza tra i centri: con il baricentro al centro, il robot e' fuori da un piede di 8 mm. Per stare su un piede solo il baricentro deve spostarsi di almeno 1 cm, e per avere margine di piu'. Quanto dondola dipende da quanto margine si vuole:

| Dove va lo ZMP sul piede d'appoggio | Dondolio del bacino | Margine ZMP | Velocita' servo |
|---|---|---|---|
| **60% della distanza dal centro (scelto)** | **14 gradi** | **+14 mm** | **OK: anca al 64% della velocita', 21% della coppia** |
| 75% | 18 gradi | +19 mm | ginocchio al 72% della velocita', 52% della coppia |
| 92% | 22 gradi | +26 mm | al limite: ginocchio all'83%, 75% della coppia |

Piu' dondolio vuol dire piu' margine ma ginocchia piu' veloci: la gamba in volo, dal lato che si alza, si deve stendere e ripiegare a ogni passo. Il collo compensa meta' del dondolio (fino a 8 gradi di rollio), cosi' la camera vede l'orizzonte piu' dritto e la testa grande non riporta il peso al centro.

Proposta:

- **Tenere le gambe a 5 giunti** come nel piano: la camminata vera sara' una policy RL, che con passi piu' corti e frequenti potra' dondolare meno di questa animazione.
- **Decidere dopo la simulazione dinamica** se aggiungere il rollio di caviglia (2 STS3215 in piu', circa 110 g e 40-60 EUR): conviene se la policy dondola piu' di 15 gradi, o se il dondolio disturba la camera e la visione.

### 4.2 Velocita' della camminata

La prima versione camminava a 0,10 m/s (passi da 5 cm ogni 0,5 s): la velocita' dei servo sembrava sufficiente (87%), ma la dinamica inversa ha mostrato che il ginocchio, mentre gira veloce, chiede il 139% della coppia che il servo puo' dare a quella velocita'. Le varianti provate (stessa verifica, con la curva coppia-velocita'):

| Variante | Velocita' | Giunto peggiore: velocita' / coppia usata | Esito |
|---|---|---|---|
| passi da 5 cm ogni 0,5 s, bacino 2 cm piu' basso, dondolio 17 gradi (prima versione) | 0,10 m/s | ginocchio 94% / 139% | non fattibile |
| come sopra ma un passo ogni 0,8 s | 0,06 m/s | ginocchio 96% / 231% | non fattibile |
| passi da 4,5 cm ogni 0,7 s, bacino 2 cm piu' basso, dondolio 17 gradi | 0,064 m/s | ginocchio 88% / 80% | al limite |
| passi da 4,5 cm ogni 0,6 s, bacino 2,5 cm piu' basso, dondolio 14 gradi | 0,075 m/s | anca 72% / 26% | OK |
| **passi da 4 cm ogni 0,6 s, bacino 2,5 cm piu' basso, dondolio 14 gradi (scelta)** | **0,067 m/s** | **anca 64% / 21%** | **OK** |

Due lezioni:

- **Conta la lunghezza del passo, non la cadenza**: con passi lunghi la gamba dietro si stende quasi del tutto e il ginocchio deve poi ripiegarsi in fretta; rallentare la cadenza non basta (seconda riga).
- **Serve camminare accovacciati**: bacino 2,5 cm piu' basso che da fermo, ginocchia sempre piegate. A gamba quasi tesa il ginocchio deve girare troppo in fretta anche per piccoli spostamenti del bacino.

Il piede si stacca e si appoggia dolcemente (profilo a coseno): con uno stacco brusco il ginocchio arrivava per un istante a 250-290 gradi/s, oltre il massimo del servo.

La policy RL della camminata potra' fare meglio di questa animazione, ma 0,06-0,08 m/s e' un obiettivo realistico per il primo prototipo: 5 metri in poco piu' di un minuto.

### 4.3 Girarsi

Ruotare sul posto usa l'imbardata delle anche e lo stesso dondolio della camminata: 90 gradi in 6 passi da 0,6 s (4,9 s in tutto), con il ginocchio al 54% della velocita' e al 33% della coppia disponibile.

### 4.4 Raccogliere da terra

E' la mossa al limite del corpo, ma sta in equilibrio con largo margine (ZMP +38 mm), perche' i piedi restano entrambi a terra:

- vita a 60 gradi (il suo massimo), ginocchia a 91 gradi, anca a -94 gradi (massimo -100);
- bacino 5,6 cm piu' basso e 7 cm piu' indietro che da fermo, per bilanciare busto e testa in avanti;
- **la vita regge il busto piegato**: senza aiuti servono 1,7 N.m di picco per circa 3 secondi, cioe' il 57% della coppia di stallo e il 172% della nominale (0,98 N.m). Il braccio sinistro portato indietro come contrappeso la abbassa da 1,8 a 1,7 N.m; scendere di piu' con le ginocchia e piegare meno la vita la abbassa poco (1,5 N.m) ma fa girare troppo in fretta il gomito. La soluzione e' la molla qui sotto;
- l'oggetto deve stare **3-4 cm davanti alle punte dei piedi, sotto la spalla destra**: la camminata deve fermarsi nel punto giusto con un errore di circa 2 cm, altrimenti serve un passettino di correzione;
- il collo arriva a fine corsa (35 gradi in giu') per guardare l'oggetto, e la spalla destra a fine corsa verso l'interno (-10 gradi); la mano arriva a 4 mm dal bersaglio, che le tre dita della pinza recuperano;
- gli ultimi centimetri della mano verso l'oggetto e la risalita sono lenti (0,8-0,9 s): vicino al braccio teso il gomito deve girare molto per poco spostamento.

**Molla di compensazione in vita** (decisa con il thread della simulazione): molla torsionale tra busto e bacino, a riposo con il busto dritto, rigidezza 1,25 N.m/rad, cioe' circa 1,3 N.m a 60 gradi e niente da dritto. Scarica il servo proprio quando il busto e' piegato: in simulazione 1,0 N.m/rad lascia 0,3 N.m residui, 1,6 sovracompensa. Con 1,25 N.m/rad nella raccolta la vita scende a 0,39 N.m di picco (15% della coppia disponibile). E' gia' in `sim/scimmietta_v3.xml`, nel modello delle animazioni e nella BOM (5-15 EUR).

### 4.5 Guardare, indicare, porgere

- **Guardare in alto**: il collo arriva a 35 gradi in su. Per le manopole del fornello (74 cm da terra, a 42 cm di distanza) serve anche portare indietro la vita di 8 gradi.
- **Indicare**: il braccio teso arriva fino a circa 40 gradi di lato. Oltre, la mano non arriva nella direzione giusta perche' la vita non ruota: prima il robot si gira con i piedi, poi indica.
- **Porgere**: la mano arriva al massimo a circa 15 cm davanti al corpo e 27 cm da terra. Una persona in piedi deve chinarsi per prendere l'oggetto; in alternativa il robot lo posa su un tavolino basso.

### 4.6 Proposte di fine corsa

| Giunto | Oggi | Proposta | Perche' |
|---|---|---|---|
| collo_beccheggio | -35 / +35 gradi | -35 / +45 gradi | guardare l'oggetto a terra mentre raccoglie e le chiavi vicino ai piedi |
| spalla_rollio | -10 / +100 gradi | -20 / +100 gradi | portare la mano sotto il corpo per raccogliere |
| vita_beccheggio | -10 / +60 gradi | -10 / +65 gradi | un po' di margine nella raccolta da terra |

Sono modifiche di staffe e fine corsa, non di servo. Vanno girate al thread della simulazione per controllare che non creino collisioni tra le parti.

## 5. Cosa passa alla simulazione

- `movimenti/traiettorie/<mossa>.csv`: per ogni mossa e routine, a 30 Hz, posizione e orientamento del bacino e angoli dei 27 giunti in gradi, con gli stessi nomi di `sim/scimmietta_v3.xml`.
- Gia' usate dal thread di simulazione per la dinamica inversa (`python sim/coppie_mosse.py movimenti/traiettorie`, risultato in [COPPIE_MOSSE.md](movimenti/COPPIE_MOSSE.md)); va rilanciato dopo ogni modifica alle mosse.
- Prossimo uso: movimenti di riferimento per la policy RL (stile "imitazione" per gesti e camminata).
- `movimenti/verifica_allineamento.py` controlla che il modello animato e quello di simulazione abbiano gli stessi giunti; va rilanciato se cambia lo scheletro.

## 6. Limiti e prossimi passi

Non coperto da questo studio:

- **Rialzarsi da terra dopo una caduta**: con testa grande e braccia corte e' la mossa piu' incerta; va studiata in simulazione fisica.
- Salire un gradino o una soglia, saltare: esclusi per ora.
- Video "realistici" generati con l'IA partendo dalla foto 20: non fatti, perche' il servizio di generazione video non era raggiungibile dalla rete di questo ambiente. Si possono aggiungere piu' avanti come materiale di presentazione.

Prossimi passi:

1. Simulazione fisica delle mosse con le gambe usando le traiettorie in `movimenti/traiettorie/`.
2. Decidere i fine corsa della sezione 4.6 e, dopo la policy RL, il rollio di caviglia (sezione 4.1). Provare al banco la molla in vita (sezione 4.4).
3. Portare `movimenti/linguaggio.py` (espressioni e LED) sul display ST7789 e sui LED veri al banco.
