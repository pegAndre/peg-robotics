# Risultati prove statiche in MuJoCo

Generato da `sim/prove_statiche.py` sul modello `sim/scimmietta_v3.xml` (proporzioni foto 20, 46 cm, 2,57 kg). Coppie medie a regime (N.m) sui 6 giunti piu' caricati. Riferimento STS3215 12 V: nominale 0.98 N.m, stallo 2.94 N.m.

## In piedi, ginocchia piegate 30 gradi

Esito: stabile; baricentro a 21.5 cm da terra, -0.8 cm avanti rispetto al centro dei piedi.

| Giunto | Coppia (N.m) | % della nominale |
|---|---|---|
| ginocchio_sx | 0.15 | 15% |
| ginocchio_dx | 0.15 | 15% |
| spalla_beccheggio_sx | 0.06 | 7% |
| spalla_beccheggio_dx | 0.06 | 7% |
| gomito_sx | 0.04 | 4% |
| gomito_dx | 0.04 | 4% |

## Appoggio singolo sul piede sx (statico)

Esito: stabile; bacino inclinato di 25.5 gradi; baricentro a 0.1 cm di lato e -0.7 cm avanti rispetto al centro del piede; piede sollevato a 5.0 cm.

| Giunto | Coppia (N.m) | % della nominale |
|---|---|---|
| ginocchio_sx | 0.28 | 29% |
| caviglia_sx | 0.12 | 13% |
| spalla_rollio_dx | 0.11 | 12% |
| collo_rollio | 0.11 | 12% |
| anca_beccheggio_sx | 0.07 | 7% |
| spalla_beccheggio_dx | 0.06 | 6% |

## Accovacciata per raccogliere da terra, oggetto 100 g in mano

Esito: **CADUTO**; baricentro a 8.1 cm da terra, +14.7 cm avanti rispetto al centro dei piedi; mano a 1.3 cm da terra e +11.1 cm avanti.

| Giunto | Coppia (N.m) | % della nominale |
|---|---|---|
| spalla_beccheggio_sx | 0.53 | 54% |
| spalla_beccheggio_dx | 0.52 | 53% |
| gomito_sx | 0.38 | 38% |
| gomito_dx | 0.36 | 37% |
| collo_beccheggio | 0.34 | 35% |
| ginocchio_sx | 0.09 | 9% |

## Braccio teso in avanti con oggetto 100 g

Esito: stabile; baricentro a 22.4 cm da terra, +0.5 cm avanti rispetto al centro dei piedi; mano a 27.8 cm da terra e +17.4 cm avanti.

| Giunto | Coppia (N.m) | % della nominale |
|---|---|---|
| spalla_beccheggio_sx | 0.31 | 32% |
| caviglia_sx | 0.22 | 23% |
| caviglia_dx | 0.21 | 22% |
| anca_beccheggio_sx | 0.17 | 17% |
| anca_beccheggio_dx | 0.17 | 17% |
| gomito_sx | 0.14 | 14% |

## Testa inclinata in avanti al massimo

Esito: stabile; baricentro a 21.3 cm da terra, -0.1 cm avanti rispetto al centro dei piedi.

| Giunto | Coppia (N.m) | % della nominale |
|---|---|---|
| caviglia_dx | 0.13 | 13% |
| caviglia_sx | 0.13 | 13% |
| anca_beccheggio_sx | 0.09 | 9% |
| anca_beccheggio_dx | 0.09 | 9% |
| ginocchio_sx | 0.06 | 6% |
| ginocchio_dx | 0.06 | 6% |
