# Valutazione camminata: sts3215_morbido (servo gambe STS3215)

Modello completo (33 gradi di liberta'), fisica a 2 ms, policy deterministica.
Servo per giunto (sx e dx): anca_imbardata STS3215, anca_rollio STS3215, anca_beccheggio STS3215, ginocchio STS3215, caviglia STS3215.
STS3215: stallo 2,94 N.m, nominale 0,98 N.m, 4,7 rad/s a vuoto. STS3250: stallo 4,91 N.m, nominale 1,57 N.m, 7,9 rad/s a vuoto.

| comando (m/s) | velocita' reale (m/s) | deriva in rotazione (rad/s) | caduto (nominale) | cadute con disturbi (su 5) | velocita' con disturbi (m/s) | tempo in saturazione (%) | coppia di picco, 99 percentile (N.m) | coppia media RMS del giunto piu' caricato (N.m) |
|---|---|---|---|---|---|---|---|---|
| 0.0 | -0.005 | -0.02 | no | 0 | -0.010 | 7 | 1.87 | 0.56 |
| 0.1 | 0.094 | -0.01 | no | 0 | 0.091 | 9 | 1.65 | 0.72 |
| 0.2 | 0.186 | -0.01 | no | 0 | 0.179 | 11 | 1.56 | 0.82 |
| 0.3 | 0.282 | 0.02 | no | 0 | 0.277 | 13 | 1.70 | 0.87 |
| 0.4 | 0.367 | -0.03 | no | 0 | 0.365 | 15 | 2.09 | 0.89 |
| 0.5 | 0.448 | -0.16 | no | 0 | 0.454 | 14 | 2.41 | 0.92 |
| 0.6 | 0.514 | -0.13 | no | 0 | 0.502 | 17 | 2.67 | 1.05 |

**Velocita' massima stabile (nessuna caduta, anche con disturbi): 0.51 m/s**

Picchi (99 percentile) per giunto, su tutti i comandi senza cadute:

| giunto | coppia di picco (N.m) | % dello stallo | coppia RMS max (N.m) | velocita' (rad/s) | % della velocita' a vuoto |
|---|---|---|---|---|---|
| anca_imbardata_sx | 0.68 | 23 | 0.16 | 2.2 | 47 |
| anca_rollio_sx | 1.11 | 38 | 0.46 | 2.8 | 58 |
| anca_beccheggio_sx | 1.33 | 45 | 0.57 | 5.1 | 109 |
| ginocchio_sx | 1.57 | 53 | 0.60 | 5.2 | 110 |
| caviglia_sx | 2.48 | 84 | 1.05 | 4.4 | 94 |
| anca_imbardata_dx | 0.50 | 17 | 0.20 | 2.4 | 51 |
| anca_rollio_dx | 1.03 | 35 | 0.48 | 2.7 | 58 |
| anca_beccheggio_dx | 1.42 | 48 | 0.48 | 4.9 | 104 |
| ginocchio_dx | 1.28 | 44 | 0.61 | 5.5 | 116 |
| caviglia_dx | 2.67 | 91 | 0.98 | 4.4 | 93 |
