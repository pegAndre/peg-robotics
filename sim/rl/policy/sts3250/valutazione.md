# Valutazione camminata: sts3250 (servo gambe STS3250)

Modello completo (33 gradi di liberta'), fisica a 2 ms, policy deterministica.
Coppia di stallo 4.91 N.m, velocita' a vuoto 7.9 rad/s.

| comando (m/s) | velocita' reale (m/s) | deriva in rotazione (rad/s) | caduto (nominale) | cadute con disturbi (su 5) | velocita' con disturbi (m/s) | tempo in saturazione (%) | coppia di picco, 99 percentile (N.m) | coppia media RMS del giunto piu' caricato (N.m) |
|---|---|---|---|---|---|---|---|---|
| 0.0 | 0.007 | -0.03 | no | 0 | 0.006 | 1 | 1.25 | 0.49 |
| 0.1 | 0.098 | -0.02 | no | 0 | 0.099 | 0 | 1.53 | 0.50 |
| 0.2 | 0.202 | -0.02 | no | 0 | 0.202 | 0 | 1.52 | 0.70 |
| 0.3 | 0.291 | -0.07 | no | 0 | 0.295 | 0 | 1.80 | 0.82 |
| 0.4 | 0.375 | -0.13 | no | 0 | 0.381 | 0 | 2.24 | 0.87 |
| 0.5 | 0.460 | -0.21 | no | 0 | 0.461 | 0 | 2.86 | 1.00 |
| 0.6 | 0.536 | -0.23 | no | 1 | 0.539 | 0 | 3.17 | 1.04 |

**Velocita' massima stabile (nessuna caduta, anche con disturbi): 0.46 m/s**

Picchi (99 percentile) per giunto, su tutti i comandi senza cadute:

| giunto | coppia di picco (N.m) | % dello stallo | coppia RMS max (N.m) | velocita' (rad/s) | % della velocita' a vuoto |
|---|---|---|---|---|---|
| anca_imbardata_sx | 0.49 | 10 | 0.21 | 2.8 | 36 |
| anca_rollio_sx | 0.75 | 15 | 0.33 | 2.7 | 35 |
| anca_beccheggio_sx | 1.72 | 35 | 0.75 | 7.3 | 92 |
| ginocchio_sx | 1.65 | 34 | 0.63 | 7.8 | 99 |
| caviglia_sx | 3.17 | 65 | 1.03 | 5.2 | 66 |
| anca_imbardata_dx | 0.45 | 9 | 0.16 | 1.5 | 19 |
| anca_rollio_dx | 1.07 | 22 | 0.49 | 5.3 | 67 |
| anca_beccheggio_dx | 1.13 | 23 | 0.61 | 6.7 | 85 |
| ginocchio_dx | 0.87 | 18 | 0.43 | 5.6 | 71 |
| caviglia_dx | 2.57 | 52 | 1.04 | 5.8 | 73 |
