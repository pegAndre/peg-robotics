"""Coppie ai giunti lungo le traiettorie delle mosse (dinamica inversa).

Prende i CSV di movimenti/traiettorie/ (30 Hz: posa del bacino + 27 giunti in
gradi, stessi nomi di sim/scimmietta_v3.xml), calcola velocita' e
accelerazioni, risolve la dinamica inversa con MuJoCo e ripartisce la forza
che il suolo deve dare tra i piedi a terra. Risultato: coppia di picco per
giunto e per mossa, confrontata con la nominale dello STS3215 12 V.

Il servo e' modellato con la curva coppia-velocita' lineare del motore DC:
coppia disponibile = stallo x (1 - |velocita'| / velocita' a vuoto). Per questo
nella dinamica inversa si tolgono smorzamento e attrito dei giunti del modello
(che in simulazione rappresentano proprio quella curva) e si confronta la
coppia richiesta all'albero con quella disponibile alla velocita' del momento.

Uso:
    python sim/coppie_mosse.py movimenti/traiettorie [--out sim/risultati/coppie_mosse.md]
"""
import csv
import glob
import math
import os
import sys

import mujoco
import numpy as np

sys.path.insert(0, os.path.dirname(__file__))
import posture as P  # noqa: E402

# Dati costruttore: STS3215 12 V 30 kg.cm, 0,222 s/60 gradi (45 giri/min);
# SCS0009 6 V 2,3 kg.cm, 0,1 s/60 gradi.
RATED_STS, STALL_STS, W0_STS = 10 * 0.0981, 30 * 0.0981, math.radians(60) / 0.222
RATED_SCS, STALL_SCS, W0_SCS = 2.3 / 3 * 0.0981, 2.3 * 0.0981, math.radians(60) / 0.1
CONTACT_Z = 0.004  # pianta del piede entro 4 mm dal suolo = appoggio


def load_csv(path, m):
    with open(path) as f:
        rows = list(csv.DictReader(f))
    t = np.array([float(r["t"]) for r in rows])
    qs = []
    for r in rows:
        q = np.zeros(m.nq)
        q[:7] = [float(r[k]) for k in ("bacino_x", "bacino_y", "bacino_z", "bacino_qw", "bacino_qx", "bacino_qy", "bacino_qz")]
        q[3:7] /= np.linalg.norm(q[3:7])
        for j in range(1, m.njnt):
            name = mujoco.mj_id2name(m, mujoco.mjtObj.mjOBJ_JOINT, j)
            if name in r:
                q[m.jnt_qposadr[j]] = math.radians(float(r[name]))
        qs.append(q)
    return t, np.array(qs)


def derivatives(m, t, qs):
    n = len(qs)
    v = np.zeros((n, m.nv))
    for i in range(n):
        a, b = max(i - 1, 0), min(i + 1, n - 1)
        if a == b:
            continue
        mujoco.mj_differentiatePos(m, v[i], t[b] - t[a], qs[a], qs[b])
    acc = np.zeros_like(v)
    for i in range(n):
        a, b = max(i - 1, 0), min(i + 1, n - 1)
        if a != b:
            acc[i] = (v[b] - v[a]) / (t[b] - t[a])
    # leggero filtro per non amplificare il rumore delle differenze finite
    k = np.array([0.25, 0.5, 0.25])
    for c in range(m.nv):
        acc[:, c] = np.convolve(np.pad(acc[:, c], 1, mode="edge"), k, mode="valid")
    return v, acc


def analyse(path, m, servo):
    d = mujoco.MjData(m)
    t, qs = load_csv(path, m)
    v, acc = derivatives(m, t, qs)
    jnames = [mujoco.mj_id2name(m, mujoco.mjtObj.mjOBJ_JOINT, j) for j in range(1, m.njnt)]
    dof = [m.jnt_dofadr[j] for j in range(1, m.njnt)]
    feet = {s: mujoco.mj_name2id(m, mujoco.mjtObj.mjOBJ_SITE, f"pianta_{s}") for s in ("sx", "dx")}
    nj = len(jnames)
    peak, speed, use, sq = np.zeros(nj), np.zeros(nj), np.zeros(nj), np.zeros(nj)
    unsupported = 0
    for i in range(len(t)):
        d.qpos[:], d.qvel[:], d.qacc[:] = qs[i], v[i], acc[i]
        mujoco.mj_inverse(m, d)
        f = d.qfrc_inverse.copy()
        down = [s for s, sid in feet.items() if d.site_xpos[sid][2] < CONTACT_Z]
        if not down:
            unsupported += 1
            continue
        J = []
        for s in down:
            jp, jr = np.zeros((3, m.nv)), np.zeros((3, m.nv))
            mujoco.mj_jacSite(m, d, jp, jr, feet[s])
            J.append(np.vstack([jp, jr]))
        J = np.vstack(J)
        # forza che il suolo deve dare sulla base flottante, ripartita tra i piedi a terra
        Fw, *_ = np.linalg.lstsq(J[:, :6].T, f[:6], rcond=None)
        tau = f - J.T @ Fw
        for k, a in enumerate(dof):
            stall, w0 = (STALL_SCS, W0_SCS) if servo[k] == "scs" else (STALL_STS, W0_STS)
            w = abs(v[i][a])
            avail = stall * max(1 - w / w0, 1e-3)
            peak[k] = max(peak[k], abs(tau[a]))
            speed[k] = max(speed[k], w / w0)
            use[k] = max(use[k], abs(tau[a]) / avail)
            sq[k] += tau[a] ** 2
    rms = np.sqrt(sq / max(len(t) - unsupported, 1))
    return jnames, peak, speed, use, rms, len(t), unsupported


def servo_of(m, name):
    aid = mujoco.mj_name2id(m, mujoco.mjtObj.mjOBJ_ACTUATOR, name)
    return "scs" if m.actuator_forcerange[aid][1] < 0.5 else "sts"


def verdict(use, speed):
    if speed > 1.0 or use > 1.0:
        return "NON FATTIBILE cosi'"
    if speed > 0.8 or use > 0.6:
        return "al limite"
    return "OK"


if __name__ == "__main__":
    src = sys.argv[1] if len(sys.argv) > 1 else "movimenti/traiettorie"
    out = sys.argv[sys.argv.index("--out") + 1] if "--out" in sys.argv else os.path.join(os.path.dirname(__file__), "risultati", "coppie_mosse.md")
    m = mujoco.MjModel.from_xml_path(P.XML)
    m.opt.disableflags |= mujoco.mjtDisableBit.mjDSBL_CONTACT
    m.dof_damping[:] = 0
    m.dof_frictionloss[:] = 0
    servo = [servo_of(m, mujoco.mj_id2name(m, mujoco.mjtObj.mjOBJ_JOINT, j)) for j in range(1, m.njnt)]
    lines = ["# Coppie e velocita' dei servo nelle mosse (dinamica inversa)", "",
             f"Generato da `sim/coppie_mosse.py` sulle traiettorie in `movimenti/traiettorie/` con il modello `sim/scimmietta_v3.xml`. "
             "Per ogni mossa e giunto: coppia richiesta all'albero (gravita' + inerzie, piedi a terra ripartiti), velocita' massima "
             "rispetto a quella a vuoto del servo, e **uso** = coppia richiesta / coppia disponibile a quella velocita' "
             "(curva coppia-velocita' lineare). Giudizio: OK se uso < 60% e velocita' < 80% di quella a vuoto; "
             "*al limite* fino al 100%; *non fattibile cosi'* oltre (serve rallentare la mossa).", "",
             f"STS3215 12 V: stallo {STALL_STS:.2f} N.m, nominale {RATED_STS:.2f} N.m, a vuoto {W0_STS:.1f} rad/s. "
             f"SCS0009 6 V: stallo {STALL_SCS:.2f} N.m, a vuoto {W0_SCS:.1f} rad/s.", "",
             "| Mossa | Giudizio | Giunto peggiore | Coppia picco (N.m) | Velocita' max (% a vuoto) | Uso max | Coppia RMS peggiore (N.m) |",
             "|---|---|---|---|---|---|---|"]
    per_joint = {}
    for path in sorted(glob.glob(os.path.join(src, "*.csv"))):
        name = os.path.basename(path)[:-4]
        jn, pk, sp, us, rms, n, nos = analyse(path, m, servo)
        score = np.maximum(us / 0.6, sp / 0.8)
        k = int(np.argmax(score))
        kr = int(np.argmax(rms))
        lines.append(f"| {name} | {verdict(us[k], sp[k])} | {jn[k]} | {pk[k]:.2f} | {100*sp[k]:.0f}% | {100*us[k]:.0f}% | {rms[kr]:.2f} ({jn[kr]}) |")
        for i in range(len(jn)):
            per_joint.setdefault(jn[i], []).append((max(us[i] / 0.6, sp[i] / 0.8), us[i], sp[i], pk[i], name))
    lines += ["", "## Per giunto: caso peggiore su tutte le mosse", "",
              "| Giunto | Servo | Giudizio | Mossa | Coppia picco (N.m) | Velocita' max (% a vuoto) | Uso max |", "|---|---|---|---|---|---|---|"]
    for jname, vals in sorted(per_joint.items(), key=lambda kv: -max(v[0] for v in kv[1])):
        _, us, sp, pk, mv = max(vals)
        sv = "SCS0009" if servo_of(m, jname) == "scs" else "STS3215"
        lines.append(f"| {jname} | {sv} | {verdict(us, sp)} | {mv} | {pk:.2f} | {100*sp:.0f}% | {100*us:.0f}% |")
    os.makedirs(os.path.dirname(out), exist_ok=True)
    with open(out, "w") as f:
        f.write("\n".join(lines) + "\n")
    print("\n".join(lines))
