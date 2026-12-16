# Coppie e velocita' dei servo nelle mosse (dinamica inversa)

Generato da `sim/coppie_mosse.py` (thread di simulazione, PR #1, commit 65200b1) sulle traiettorie in `movimenti/traiettorie/` di questo branch, con il modello `sim/scimmietta_v3.xml` che ha la molla di compensazione in vita (1,25 N.m/rad). Per ogni mossa e giunto: coppia richiesta all'albero (gravita' + inerzie, piedi a terra ripartiti), velocita' massima rispetto a quella a vuoto del servo, e **uso** = coppia richiesta / coppia disponibile a quella velocita' (curva coppia-velocita' lineare). Giudizio: OK se uso < 60% e velocita' < 80% di quella a vuoto; *al limite* fino al 100%; *non fattibile cosi'* oltre (serve rallentare la mossa).

STS3215 12 V: stallo 2.94 N.m, nominale 0.98 N.m, a vuoto 4.7 rad/s. SCS0009 6 V: stallo 0.23 N.m, a vuoto 10.5 rad/s.

| Mossa | Giudizio | Giunto peggiore | Coppia picco (N.m) | Velocita' max (% a vuoto) | Uso max | Coppia RMS peggiore (N.m) |
|---|---|---|---|---|---|---|
| ascolta | OK | collo_imbardata | 0.17 | 51% | 8% | 0.12 (caviglia_dx) |
| cammina | OK | anca_beccheggio_dx | 0.46 | 64% | 21% | 0.46 (ginocchio_dx) |
| cerca | OK | collo_imbardata | 0.12 | 52% | 7% | 0.12 (caviglia_sx) |
| curioso | OK | gomito_dx | 0.15 | 61% | 9% | 0.12 (caviglia_sx) |
| festa | OK | ginocchio_sx | 0.68 | 72% | 38% | 0.33 (ginocchio_dx) |
| gira | OK | ginocchio_dx | 0.91 | 54% | 33% | 0.42 (ginocchio_dx) |
| indica | OK | gomito_dx | 0.32 | 68% | 21% | 0.15 (caviglia_sx) |
| porge | OK | coda | 0.09 | 39% | 51% | 0.12 (caviglia_sx) |
| posa_cesta | OK | gomito_dx | 0.39 | 62% | 18% | 0.42 (anca_beccheggio_dx) |
| raccoglie | OK | gomito_dx | 0.26 | 63% | 15% | 0.56 (anca_beccheggio_dx) |
| respiro | OK | orecchio_sx | 0.04 | 38% | 21% | 0.15 (ginocchio_dx) |
| routine_buongiorno | OK | spalla_beccheggio_sx | 0.22 | 78% | 29% | 0.30 (ginocchio_dx) |
| routine_dove_ho_lasciato | OK | gomito_dx | 0.36 | 75% | 26% | 0.28 (ginocchio_dx) |
| routine_giro_guardia | OK | collo_beccheggio | 0.52 | 67% | 37% | 0.33 (ginocchio_dx) |
| routine_riordino | OK | ginocchio_sx | 0.90 | 72% | 43% | 0.34 (anca_beccheggio_dx) |
| saluta | OK | spalla_beccheggio_dx | 0.20 | 63% | 17% | 0.16 (ginocchio_sx) |
| scatta_foto | OK | collo_beccheggio | 0.21 | 30% | 8% | 0.18 (ginocchio_sx) |
| si_no | OK | collo_imbardata | 0.39 | 60% | 17% | 0.12 (caviglia_sx) |
| si_siede | OK | ginocchio_dx | 0.35 | 23% | 14% | 0.31 (anca_beccheggio_sx) |
| sveglia | OK | spalla_beccheggio_sx | 0.22 | 78% | 29% | 0.23 (ginocchio_dx) |

## Per giunto: caso peggiore su tutte le mosse

| Giunto | Servo | Giudizio | Mossa | Coppia picco (N.m) | Velocita' max (% a vuoto) | Uso max |
|---|---|---|---|---|---|---|
| spalla_beccheggio_sx | STS3215 | OK | sveglia | 0.22 | 78% | 29% |
| spalla_beccheggio_dx | STS3215 | OK | routine_buongiorno | 0.22 | 78% | 29% |
| gomito_dx | STS3215 | OK | routine_dove_ho_lasciato | 0.36 | 75% | 26% |
| ginocchio_sx | STS3215 | OK | routine_riordino | 0.90 | 72% | 43% |
| ginocchio_dx | STS3215 | OK | festa | 0.68 | 71% | 37% |
| coda | SCS0009 | OK | porge | 0.09 | 39% | 51% |
| spalla_rollio_sx | STS3215 | OK | routine_riordino | 0.42 | 67% | 28% |
| collo_beccheggio | STS3215 | OK | routine_giro_guardia | 0.52 | 67% | 37% |
| anca_beccheggio_dx | STS3215 | OK | routine_riordino | 0.86 | 65% | 31% |
| anca_beccheggio_sx | STS3215 | OK | routine_riordino | 0.85 | 64% | 30% |
| pinza_dx | STS3215 | OK | routine_riordino | 0.18 | 61% | 9% |
| collo_imbardata | STS3215 | OK | routine_buongiorno | 0.39 | 60% | 17% |
| gomito_sx | STS3215 | OK | routine_buongiorno | 0.27 | 57% | 14% |
| caviglia_sx | STS3215 | OK | routine_dove_ho_lasciato | 0.56 | 54% | 28% |
| caviglia_dx | STS3215 | OK | routine_riordino | 0.56 | 54% | 28% |
| spalla_rollio_dx | STS3215 | OK | routine_dove_ho_lasciato | 0.18 | 54% | 11% |
| orecchio_sx | SCS0009 | OK | routine_riordino | 0.06 | 51% | 36% |
| orecchio_dx | SCS0009 | OK | routine_riordino | 0.06 | 51% | 36% |
| polso_dx | SCS0009 | OK | routine_buongiorno | 0.04 | 41% | 22% |
| anca_rollio_sx | STS3215 | OK | routine_dove_ho_lasciato | 0.39 | 35% | 15% |
| anca_rollio_dx | STS3215 | OK | routine_dove_ho_lasciato | 0.38 | 35% | 15% |
| vita_beccheggio | STS3215 | OK | posa_cesta | 0.55 | 16% | 21% |
| anca_imbardata_dx | STS3215 | OK | routine_riordino | 0.12 | 24% | 5% |
| anca_imbardata_sx | STS3215 | OK | routine_giro_guardia | 0.12 | 24% | 5% |
| collo_rollio | STS3215 | OK | festa | 0.15 | 22% | 5% |
| pinza_sx | STS3215 | OK | routine_riordino | 0.02 | 15% | 1% |
| polso_sx | SCS0009 | OK | festa | 0.00 | 0% | 0% |
