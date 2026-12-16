# Risultati prove statiche in MuJoCo

Generato da `sim/prove_statiche.py` sul modello `sim/scimmietta_v3.xml` (proporzioni foto 20, 46 cm, 2,68 kg, 27 giunti con la vita). Coppie medie a regime (N.m) sui 6 giunti piu' caricati. Riferimento STS3215 12 V: nominale 0.98 N.m, stallo 2.94 N.m.

## In piedi, ginocchia piegate 30 gradi

Esito: stabile; baricentro a 21.8 cm da terra, -0.8 cm avanti rispetto al centro dei piedi.

| Giunto | Coppia (N.m) | % della nominale |
|---|---|---|
| ginocchio_dx | 0.16 | 16% |
| ginocchio_sx | 0.16 | 16% |
| spalla_beccheggio_dx | 0.06 | 7% |
| spalla_beccheggio_sx | 0.06 | 7% |
| gomito_sx | 0.04 | 4% |
| gomito_dx | 0.04 | 4% |

## Appoggio singolo sul piede sx (statico)

Esito: stabile; bacino inclinato di 25.0 gradi; baricentro a 0.0 cm di lato e -0.7 cm avanti rispetto al centro del piede; piede sollevato a 5.0 cm.

| Giunto | Coppia (N.m) | % della nominale |
|---|---|---|
| ginocchio_sx | 0.30 | 31% |
| caviglia_sx | 0.12 | 12% |
| spalla_rollio_dx | 0.11 | 12% |
| collo_rollio | 0.10 | 10% |
| anca_beccheggio_sx | 0.07 | 7% |
| spalla_beccheggio_dx | 0.06 | 6% |

## Accovacciata per raccogliere da terra, oggetto 100 g in mano

Esito: stabile; baricentro a 12.5 cm da terra, +1.0 cm avanti rispetto al centro dei piedi; mano a 1.1 cm da terra e -1.0 cm avanti.

| Giunto | Coppia (N.m) | % della nominale |
|---|---|---|
| anca_beccheggio_sx | 0.68 | 69% |
| anca_beccheggio_dx | 0.60 | 61% |
| caviglia_sx | 0.31 | 31% |
| caviglia_dx | 0.29 | 29% |
| collo_beccheggio | 0.12 | 12% |
| spalla_beccheggio_sx | 0.11 | 11% |

## Braccio teso in avanti con oggetto 100 g

Esito: stabile; baricentro a 22.6 cm da terra, +0.7 cm avanti rispetto al centro dei piedi; mano a 27.4 cm da terra e +17.7 cm avanti.

| Giunto | Coppia (N.m) | % della nominale |
|---|---|---|
| vita_beccheggio | 0.35 | 36% |
| spalla_beccheggio_sx | 0.31 | 32% |
| caviglia_sx | 0.26 | 26% |
| caviglia_dx | 0.25 | 25% |
| anca_beccheggio_sx | 0.20 | 20% |
| anca_beccheggio_dx | 0.19 | 20% |

## Testa inclinata in avanti al massimo

Esito: stabile; baricentro a 21.6 cm da terra, -0.0 cm avanti rispetto al centro dei piedi.

| Giunto | Coppia (N.m) | % della nominale |
|---|---|---|
| vita_beccheggio | 0.19 | 19% |
| caviglia_sx | 0.15 | 15% |
| caviglia_dx | 0.15 | 15% |
| collo_beccheggio | 0.14 | 14% |
| anca_beccheggio_sx | 0.10 | 11% |
| anca_beccheggio_dx | 0.10 | 11% |
