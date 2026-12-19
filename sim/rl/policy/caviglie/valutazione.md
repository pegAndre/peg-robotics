# Valutazione camminata: caviglie (servo gambe CAVIGLIE)

Modello completo (33 gradi di liberta'), fisica a 2 ms, policy deterministica.
Servo per giunto (sx e dx): anca_imbardata STS3215, anca_rollio STS3215, anca_beccheggio STS3215, ginocchio STS3215, caviglia STS3250.
STS3215: stallo 2,94 N.m, nominale 0,98 N.m, 4,7 rad/s a vuoto. STS3250: stallo 4,91 N.m, nominale 1,57 N.m, 7,9 rad/s a vuoto.

| comando (m/s) | velocita' reale (m/s) | deriva in rotazione (rad/s) | caduto (nominale) | cadute con disturbi (su 5) | velocita' con disturbi (m/s) | tempo in saturazione (%) | coppia di picco, 99 percentile (N.m) | coppia media RMS del giunto piu' caricato (N.m) |
|---|---|---|---|---|---|---|---|---|
| 0.0 | 0.019 | -0.09 | no | 0 | 0.017 | 5 | 1.59 | 0.69 |
| 0.1 | 0.087 | -0.07 | no | 0 | 0.091 | 6 | 1.68 | 0.76 |
| 0.2 | 0.181 | -0.05 | no | 0 | 0.176 | 9 | 1.93 | 0.84 |
| 0.3 | 0.281 | -0.10 | no | 0 | 0.274 | 12 | 2.17 | 0.98 |
| 0.4 | 0.387 | -0.06 | no | 0 | 0.383 | 15 | 2.38 | 1.05 |
| 0.5 | 0.489 | -0.03 | no | 0 | 0.472 | 16 | 2.59 | 1.10 |
| 0.6 | 0.566 | -0.05 | no | 0 | 0.547 | 19 | 2.60 | 1.12 |

**Velocita' massima stabile (nessuna caduta, anche con disturbi): 0.57 m/s**

Picchi (99 percentile) per giunto, su tutti i comandi senza cadute:

| giunto | coppia di picco (N.m) | % dello stallo | coppia RMS max (N.m) | velocita' (rad/s) | % della velocita' a vuoto |
|---|---|---|---|---|---|
| anca_imbardata_sx | 1.46 | 50 | 0.22 | 2.1 | 45 |
| anca_rollio_sx | 1.53 | 52 | 0.54 | 4.5 | 94 |
| anca_beccheggio_sx | 1.35 | 46 | 0.61 | 5.2 | 111 |
| ginocchio_sx | 1.68 | 57 | 0.73 | 4.9 | 104 |
| caviglia_sx | 2.26 | 46 | 1.00 | 4.9 | 62 |
| anca_imbardata_dx | 0.52 | 18 | 0.16 | 1.7 | 35 |
| anca_rollio_dx | 1.34 | 45 | 0.52 | 2.9 | 61 |
| anca_beccheggio_dx | 1.36 | 46 | 0.53 | 5.1 | 108 |
| ginocchio_dx | 1.38 | 47 | 0.53 | 4.9 | 103 |
| caviglia_dx | 2.60 | 53 | 1.12 | 5.2 | 67 |
