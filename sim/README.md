# Simulazione MuJoCo della scimmietta v3

Modello fisico della scimmietta con le **proporzioni della foto 20** (`docs/concept/20-foto-ia-visiera-cammina.png`), scalato a 46 cm.

| File | Cosa fa |
|---|---|
| `scimmietta.py` | genera il modello MJCF dalle misure di `tools/fattibilita.py` |
| `scimmietta_v3.xml` | modello di riferimento: 27 giunti (con giunto in vita e molla di compensazione da 1,25 N.m/rad), 2,68 kg, servo STS3215 e SCS0009 con i loro limiti di coppia |
| `scimmietta_v3_senza_vita.xml` | variante senza giunto in vita, per confronto |
| `posture.py` | posture di riferimento e utilita' (caricamento, rendering) |
| `prove_statiche.py` | prove quasi-statiche: in piedi, appoggio singolo, raccolta da terra, braccio teso, testa inclinata (coppie contate includendo i fine corsa) |
| `coppie_mosse.py` | dinamica inversa sulle traiettorie di `movimenti/traiettorie/` con la curva coppia-velocita' dei servo |
| `rl/` | allenamento della camminata con RL su CPU (gratis): ambiente, PPO, valutazione, policy allenate e video (vedi `rl/README.md`) |
| `risultati/` | tabelle delle coppie, immagini e video delle prove; confronto dei servo in camminata in `risultati/camminata_rl.md` |

## Uso

```bash
pip install mujoco imageio imageio-ffmpeg
python sim/scimmietta.py                       # rigenera i modelli
MUJOCO_GL=egl python sim/prove_statiche.py --video
```

Su Windows togliere `MUJOCO_GL=egl`. Per guardare il modello: `python -m mujoco.viewer --mjcf sim/scimmietta_v3.xml`.

## Convenzioni

- x avanti, y sinistra, z alto. Suffissi `_sx` e `_dx` per sinistra e destra.
- `anca_beccheggio` negativo = coscia in avanti; `ginocchio` positivo = piega; piede piatto con `caviglia = -(anca + ginocchio)`.
- `spalla_beccheggio` negativo = braccio in avanti; `gomito` positivo = flessione; `vita_beccheggio` positivo = busto in avanti.
- Attuatori di posizione con `forcerange` pari alla coppia di stallo del servo: STS3215 12 V 2,94 N.m, SCS0009 0,23 N.m.

## Prossimo passo

La camminata e' allenata (`rl/`, risultati in `risultati/camminata_rl.md`). Prossimi passi: rifare l'allenamento con i servo scelti e i parametri misurati al banco sulla gamba di prova (ritardo, attrito, gioco), poi provare la policy sul robot vero appeso.
