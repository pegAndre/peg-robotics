# Valutazione camminata: sts3215 (servo gambe STS3215)

Modello completo (33 gradi di liberta'), fisica a 2 ms, policy deterministica.
Coppia di stallo 2.94 N.m, velocita' a vuoto 4.7 rad/s.

| comando (m/s) | velocita' reale (m/s) | deriva in rotazione (rad/s) | caduto (nominale) | cadute con disturbi (su 5) | velocita' con disturbi (m/s) | tempo in saturazione (%) | coppia di picco, 99 percentile (N.m) | coppia media RMS del giunto piu' caricato (N.m) |
|---|---|---|---|---|---|---|---|---|
| 0.0 | -0.018 | 0.02 | no | 0 | -0.023 | 6 | 2.09 | 0.66 |
| 0.1 | 0.066 | 0.01 | no | 0 | 0.072 | 8 | 1.68 | 0.76 |
| 0.2 | 0.172 | 0.00 | no | 0 | 0.171 | 10 | 1.87 | 0.79 |
| 0.3 | 0.283 | 0.04 | no | 0 | 0.268 | 14 | 1.93 | 0.92 |
| 0.4 | 0.374 | 0.10 | no | 0 | 0.368 | 16 | 2.61 | 0.94 |
| 0.5 | 0.490 | 0.06 | no | 0 | 0.473 | 17 | 2.64 | 1.07 |
| 0.6 | 0.563 | -0.12 | no | 0 | 0.555 | 19 | 2.60 | 1.09 |

**Velocita' massima stabile (nessuna caduta, anche con disturbi): 0.56 m/s**

Picchi (99 percentile) per giunto, su tutti i comandi senza cadute:

| giunto | coppia di picco (N.m) | % dello stallo | coppia RMS max (N.m) | velocita' (rad/s) | % della velocita' a vuoto |
|---|---|---|---|---|---|
| anca_imbardata_sx | 0.70 | 24 | 0.15 | 2.0 | 43 |
| anca_rollio_sx | 1.20 | 41 | 0.49 | 4.6 | 97 |
| anca_beccheggio_sx | 1.46 | 50 | 0.61 | 5.4 | 114 |
| ginocchio_sx | 1.87 | 64 | 0.78 | 4.8 | 103 |
| caviglia_sx | 2.64 | 90 | 1.09 | 4.0 | 85 |
| anca_imbardata_dx | 0.78 | 27 | 0.23 | 3.2 | 68 |
| anca_rollio_dx | 1.20 | 41 | 0.50 | 3.8 | 81 |
| anca_beccheggio_dx | 1.51 | 51 | 0.61 | 5.0 | 106 |
| ginocchio_dx | 1.54 | 52 | 0.64 | 5.4 | 113 |
| caviglia_dx | 2.61 | 89 | 1.07 | 4.6 | 97 |
