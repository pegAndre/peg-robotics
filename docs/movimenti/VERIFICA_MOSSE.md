# Verifica automatica delle mosse

Generato da `movimenti/render.py`. Per ogni mossa e routine: margine minimo del baricentro e dello ZMP dal bordo del poligono d'appoggio (positivo = dentro, stabile), errore massimo della IK su mani e piedi (se la mano non arriva al bersaglio), velocita' massima richiesta a un servo rispetto a quella a vuoto (STS3215 270 gradi/s, SCS0009 600 gradi/s), giunti arrivati a fine corsa.

| Mossa / routine | Durata | Margine baricentro | Margine ZMP | Errore mano | Velocita' servo max | Giunti a fine corsa | Parti usate |
|---|---|---|---|---|---|---|---|
| In attesa: respira e si guarda intorno | 6.0 s | +42 mm | +42 mm | 0 mm | 34% (orecchio_sx) | - | Collo, Orecchie, Coda |
| Cammina | 6.3 s | +6 mm | +19 mm | 0 mm | 87% (anca_beccheggio_dx) | - | Gambe, Braccia, Collo, Coda |
| Gira sul posto di 90 gradi | 4.9 s | +10 mm | +19 mm | 0 mm | 76% (ginocchio_sx) | - | Gambe, Collo, Coda |
| Saluta con la mano | 5.0 s | +42 mm | +42 mm | 0 mm | 81% (spalla_beccheggio_dx) | - | Gambe, Braccia, Pinze, Collo, Orecchie, Coda |
| Annuisce e scuote la testa | 4.4 s | +42 mm | +42 mm | 0 mm | 58% (collo_imbardata) | - | Collo, Orecchie, Coda |
| Curioso: inclina la testa | 4.5 s | +42 mm | +42 mm | 0 mm | 61% (gomito_dx) | - | Braccia, Collo, Orecchie, Coda |
| Ascolta una domanda | 3.6 s | +42 mm | +42 mm | 0 mm | 49% (collo_imbardata) | - | Collo, Orecchie, Coda |
| Cerca con lo sguardo | 4.5 s | +42 mm | +42 mm | 0 mm | 52% (collo_imbardata) | - | Collo, Orecchie, Coda |
| Indica un punto | 4.2 s | +42 mm | +41 mm | 0 mm | 66% (gomito_dx) | - | Braccia, Pinze, Collo, Orecchie, Coda |
| Guarda e scatta una foto | 4.6 s | +38 mm | +37 mm | 0 mm | 30% (collo_beccheggio) | - | Gambe, Vita, Collo, Orecchie, Coda |
| Si accovaccia e raccoglie le chiavi | 8.0 s | +42 mm | +39 mm | 8 mm | 82% (gomito_dx) | collo_beccheggio, spalla_rollio_dx, vita_beccheggio | Gambe, Vita, Braccia, Pinze, Collo, Coda |
| Posa l'oggetto nella cesta | 6.0 s | +42 mm | +41 mm | 7 mm | 59% (pinza_dx) | - | Gambe, Vita, Braccia, Pinze, Collo, Coda |
| Porge l'oggetto | 5.4 s | +42 mm | +42 mm | 10 mm | 52% (pinza_dx) | - | Braccia, Pinze, Coda |
| Si sveglia sulla base e si stiracchia | 6.5 s | +42 mm | +42 mm | 0 mm | 77% (spalla_beccheggio_sx) | - | Gambe, Vita, Braccia, Collo, Orecchie, Coda |
| Si siede sulla base e si addormenta | 4.5 s | +42 mm | +42 mm | 0 mm | 22% (ginocchio_dx) | - | Gambe, Braccia, Collo, Orecchie, Coda |
| Contento: piccolo balletto | 3.6 s | +42 mm | +42 mm | 0 mm | 69% (spalla_beccheggio_dx) | - | Gambe, Braccia, Pinze, Collo, Orecchie, Coda |
| Buongiorno e routine | 33.9 s | +6 mm | +19 mm | 0 mm | 87% (anca_beccheggio_dx) | - | Gambe, Vita, Braccia, Pinze, Collo, Orecchie, Coda |
| Giro di guardia | 36.1 s | +6 mm | +19 mm | 0 mm | 87% (anca_beccheggio_dx) | - | Gambe, Vita, Braccia, Collo, Orecchie, Coda |
| Dove ho lasciato...? | 35.8 s | +6 mm | +19 mm | 4 mm | 87% (anca_beccheggio_dx) | collo_beccheggio | Gambe, Vita, Braccia, Pinze, Collo, Orecchie, Coda |
| Riordino e portami... | 35.6 s | +6 mm | +19 mm | 8 mm | 88% (anca_beccheggio_sx) | collo_beccheggio, spalla_rollio_dx, vita_beccheggio | Gambe, Vita, Braccia, Pinze, Collo, Orecchie, Coda |

Lettura: margine ZMP sotto +5 mm = mossa al limite, da rallentare o da verificare in simulazione dinamica; velocita' sopra l'80% = il servo non ce la fa sotto carico, da rallentare.
