# Coppie e velocita' dei servo nelle mosse (dinamica inversa)

Generato da `sim/coppie_mosse.py` sulle traiettorie in `movimenti/traiettorie/` con il modello `sim/scimmietta_v3.xml`. Per ogni mossa e giunto: coppia richiesta all'albero (gravita' + inerzie, piedi a terra ripartiti), velocita' massima rispetto a quella a vuoto del servo, e **uso** = coppia richiesta / coppia disponibile a quella velocita' (curva coppia-velocita' lineare). Giudizio: OK se uso < 60% e velocita' < 80% di quella a vuoto; *al limite* fino al 100%; *non fattibile cosi'* oltre (serve rallentare la mossa).

STS3215 12 V: stallo 2.94 N.m, nominale 0.98 N.m, a vuoto 4.7 rad/s. SCS0009 6 V: stallo 0.23 N.m, a vuoto 10.5 rad/s.

| Mossa | Giudizio | Giunto peggiore | Coppia picco (N.m) | Velocita' max (% a vuoto) | Uso max | Coppia RMS peggiore (N.m) |
|---|---|---|---|---|---|---|
| ascolta | OK | collo_imbardata | 0.17 | 51% | 8% | 0.12 (caviglia_dx) |
| cammina | NON FATTIBILE cosi' | ginocchio_dx | 0.86 | 94% | 139% | 0.50 (ginocchio_dx) |
| cerca | OK | collo_imbardata | 0.12 | 52% | 7% | 0.12 (caviglia_sx) |
| curioso | OK | gomito_dx | 0.15 | 61% | 9% | 0.19 (vita_beccheggio) |
| festa | al limite | coda | 0.11 | 67% | 66% | 0.33 (ginocchio_dx) |
| gira | al limite | ginocchio_sx | 0.77 | 83% | 41% | 0.36 (ginocchio_dx) |
| indica | OK | gomito_dx | 0.32 | 68% | 21% | 0.15 (caviglia_sx) |
| porge | OK | coda | 0.09 | 39% | 51% | 0.12 (caviglia_sx) |
| posa_cesta | OK | gomito_dx | 0.39 | 62% | 18% | 0.84 (vita_beccheggio) |
| raccoglie | al limite | vita_beccheggio | 1.81 | 22% | 67% | 1.20 (vita_beccheggio) |
| respiro | OK | orecchio_sx | 0.04 | 38% | 21% | 0.15 (ginocchio_dx) |
| routine_buongiorno | NON FATTIBILE cosi' | ginocchio_dx | 0.86 | 94% | 139% | 0.29 (ginocchio_dx) |
| routine_dove_ho_lasciato | NON FATTIBILE cosi' | ginocchio_dx | 0.86 | 94% | 138% | 0.28 (ginocchio_dx) |
| routine_giro_guardia | NON FATTIBILE cosi' | ginocchio_dx | 0.86 | 94% | 139% | 0.33 (ginocchio_dx) |
| routine_riordino | NON FATTIBILE cosi' | ginocchio_sx | 0.88 | 99% | 194% | 0.68 (vita_beccheggio) |
| saluta | al limite | spalla_beccheggio_dx | 0.23 | 82% | 33% | 0.16 (ginocchio_sx) |
| scatta_foto | OK | collo_beccheggio | 0.21 | 30% | 8% | 0.26 (vita_beccheggio) |
| si_no | NON FATTIBILE cosi' | orecchio_dx | 0.09 | 76% | 109% | 0.12 (caviglia_sx) |
| si_siede | OK | vita_beccheggio | 0.77 | 5% | 26% | 0.61 (vita_beccheggio) |
| sveglia | OK | spalla_beccheggio_sx | 0.22 | 78% | 29% | 0.44 (vita_beccheggio) |

## Per giunto: caso peggiore su tutte le mosse

| Giunto | Servo | Giudizio | Mossa | Coppia picco (N.m) | Velocita' max (% a vuoto) | Uso max |
|---|---|---|---|---|---|---|
| ginocchio_sx | STS3215 | NON FATTIBILE cosi' | routine_riordino | 0.88 | 99% | 194% |
| ginocchio_dx | STS3215 | NON FATTIBILE cosi' | routine_riordino | 0.87 | 94% | 139% |
| orecchio_dx | SCS0009 | NON FATTIBILE cosi' | routine_giro_guardia | 0.09 | 76% | 109% |
| orecchio_sx | SCS0009 | NON FATTIBILE cosi' | routine_buongiorno | 0.09 | 76% | 109% |
| anca_beccheggio_sx | STS3215 | al limite | routine_riordino | 0.91 | 94% | 67% |
| anca_beccheggio_dx | STS3215 | al limite | routine_riordino | 0.92 | 94% | 56% |
| vita_beccheggio | STS3215 | al limite | routine_riordino | 1.81 | 22% | 67% |
| coda | SCS0009 | al limite | routine_dove_ho_lasciato | 0.11 | 67% | 66% |
| gomito_dx | STS3215 | al limite | routine_riordino | 0.39 | 87% | 42% |
| spalla_beccheggio_dx | STS3215 | al limite | routine_buongiorno | 0.23 | 82% | 33% |
| spalla_beccheggio_sx | STS3215 | OK | sveglia | 0.22 | 78% | 29% |
| caviglia_sx | STS3215 | OK | routine_buongiorno | 0.65 | 77% | 39% |
| caviglia_dx | STS3215 | OK | routine_riordino | 0.66 | 77% | 40% |
| spalla_rollio_sx | STS3215 | OK | routine_riordino | 0.42 | 67% | 28% |
| collo_beccheggio | STS3215 | OK | routine_giro_guardia | 0.52 | 67% | 37% |
| pinza_dx | STS3215 | OK | routine_riordino | 0.18 | 61% | 9% |
| collo_imbardata | STS3215 | OK | routine_buongiorno | 0.39 | 60% | 17% |
| gomito_sx | STS3215 | OK | routine_buongiorno | 0.27 | 57% | 14% |
| spalla_rollio_dx | STS3215 | OK | routine_dove_ho_lasciato | 0.18 | 54% | 11% |
| anca_rollio_sx | STS3215 | OK | routine_giro_guardia | 0.45 | 44% | 20% |
| anca_rollio_dx | STS3215 | OK | routine_giro_guardia | 0.45 | 44% | 20% |
| polso_dx | SCS0009 | OK | routine_buongiorno | 0.04 | 41% | 22% |
| collo_rollio | STS3215 | OK | routine_dove_ho_lasciato | 0.15 | 25% | 5% |
| anca_imbardata_dx | STS3215 | OK | routine_riordino | 0.12 | 24% | 5% |
| anca_imbardata_sx | STS3215 | OK | routine_giro_guardia | 0.12 | 24% | 5% |
| pinza_sx | STS3215 | OK | routine_buongiorno | 0.02 | 15% | 1% |
| polso_sx | SCS0009 | OK | routine_dove_ho_lasciato | 0.00 | 0% | 0% |
