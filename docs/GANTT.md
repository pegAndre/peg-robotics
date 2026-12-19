# Gantt del progetto: scimmietta v3

> Versione 1.3 (19 dic 2026). Generato da `tools/gantt.py`: per cambiare una durata o una
> dipendenza si modifica lo script e lo si rilancia (`python3 tools/gantt.py`). Fasi e milestone
> da `docs/PIANO.md`, tappe di acquisto da `hardware/ACQUISTI.md`, pezzi in `hardware/DISTINTA_PEZZI.md`.

![Gantt](gantt.svg)

## In breve

- **Fine stimata dell'MVP: 12 set 2027**, circa 8,9 mesi dall'inizio (il piano ne prevedeva 8-10).
- Ipotesi: una persona a tempo parziale; le settimane partono di lunedì. Le attività in parallelo sono quasi sempre un lavoro attivo più un'attesa (consegne, stampe, training).
- Regola degli acquisti: si ordina una tappa solo quando la precedente ha superato la sua verifica. Unica eccezione voluta: la tappa C (testa) parte dopo il banco prova della gamba, in parallelo alla tappa B, perché testa e software restano utili anche se le gambe cambiassero (piano B a ruote).
- La Fase 5 (voce) è messa durante il training delle prese, che gira da solo in cloud.
- La camminata è già allenata (19 dicembre, gratis su CPU, fino a 0,57 m/s in simulazione). Le caviglie vogliono gli STS3250 (`sim/risultati/camminata_rl.md`), ma per scelta di Andrea **la gamba di prova monta motori economici (STS3215) e si può ordinare subito**: gli STS3250 arrivano con la tappa B e si montano nello stesso posto, perché hanno le stesse misure. Da qui in poi il percorso critico è il CAD della gamba, poi la stampa e il banco prova.
- Anche il training delle prese usa solo risorse gratuite (CPU, Google Colab, Kaggle): le quote settimanali limitate possono allungarlo.

## Milestone

| Milestone | Data | Stato |
|---|---|---|
| M0 · Requisiti approvati | 16 dic 2026 | fatto |
| M2 · Video: cammina 2 minuti in simulazione | 10 gen 2027 | da fare |
| M1 · Schema elettrico e primo CAD | 17 gen 2027 | da fare |
| M3 · Cammina guidato 10 minuti e si rialza | 2 mag 2027 | da fare |
| M4 · Mappa e ricerca oggetti | 30 mag 2027 | da fare |
| M5 · Conversazione e 3 azioni a voce | 18 lug 2027 | da fare |
| M4b · Raccoglie 5 oggetti da terra e li posa | 25 lug 2027 | da fare |
| M6 · I 4 compiti funzionano da soli | 15 ago 2027 | da fare |
| M7 · 2 settimane con meno di 1 intervento al giorno | 12 set 2027 | da fare |

## Attività

### Fase 0-1 · Concept, requisiti, CAD

| Attività | Tipo | Inizio | Fine | Durata | Dopo | Esito / verifica | Stato |
|---|---|---|---|---|---|---|---|
| Concept, requisiti, design v3 | Progetto e CAD | 15 dic 2026 | 16 dic 2026 | 2 g | - | docs/REQUISITI.md, foto 20 approvata | fatto |
| Fattibilità, BOM, piano acquisti | Progetto e CAD | 15 dic 2026 | 16 dic 2026 | 2 g | - | docs/FATTIBILITA.md, hardware/BOM.md, hardware/ACQUISTI.md | fatto |
| CAD Fusion: gamba e bacino | Progetto e CAD | 21 dic 2026 | 17 gen 2027 | 4 sett. | - | servo STS3215 dentro la coscia da 5,7 cm, file STL della gamba | - |
| Schema elettrico: 3 bus servo, energia, STOP | Progetto e CAD | 4 gen 2027 | 17 gen 2027 | 2 sett. | - | schema con taglia del fusibile e dei cavi | - |
| CAD: busto, vita con molla, gusci | Progetto e CAD | 18 gen 2027 | 14 feb 2027 | 4 sett. | CAD Fusion: gamba e bacino | masse reali per il modello di simulazione | - |
| CAD: testa, visiera, collo, orecchie, coda | Progetto e CAD | 15 feb 2027 | 14 mar 2027 | 4 sett. | CAD: busto, vita con molla, gusci | - | - |
| CAD: braccia, pinze, braccio leader | Progetto e CAD | 15 mar 2027 | 4 apr 2027 | 3 sett. | CAD: testa, visiera, collo, orecchie, coda | - | - |

### Fase 2 · Simulazione

| Attività | Tipo | Inizio | Fine | Durata | Dopo | Esito / verifica | Stato |
|---|---|---|---|---|---|---|---|
| Training RL della camminata (gratis su CPU) | Simulazione | 19 dic 2026 | 19 dic 2026 | 1 g | - | fino a 0,57 m/s in simulazione, sim/risultati/camminata_rl.md | fatto |
| Verifica coppie di picco in camminata | Simulazione | 19 dic 2026 | 19 dic 2026 | 1 g | - | picchi sotto 1,8 N.m con STS3250 sulle caviglie (scelta di Andrea) | fatto |
| Stanza tipo, accovacciata e rialzata da terra | Simulazione | 21 dic 2026 | 10 gen 2027 | 3 sett. | Verifica coppie di picco in camminata | - | - |
| Modello di simulazione con le masse del CAD | Simulazione | 15 feb 2027 | 21 feb 2027 | 1 sett. | CAD: busto, vita con molla, gusci | - | - |

### Tappa A · Gamba di prova al banco

| Attività | Tipo | Inizio | Fine | Durata | Dopo | Esito / verifica | Stato |
|---|---|---|---|---|---|---|---|
| Stampa gamba sx e supporto banco (14-20 h) | Stampa 3D | 18 gen 2027 | 31 gen 2027 | 2 sett. | CAD Fusion: gamba e bacino | - | - |
| Ordine tappa A e consegna | Acquisti: ordine e consegna | 21 dic 2026 | 10 gen 2027 | 3 sett. | Verifica coppie di picco in camminata | motori economici di prova: 6 STS3215, adattatore, alimentatore, filamenti | - |
| Banco prova gamba: carico, temperatura, ritardi | Montaggio, banco prova e firmware | 1 feb 2027 | 21 feb 2027 | 3 sett. | Ordine tappa A e consegna; Stampa gamba sx e supporto banco (14-20 h) | regge 1,2 kg in accovacciata per 60 s sotto 60 gradi C; temperatura della caviglia | - |
| Simulazione con i servo misurati, nuovo training | Simulazione | 22 feb 2027 | 7 mar 2027 | 2 sett. | Banco prova gamba: carico, temperatura, ritardi | - | - |

### Tappa B + Fase 3 · Robot che cammina

| Attività | Tipo | Inizio | Fine | Durata | Dopo | Esito / verifica | Stato |
|---|---|---|---|---|---|---|---|
| Ordine tappa B e consegna | Acquisti: ordine e consegna | 22 feb 2027 | 14 mar 2027 | 3 sett. | Banco prova gamba: carico, temperatura, ritardi | seconda gamba, 3 STS3250 per le caviglie, Raspberry Pi 5, batteria, sensori | - |
| Stampa gamba dx, bacino, busto, gusci, ricambi (36-51 h) | Stampa 3D | 22 feb 2027 | 14 mar 2027 | 3 sett. | Banco prova gamba: carico, temperatura, ritardi; CAD: busto, vita con molla, gusci | - | - |
| Software di bordo: bus servo 50 Hz, IMU, sicurezza | Montaggio, banco prova e firmware | 22 feb 2027 | 21 mar 2027 | 4 sett. | Banco prova gamba: carico, temperatura, ritardi | arresto d'emergenza, limiti di temperatura e batteria | - |
| Montaggio meccanico ed elettrico, STS3250 sulle caviglie | Montaggio, banco prova e firmware | 15 mar 2027 | 28 mar 2027 | 2 sett. | Ordine tappa B e consegna; Stampa gamba dx, bacino, busto, gusci, ricambi (36-51 h) | lo STS3215 della caviglia di prova diventa una scorta | - |
| Camminata reale: prove appeso, sim-to-real, guida a distanza | Montaggio, banco prova e firmware | 29 mar 2027 | 2 mag 2027 | 5 sett. | Montaggio meccanico ed elettrico, STS3250 sulle caviglie; Simulazione con i servo misurati, nuovo training; Software di bordo: bus servo 50 Hz, IMU, sicurezza | - | - |

### Tappa C · Testa, collo, orecchie, coda

| Attività | Tipo | Inizio | Fine | Durata | Dopo | Esito / verifica | Stato |
|---|---|---|---|---|---|---|---|
| Ordine tappa C e consegna | Acquisti: ordine e consegna | 15 mar 2027 | 4 apr 2027 | 3 sett. | CAD: testa, visiera, collo, orecchie, coda; Banco prova gamba: carico, temperatura, ritardi | servo collo e orecchie, camera, display, audio | - |
| Stampa testa, visiera, collo, orecchie, coda (16-24 h) | Stampa 3D | 15 mar 2027 | 28 mar 2027 | 2 sett. | Stampa gamba dx, bacino, busto, gusci, ricambi (36-51 h); CAD: testa, visiera, collo, orecchie, coda | - | - |
| Montaggio testa e collo, espressioni, segue un volto | Montaggio, banco prova e firmware | 5 apr 2027 | 18 apr 2027 | 2 sett. | Ordine tappa C e consegna; Stampa testa, visiera, collo, orecchie, coda (16-24 h); Montaggio meccanico ed elettrico, STS3250 sulle caviglie | 6 espressioni sulla visiera, voce di prova | - |

### Fase 4 · Percezione

| Attività | Tipo | Inizio | Fine | Durata | Dopo | Esito / verifica | Stato |
|---|---|---|---|---|---|---|---|
| Tappa E: AI HAT+ 2 (solo se serve) | Acquisti: ordine e consegna | 3 mag 2027 | 16 mag 2027 | 2 sett. | Camminata reale: prove appeso, sim-to-real, guida a distanza | - | - |
| Persone e oggetti di casa, mappa della casa | Software e AI | 3 mag 2027 | 30 mag 2027 | 4 sett. | Camminata reale: prove appeso, sim-to-real, guida a distanza | trova l'oggetto chiesto 7 volte su 10 | - |

### Tappa D + Fase 4b · Braccia e manipolazione

| Attività | Tipo | Inizio | Fine | Durata | Dopo | Esito / verifica | Stato |
|---|---|---|---|---|---|---|---|
| Ordine tappa D e consegna | Acquisti: ordine e consegna | 3 mag 2027 | 23 mag 2027 | 3 sett. | Camminata reale: prove appeso, sim-to-real, guida a distanza | 8 STS3215, 2 SCS0009, braccio leader | - |
| Stampa braccia, pinze, braccio leader (18-24 h) | Stampa 3D | 3 mag 2027 | 16 mag 2027 | 2 sett. | Camminata reale: prove appeso, sim-to-real, guida a distanza; CAD: braccia, pinze, braccio leader | - | - |
| Braccia e presa in simulazione | Simulazione | 3 mag 2027 | 23 mag 2027 | 3 sett. | Camminata reale: prove appeso, sim-to-real, guida a distanza | - | - |
| Montaggio braccia e braccio leader | Montaggio, banco prova e firmware | 24 mag 2027 | 6 giu 2027 | 2 sett. | Ordine tappa D e consegna; Stampa braccia, pinze, braccio leader (18-24 h) | - | - |
| Dimostrazioni con LeRobot (50-100 per compito) | Software e AI | 7 giu 2027 | 27 giu 2027 | 3 sett. | Montaggio braccia e braccio leader; Braccia e presa in simulazione; Persone e oggetti di casa, mappa della casa | - | - |
| Training policy di presa (risorse gratuite) e prove | Software e AI | 28 giu 2027 | 25 lug 2027 | 4 sett. | Dimostrazioni con LeRobot (50-100 per compito) | - | - |

### Fase 5 · Voce e cervello

| Attività | Tipo | Inizio | Fine | Durata | Dopo | Esito / verifica | Stato |
|---|---|---|---|---|---|---|---|
| Voce in italiano, LLM con azioni, promemoria | Software e AI | 28 giu 2027 | 18 lug 2027 | 3 sett. | Dimostrazioni con LeRobot (50-100 per compito); Montaggio testa e collo, espressioni, segue un volto | 5 turni di dialogo, risposta in meno di 2 s | - |

### Fase 6-7 · Integrazione e test in casa

| Attività | Tipo | Inizio | Fine | Durata | Dopo | Esito / verifica | Stato |
|---|---|---|---|---|---|---|---|
| Stampa base di ricarica (5-6 h) | Stampa 3D | 17 mag 2027 | 23 mag 2027 | 1 sett. | Stampa braccia, pinze, braccio leader (18-24 h) | - | - |
| I 4 compiti completi: ricarica, errori, ritorno alla base | Software e AI | 26 lug 2027 | 15 ago 2027 | 3 sett. | Training policy di presa (risorse gratuite) e prove; Voce in italiano, LLM con azioni, promemoria; Stampa base di ricarica (5-6 h) | ogni compito 5 volte di fila senza aiuto | - |
| Uso quotidiano, diario dei problemi, parti v2 | Test in casa | 16 ago 2027 | 12 set 2027 | 4 sett. | I 4 compiti completi: ricarica, errori, ritorno alla base | - | - |

## Cosa può spostare le date

| Rischio | Effetto sul piano | Cosa si fa |
|---|---|---|
| Al banco anca e ginocchio risultano troppo lenti con il carico vero | tappa B più cara, consegna più lunga | 6 STS3250 su anca beccheggio, ginocchio e caviglia (circa +320 EUR, `sim/risultati/camminata_rl.md`) |
| Il training delle prese non basta con le risorse gratuite | M4b slitta | meno dimostrazioni per compito, modelli più piccoli; se serve, chiedere ad Andrea se usare qualche ora di GPU a pagamento |
| Il banco prova della gamba non passa (servo troppo caldi) | tappa B ferma | servo Feetech più forti su anca e caviglia (vedi `docs/FATTIBILITA.md` sezione 7) |
| Consegne lente (AliExpress 2-4 settimane) | tappe di acquisto più lunghe | ordinare servo e filamenti da OpenELAB o RobotShop, consegna in pochi giorni |
| Rotture nelle prime cadute | montaggio e camminata reale più lunghi | staffe delle gambe di ricambio già stampate nella tappa B, paraurti in TPU |
| Ferie (Natale, agosto) | tutto slitta di 1-3 settimane | nessuna: le date sono senza ferie |
