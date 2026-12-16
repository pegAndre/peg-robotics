"""Controlla che il modello delle animazioni e quello di simulazione abbiano lo stesso scheletro.

Uso:
    python movimenti/verifica_allineamento.py [percorso/sim/scimmietta_v3.xml]

Confronta, per ogni giunto motorizzato del modello di simulazione: esistenza, asse,
limiti, molla e posizione del giunto nella posa zero; poi la massa totale e la posizione del
baricentro nella posa zero. Le traiettorie delle mosse (angoli per nome di giunto) e
le verifiche di equilibrio valgono per tutti e due i modelli solo se il controllo passa.
"""
import sys
from pathlib import Path

import mujoco
import numpy as np

ROOT = Path(__file__).resolve().parent.parent
ANIM = Path(sys.argv[2]) if len(sys.argv) > 2 else ROOT / "movimenti" / "scimmietta_anim.xml"
SIM = Path(sys.argv[1]) if len(sys.argv) > 1 else ROOT / "sim" / "scimmietta_v3.xml"


def giunti(path):
    m = mujoco.MjModel.from_xml_path(str(path))
    d = mujoco.MjData(m)
    mujoco.mj_forward(m, d)
    base = d.xpos[m.body("bacino").id].copy()
    out = {}
    for i in range(m.njnt):
        if m.jnt_type[i] != mujoco.mjtJoint.mjJNT_HINGE:
            continue
        n = m.joint(i).name
        b = m.jnt_bodyid[i]
        R = d.xmat[b].reshape(3, 3)
        out[n] = dict(asse=R @ m.jnt_axis[i], pos=d.xanchor[i] - base, lim=np.degrees(m.jnt_range[i]),
                      molla=float(m.jnt_stiffness[i]))
    return out


def masse(path):
    m = mujoco.MjModel.from_xml_path(str(path))
    d = mujoco.MjData(m)
    mujoco.mj_forward(m, d)
    b = m.body("bacino").id
    return float(m.body_subtreemass[b]), d.subtree_com[b] - d.xpos[b]


def main():
    if not SIM.exists():
        print(f"{SIM} non trovato: niente da confrontare (il modello di simulazione e' nel branch del piano).")
        return 0
    a, s = giunti(ANIM), giunti(SIM)
    errori = 0
    for n, gs in s.items():
        if n not in a:
            print(f"MANCA nel modello animazioni: {n}")
            errori += 1
            continue
        ga = a[n]
        dp = np.linalg.norm(ga["pos"] - gs["pos"]) * 1000
        da = np.degrees(np.arccos(np.clip(np.dot(ga["asse"], gs["asse"]), -1, 1)))
        dl = np.abs(ga["lim"] - gs["lim"]).max()
        dk = abs(ga["molla"] - gs["molla"])
        stato = "ok" if dp < 1.0 and da < 0.5 and dl < 0.5 and dk < 0.01 else "DIVERSO"
        if stato != "ok":
            errori += 1
        molla = f"  molla {ga['molla']:.2f}/{gs['molla']:.2f} N.m/rad" if ga["molla"] or gs["molla"] else ""
        print(f"{n:22s} {stato:8s} posizione {dp:5.1f} mm  asse {da:5.1f} gradi  limiti {dl:5.1f} gradi{molla}")
    extra = sorted(set(a) - set(s) - {n for n in a if n.startswith(("dito", "coda_seg"))})
    if extra:
        print("Solo nel modello animazioni (motorizzati):", ", ".join(extra))
    (ma, ca), (ms, cs) = masse(ANIM), masse(SIM)
    dm, dc = abs(ma - ms) * 1000, np.linalg.norm(ca - cs) * 1000
    stato = "ok" if dm < 20 and dc < 3 else "DIVERSO"
    if stato != "ok":
        errori += 1
    print(f"{'massa e baricentro':22s} {stato:8s} massa {ma:.3f} / {ms:.3f} kg  baricentro spostato di {dc:.1f} mm")
    print("ALLINEATI" if errori == 0 else f"{errori} differenze")
    return 1 if errori else 0


if __name__ == "__main__":
    sys.exit(main())
