# Camminata con RL (gratis, su CPU)

Allenamento della camminata della scimmietta v3 con PPO (Stable-Baselines3) in MuJoCo, senza GPU e senza servizi a pagamento.
Venti milioni di passi richiedono circa due ore su 4 core.

| File | Cosa fa |
|---|---|
| `env_cammina.py` | ambiente gymnasium: modello `sim/scimmietta_v3.xml`, controllo a 50 Hz dei 10 servo delle gambe, servo modellati come motori DC, comandi di velocita', ricompense, disturbi casuali |
| `vec_batch.py` | piu' ambienti per processo: su 4 core circa 3 volte piu' passi al secondo del `SubprocVecEnv` standard |
| `train.py` | allenamento PPO con checkpoint ogni 500 mila passi in `runs/<nome>/` (cartella non salvata su git) |
| `valuta.py` | prova la policy sul modello completo a 2 ms: velocita' raggiunta per comando, cadute con e senza disturbi, coppie di picco e medie, velocita' dei giunti, video |
| `policy/<servo>/` | policy finali: `policy.zip`, `vecnormalize.pkl`, curva di apprendimento `log.tsv`, `valutazione.md`, `camminata.mp4` |

## Scelte del modello

- **Servo come motori DC**: coppia = clip(kp x errore, +/- stallo) - (stallo / velocita' a vuoto) x velocita'. In saturazione segue la retta coppia-velocita' del costruttore. Il secondo termine (forza controelettromotrice) e' integrato da MuJoCo come smorzamento implicito.
- **Allenamento sul modello ridotto**: busto, braccia, testa, coda e orecchie sono bloccati nella posa di riposo (stessa massa e inerzia), 16 gradi di liberta' invece di 33, fisica a 4 ms. La **valutazione** usa il modello completo a 2 ms: se la policy cammina anche li', non sfrutta difetti della semplificazione.
- **Osservazioni** solo da sensori che il robot avra': gravita' e giroscopio dall'IMU, angoli e velocita' dei servo delle gambe, ultima azione, comando, fase del passo (ciclo di 0,5 s).
- **Comandi**: avanti da -0,15 a 0,6 m/s, laterale +/- 0,1 m/s, rotazione +/- 0,8 rad/s, oppure fermo.
- **Disturbi casuali** (per il passaggio al robot vero): masse +/-10%, peso in piu' sul busto fino a 150 g, attrito dei piedi 0,6-1,2, guadagno dei servo +/-15%, tensione della batteria (stallo da 85% a 105%), ritardo di un passo di controllo, spinte ogni 3-6 s.
- **Configurazioni dei servo**: `sts3215` (tutte le gambe), `sts3250` (tutte le gambe), `misto` (STS3250 su anca beccheggio, ginocchio e caviglia, STS3215 su anca imbardata e rollio), `caviglie` (STS3250 solo sulle caviglie). La massa in piu' degli STS3250 (19,5 g ciascuno) e' aggiunta al corpo che li porta.

## Policy allenate (19 dicembre 2026)

| Cartella | Come e' stata allenata | Velocita' massima senza cadute |
|---|---|---|
| `policy/sts3215` | 20 milioni di passi da zero | 0,56 m/s |
| `policy/sts3250` | 20 milioni di passi da zero | 0,54 m/s |
| `policy/misto` | da `sts3250`, altri 8 milioni di passi | 0,49 m/s |
| `policy/caviglie` | da `sts3215`, altri 8 milioni di passi | 0,57 m/s |
| `policy/sts3215_morbido` | da `sts3215`, altri 8 milioni di passi con penalita' 5 volte piu' forti su coppie e scatti (`--k_coppie 0.1 --k_liscia 0.1`) | 0,51 m/s |

Confronto e proposta in `sim/risultati/camminata_rl.md`. Per continuare da una policy: `--riprendi sim/rl/policy/<cartella>`.

## Uso

```bash
pip install mujoco gymnasium stable-baselines3 torch imageio imageio-ffmpeg
python sim/rl/train.py --nome sts3215 --servo sts3215 --passi 20e6
MUJOCO_GL=egl python sim/rl/valuta.py sim/rl/policy/sts3215 --servo sts3215 --video
```

Su Windows togliere `MUJOCO_GL=egl`.
