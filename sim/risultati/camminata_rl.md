# Camminata RL: confronto dei servo delle gambe

> 19 dicembre 2026. Allenamento gratuito su CPU (`sim/rl/`), PPO con 20 milioni di passi per STS3215 e STS3250; le altre configurazioni partono da una di queste e proseguono per 8 milioni di passi. Valutazione con `sim/rl/valuta.py`: modello completo (33 gradi di liberta', busto e braccia tenuti dai loro servo), fisica a 2 ms, policy deterministica; 1 episodio nominale e 5 con disturbi (masse, attrito, guadagno dei servo, tensione della batteria, ritardo, spinte) per ogni comando da 0 a 0,6 m/s, 10 s ciascuno. Dettagli per giunto in `sim/rl/policy/<config>/valutazione.md`, video in `sim/rl/policy/<config>/camminata.mp4`.

## Riepilogo

| Configurazione delle gambe | Velocita' massima senza cadute (m/s) | Cadute con disturbi (su 35) | Velocita' a comando 0,4 m/s | Tempo in saturazione a 0,4 m/s | Coppia di picco della caviglia (% dello stallo) | Coppia media del giunto piu' caricato, la caviglia, a 0,6 m/s (N.m, nominale del servo) | Costo in piu' |
|---|---|---|---|---|---|---|---|
| Tutte STS3215 | 0,56 | 0 | 0,37 | 16% | 2,64 N.m (90%) | 1,09 (0,98: sopra) | 0 |
| Tutte STS3215, passo piu' morbido | 0,51 | 0 | 0,37 | 15% | 2,67 N.m (91%) | 1,05 (0,98: sopra) | 0 |
| **STS3250 solo sulle caviglie** | **0,57** | **0** | **0,39** | 15% | **2,60 N.m (53%)** | **1,12 (1,57: sotto)** | **circa +260 EUR** |
| STS3250 su anca beccheggio, ginocchio e caviglia | 0,49 | 0 | 0,39 | 1% | 2,95 N.m (60%) | 1,03 (1,57: sotto) | circa +580 EUR |
| Tutte STS3250 | 0,54 (0,46 senza cadute anche con disturbi) | 1 | 0,38 | 0% | 3,17 N.m (65%) | 1,04 (1,57: sotto) | circa +890 EUR |

Costi in piu' rispetto alla BOM v0.4, con 1 STS3250 di scorta: STS3250 a 103,95 EUR ([OpenELAB](https://openelab.io/it/products/feetech-sts3250-c001-ttl-servo)), STS3215 a 20-30 EUR. Lo STS3250 ha le stesse misure dello STS3215 (45,2 x 24,7 x 35 mm) e pesa 19,5 g in piu'.

## Cosa dicono i numeri

- **Piu' veloce di Microduck in simulazione con tutte le configurazioni.** Pollen non pubblica una velocita' massima misurata di Microduck; il suo allenamento pubblico comanda fino a 0,4 m/s in avanti. La scimmietta segue i comandi fino a 0,4 m/s con un errore al massimo di 0,035 m/s e arriva a 0,49-0,57 m/s senza cadere, anche con spinte e parametri sbagliati di proposito.
- **Il collo di bottiglia sono le caviglie.** Con gli STS3215 lavorano al 90% della coppia di stallo e da 0,5 m/s la coppia media supera la nominale: in casa si scalderebbero. Una penalita' piu' forte su coppie e scatti non cambia il quadro. Con uno STS3250 sulle caviglie la coppia scende al 53% dello stallo.
- **Anca beccheggio e ginocchio sono limitati dalla velocita', non dalla coppia.** Con gli STS3215 superano a tratti la velocita' a vuoto (spinti dal peso del robot) e restano in saturazione il 15-19% del tempo alle velocita' alte, ma le coppie medie stanno sotto la nominale (0,53-0,73 N.m). Con STS3250 anche su anca e ginocchio la saturazione sparisce, ma la policy sceglie una velocita' massima piu' bassa (0,49 m/s) e costa 320 EUR in piu' delle sole caviglie.
- **Anca imbardata e rollio** restano sotto il 52% dello stallo in tutte le configurazioni: STS3215 va bene.
- **Con il criterio della tappa 0** (picchi sotto 1,8 N.m, il 60% dello stallo di uno STS3215): con STS3250 sulle caviglie tutti gli STS3215 delle gambe restano sotto 1,7 N.m, e le caviglie restano al 53% del loro stallo.

## Scelta (Andrea, 19 dicembre 2026)

**STS3250 sulle due caviglie, STS3215 sul resto delle gambe** (circa +260 EUR con una caviglia di scorta, +39 g). Se al banco della tappa A anca e ginocchio risultano troppo lenti con il carico vero, si passa alla configurazione con 6 STS3250 (altri +320 EUR).

## Limiti

- E' simulazione: il passaggio al robot vero di solito toglie qualcosa. La gamba di prova (tappa A) serve a misurare ritardi, attriti e gioco dei servo veri e a rifare l'allenamento con quei numeri.
- Le coppie in piedi da fermi (0,5-0,7 N.m medi) sono piu' alte di quelle statiche (0,16 N.m): la policy fa piccoli aggiustamenti continui. Per il robot vero va aggiunta una modalita' "fermo" piu' tranquilla o un premio per stare immobili.
- Ciclo del passo fisso a 0,5 s; la velocita' massima dipende anche da questo, non solo dai servo.
