# Valutazione camminata: misto (servo gambe MISTO)

Modello completo (33 gradi di liberta'), fisica a 2 ms, policy deterministica.
Servo per giunto (sx e dx): anca_imbardata STS3215, anca_rollio STS3215, anca_beccheggio STS3250, ginocchio STS3250, caviglia STS3250.
STS3215: stallo 2,94 N.m, nominale 0,98 N.m, 4,7 rad/s a vuoto. STS3250: stallo 4,91 N.m, nominale 1,57 N.m, 7,9 rad/s a vuoto.

| comando (m/s) | velocita' reale (m/s) | deriva in rotazione (rad/s) | caduto (nominale) | cadute con disturbi (su 5) | velocita' con disturbi (m/s) | tempo in saturazione (%) | coppia di picco, 99 percentile (N.m) | coppia media RMS del giunto piu' caricato (N.m) |
|---|---|---|---|---|---|---|---|---|
| 0.0 | 0.002 | -0.04 | no | 0 | 0.001 | 0 | 1.86 | 0.52 |
| 0.1 | 0.093 | -0.01 | no | 0 | 0.093 | 0 | 1.41 | 0.52 |
| 0.2 | 0.201 | 0.04 | no | 0 | 0.201 | 1 | 1.58 | 0.66 |
| 0.3 | 0.290 | 0.05 | no | 0 | 0.300 | 0 | 1.99 | 0.84 |
| 0.4 | 0.385 | 0.01 | no | 0 | 0.387 | 1 | 2.86 | 1.01 |
| 0.5 | 0.445 | -0.04 | no | 0 | 0.446 | 0 | 2.91 | 1.01 |
| 0.6 | 0.492 | 0.00 | no | 0 | 0.506 | 1 | 2.95 | 1.03 |

**Velocita' massima stabile (nessuna caduta, anche con disturbi): 0.49 m/s**

Picchi (99 percentile) per giunto, su tutti i comandi senza cadute:

| giunto | coppia di picco (N.m) | % dello stallo | coppia RMS max (N.m) | velocita' (rad/s) | % della velocita' a vuoto |
|---|---|---|---|---|---|
| anca_imbardata_sx | 0.40 | 14 | 0.20 | 2.7 | 56 |
| anca_rollio_sx | 0.88 | 30 | 0.44 | 1.5 | 31 |
| anca_beccheggio_sx | 1.48 | 30 | 0.70 | 7.2 | 92 |
| ginocchio_sx | 1.99 | 40 | 0.67 | 7.2 | 91 |
| caviglia_sx | 2.95 | 60 | 1.00 | 6.3 | 80 |
| anca_imbardata_dx | 0.33 | 11 | 0.14 | 1.8 | 39 |
| anca_rollio_dx | 1.03 | 35 | 0.48 | 3.9 | 82 |
| anca_beccheggio_dx | 1.33 | 27 | 0.70 | 7.0 | 89 |
| ginocchio_dx | 1.23 | 25 | 0.53 | 6.6 | 84 |
| caviglia_dx | 2.83 | 58 | 1.03 | 5.1 | 64 |
