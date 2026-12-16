"""Calcoli di fattibilita' della scimmietta bipede v3 (stime di primo livello).

Uso: python tools/fattibilita.py
Tutte le grandezze in SI (kg, m, N*m, W). I valori sono stime da verificare
in simulazione MuJoCo e poi sul banco prova.
"""
import math

G = 9.81

# ---------------- Servo candidati (dati costruttore) ----------------
SERVO = {
    # nome: (coppia di stallo N*m, coppia nominale N*m, massa kg)
    "STS3215 12V": (30 * 0.0981, 10 * 0.0981, 0.055),
    "SCS0009 6V": (2.3 * 0.0981, 2.3 / 3 * 0.0981, 0.009),  # nominale stimata = 1/3 dello stallo
}

# ---------------- Geometria (altezza totale circa 42 cm) ----------------
L_FOOT_H = 0.035   # altezza caviglia dal suolo
L_SHIN = 0.075
L_THIGH = 0.075
HIP_HALF_WIDTH = 0.04
FOOT_LEN, FOOT_W = 0.115, 0.06
L_UPPER_ARM, L_FOREARM, L_HAND = 0.07, 0.065, 0.05

# ---------------- Bilancio di massa ----------------
MASS = {
    "testa: guscio, visiera, display, camera, audio": 0.200,
    "collo: 2x STS3215 + 1x SCS0009 + staffe": 0.140,
    "orecchie: 2x SCS0009 + gusci": 0.040,
    "busto: Raspberry Pi 5 + AI HAT+ 2 + dissipatore": 0.110,
    "busto: batteria 3S1P 18650 (Molicel P28A) + BMS": 0.160,
    "busto: elettronica (bus servo, step-down, IMU, ToF, cablaggi)": 0.120,
    "busto: telaio 4 barre alluminio + gusci + pulsante STOP": 0.220,
    "coda segmentata + 1x SCS0009 + LED": 0.050,
    "braccio sx: 4x STS3215 (pinza inclusa) + 1x SCS0009 + struttura": 0.305,
    "braccio dx: 4x STS3215 (pinza inclusa) + 1x SCS0009 + struttura": 0.305,
    "bacino: staffe anca + cablaggi": 0.090,
    "gamba sx: 5x STS3215 + struttura + piede con gommino": 0.390,
    "gamba dx: 5x STS3215 + struttura + piede con gommino": 0.390,
}
M_TOT = sum(MASS.values())
M_LEG = MASS["gamba sx: 5x STS3215 + struttura + piede con gommino"]
M_SHIN_FOOT = 0.16   # parte della gamba sotto il ginocchio
M_ARM = MASS["braccio sx: 4x STS3215 (pinza inclusa) + 1x SCS0009 + struttura"]
M_OBJ = 0.100        # oggetto trasportato
M_UPPER = M_TOT - 2 * M_LEG  # tutto sopra le anche

DYN = 2.0  # fattore dinamico per picchi in camminata / rialzata

def knee_x(bend_deg):
    """Spostamento orizzontale del ginocchio rispetto alla caviglia con il
    baricentro sopra la caviglia (accovacciata simmetrica)."""
    return L_SHIN * math.sin(math.radians(bend_deg / 2))

cases = []
def case(name, joint, torque, servo):
    stall, rated, _ = SERVO[servo]
    cases.append((name, joint, torque, torque * DYN if "statico" not in name else torque, servo, rated, stall))

# Gambe
case("In piedi, appoggio singolo, ginocchio piegato 30 gradi", "ginocchio",
     (M_TOT - M_SHIN_FOOT) * G * knee_x(30), "STS3215 12V")
case("Appoggio singolo, baricentro sul bordo esterno del piede", "caviglia rollio",
     (M_TOT - 0.05) * G * FOOT_W / 2, "STS3215 12V")
case("Appoggio singolo, baricentro a 2 cm avanti/indietro", "caviglia beccheggio",
     (M_TOT - 0.05) * G * 0.02, "STS3215 12V")
case("Appoggio singolo, bacino che oscilla di lato", "anca rollio",
     (M_TOT - M_LEG) * G * HIP_HALF_WIDTH, "STS3215 12V")
case("Accovacciata profonda per raccogliere (ginocchio 100 gradi), su 2 gambe", "ginocchio",
     (M_TOT - 2 * M_SHIN_FOOT + M_OBJ) / 2 * G * knee_x(100), "STS3215 12V")
case("Busto piegato in avanti di 40 gradi per raccogliere, su 2 gambe", "anca beccheggio",
     M_UPPER / 2 * G * 0.10 * math.sin(math.radians(40)), "STS3215 12V")
# Rialzarsi da terra (prono): spinta con le braccia
case("Rialzata da terra: braccia che spingono (40% del peso)", "spalla beccheggio",
     0.2 * M_TOT * G * (L_UPPER_ARM + L_FOREARM) * math.sin(math.radians(45)), "STS3215 12V")
# Braccia con oggetto
case("Braccio teso orizzontale con oggetto da 100 g", "spalla beccheggio",
     M_OBJ * G * (L_UPPER_ARM + L_FOREARM + L_HAND) + M_ARM * 0.8 * G * 0.08, "STS3215 12V")
case("Avambraccio orizzontale con oggetto da 100 g", "gomito",
     M_OBJ * G * (L_FOREARM + L_HAND) + 0.08 * G * 0.04, "STS3215 12V")
case("Polso con pinza e oggetto da 100 g", "polso rotazione",
     (M_OBJ + 0.03) * G * 0.01, "SCS0009 6V")
case("Collo: testa inclinata in avanti, baricentro testa a 3 cm", "collo beccheggio",
     0.24 * G * 0.03, "STS3215 12V")

# Presa: forza necessaria e disponibile
GRIP_MU = 0.5
grip_needed = M_OBJ * G * DYN / (2 * GRIP_MU)
grip_avail_scs = SERVO["SCS0009 6V"][1] / 0.03
grip_avail = SERVO["STS3215 12V"][1] / 0.04  # pinza con STS3215 e leva di 4 cm

# Baricentro
com_h = 0.20
margin_x = FOOT_LEN / 2

# ---------------- Energia ----------------
P = {
    "Raspberry Pi 5 + AI HAT+ 2 (medio)": 8.0,
    "Display, camera, audio, LED": 2.0,
    "Servo in camminata (30% del tempo)": 0.3 * 35.0,
    "Servo fermo in piedi o gesti (70% del tempo)": 0.7 * 8.0,
}
P_AVG = sum(P.values())
BATT_WH = 3 * 3.6 * 2.8  # 3S1P Molicel P28A 2800 mAh (alta corrente per i picchi dei servo)
USABLE = 0.85
autonomy_h = BATT_WH * USABLE / P_AVG

if __name__ == "__main__":
    print(f"Massa totale stimata: {M_TOT:.2f} kg (sopra le anche {M_UPPER:.2f} kg)")
    for k, v in MASS.items():
        print(f"  {k}: {v*1000:.0f} g")
    print(f"\nFattore dinamico usato: {DYN}")
    print(f"{'Caso':70s} {'Giunto':18s} {'Statico':>8s} {'Picco':>8s} {'Nominale':>9s} {'Stallo':>7s}  Esito")
    for name, joint, t, tp, servo, rated, stall in cases:
        if tp <= rated:
            ok = "OK"
        elif tp <= 0.6 * stall:
            ok = "OK con margine ridotto"
        else:
            ok = "CRITICO"
        print(f"{name:70s} {joint:18s} {t:8.2f} {tp:8.2f} {rated:9.2f} {stall:7.2f}  {ok} ({servo})")
    print(f"\nPresa: forza necessaria {grip_needed:.1f} N; con SCS0009 {grip_avail_scs:.1f} N (troppo poco margine), con STS3215 {grip_avail:.1f} N")
    print(f"Baricentro a circa {com_h*100:.0f} cm, margine avanti/indietro nel piede +/-{margin_x*100:.1f} cm")
    print(f"\nPotenza media: {P_AVG:.1f} W  (batteria {BATT_WH:.0f} Wh)  autonomia stimata {autonomy_h*60:.0f} min")
    for k, v in P.items():
        print(f"  {k}: {v:.1f} W")
