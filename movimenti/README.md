# movimenti/: mosse, routine e video della scimmietta

Codice dello studio dei movimenti (`docs/MOVIMENTI.md`) e del linguaggio del corpo (`docs/COMPORTAMENTI.md`). Genera i video in `docs/movimenti/video/`, le GIF in `docs/movimenti/gif/`, il rapporto `docs/movimenti/VERIFICA_MOSSE.md`, il foglio delle espressioni `docs/movimenti/espressioni_visiera.png` e le traiettorie in `movimenti/traiettorie/`.

## File

| File | Cosa contiene |
|---|---|
| `modello.py` | Genera `scimmietta_anim.xml`: stesso scheletro, limiti e masse di `sim/scimmietta_v3.xml`, piu' i gusci, la visiera, la coda a segmenti, le dita delle pinze e gli oggetti di scena |
| `cinematica.py` | Cinematica inversa di tutto il corpo (piedi piatti, mani, baricentro, sguardo), poligono d'appoggio |
| `linguaggio.py` | Vocabolario espressivo: 14 espressioni della visiera, colori dei LED di coda e antenna, pose delle orecchie |
| `mosse.py` | Le 16 mosse e le 4 routine (catene di mosse) |
| `render.py` | Calcola le pose, verifica equilibrio e velocita' dei servo, disegna video e GIF, scrive rapporto e traiettorie |
| `verifica_allineamento.py` | Controlla che il modello animato e quello di simulazione abbiano gli stessi giunti, masse e baricentro |
| `traiettorie/*.csv` | Per ogni mossa e routine, a 30 Hz: posa del bacino e angoli dei 27 giunti in gradi |

Convenzioni dei giunti: in testa a `modello.py` (le stesse di `sim/`).

## Requisiti

- Python 3.10 o piu' recente con `mujoco` (3.x), `numpy`, `pillow`.
- `ffmpeg` nel PATH, solo per i video e le GIF.

Windows (PowerShell, dalla cartella del progetto):

```powershell
py -m venv .venv
.venv\Scripts\pip install mujoco numpy pillow
winget install ffmpeg
.venv\Scripts\python movimenti\render.py --solo-verifica
```

Linux:

```bash
python3 -m venv .venv && .venv/bin/pip install mujoco numpy pillow
sudo apt install ffmpeg libegl1      # libegl1 per il rendering senza schermo
.venv/bin/python movimenti/render.py --solo-verifica
```

Su Linux senza schermo `render.py` usa da solo il rendering EGL (`MUJOCO_GL=egl`); su Windows e macOS va bene il default.

## Comandi

```bash
python movimenti/render.py                                   # tutto: video, GIF, rapporto, espressioni
python movimenti/render.py saluta routine_riordino           # solo alcune mosse o routine
python movimenti/render.py --solo-verifica --esporta --rapporto   # solo numeri, rapporto e CSV (circa 1,5 minuti)
python movimenti/verifica_allineamento.py sim/scimmietta_v3.xml   # confronto con il modello di simulazione
python movimenti/modello.py                                  # rigenera solo scimmietta_anim.xml
```

Tutti i video insieme richiedono circa 15 minuti su 4 core (si possono lanciare piu' `render.py` in parallelo con mosse diverse). Senza `--rapporto`, quando si danno dei nomi il rapporto non viene riscritto.

## Aggiungere una mossa

1. In `mosse.py` crea una sottoclasse di `Mossa` con `nome`, `titolo`, `attivita`, `descr`, `durata`, `camera` e il metodo `posa(c, t, o)`: imposta gli angoli diretti con `self.in_piedi(c, o, giunti, mani=...)` e lo sguardo con `c.guarda(punto)`, e restituisce `stato(...)` (espressione, LED, frase, sensori, nota).
2. Aggiungila a `catalogo()` o a una routine in `routine()`.
3. Lancia `python movimenti/render.py nome_mossa` e controlla nella riga stampata i margini (positivi) e la velocita' dei servo (sotto l'80-85%).
