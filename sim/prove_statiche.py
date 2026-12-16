"""Prove quasi-statiche della scimmietta v3 in MuJoCo.

Misura le coppie che i servo devono dare in posture chiave e controlla la
stabilita'. Uso:
    MUJOCO_GL=egl python sim/prove_statiche.py [--video]
Scrive i risultati in sim/risultati/prove_statiche.md (+ immagini e video).
"""
import math
import os
import sys

import mujoco
import numpy as np

sys.path.insert(0, os.path.dirname(__file__))
import posture as P  # noqa: E402

OUT = os.path.join(os.path.dirname(__file__), "risultati")
os.makedirs(OUT, exist_ok=True)
STALL, RATED = 30 * 0.0981, 10 * 0.0981
VIDEO = "--video" in sys.argv


def joint_torques(m, d):
    """Coppia che il giunto deve reggere: forza dell'attuatore piu' l'eventuale
    reazione del fine corsa (se il giunto e' appoggiato al fine corsa, quella
    coppia nella realta' la deve dare il servo o una battuta meccanica)."""
    tau = d.actuator_force.copy()
    for i in range(d.nefc):
        if d.efc_type[i] == mujoco.mjtConstraint.mjCNSTR_LIMIT_JOINT:
            jid = d.efc_id[i]
            name = mujoco.mj_id2name(m, mujoco.mjtObj.mjOBJ_JOINT, jid)
            aid = mujoco.mj_name2id(m, mujoco.mjtObj.mjOBJ_ACTUATOR, name)
            if aid >= 0:
                tau[aid] += d.efc_force[i] * d.efc_J[i * m.nv + m.jnt_dofadr[jid]]
    return tau


def run(m, d, secs, frames=None, r=None, every=20, cam=None):
    """Simula e restituisce le coppie medie dell'ultimo mezzo secondo."""
    n = int(secs / m.opt.timestep)
    acc, cnt = np.zeros(m.nu), 0
    for i in range(n):
        mujoco.mj_step(m, d)
        if i >= n - int(0.5 / m.opt.timestep):
            acc += np.abs(joint_torques(m, d))
            cnt += 1
        if frames is not None and i % every == 0:
            frames.append(P.snap(r, m, d, **(cam or {})))
    return acc / max(cnt, 1)


def name(m, i):
    return mujoco.mj_id2name(m, mujoco.mjtObj.mjOBJ_ACTUATOR, i)


def fallen(m, d):
    """Caduto se tocca terra con qualcosa che non sia piedi o mani."""
    ok = set()
    for g in range(m.ngeom):
        b = mujoco.mj_id2name(m, mujoco.mjtObj.mjOBJ_BODY, m.geom_bodyid[g]) or ""
        if b.startswith(("piede", "mano", "dito", "pavimento")) or m.geom_bodyid[g] == 0:
            ok.add(g)
    return any(c.geom1 not in ok or c.geom2 not in ok for c in d.contact[:d.ncon])


def support_check(m, d):
    """Distanza del baricentro dal centro dei piedi (x avanti, y laterale)."""
    c = P.com(m, d)
    feet = [d.site_xpos[mujoco.mj_name2id(m, mujoco.mjtObj.mjOBJ_SITE, s)] for s in ("pianta_sx", "pianta_dx")]
    fc = (feet[0] + feet[1]) / 2
    return c, c - fc


def set_hand_load(m, side, kg):
    bid = mujoco.mj_name2id(m, mujoco.mjtObj.mjOBJ_BODY, f"mano_{side}")
    m.body_mass[bid] = 0.085 - 0.02 + kg
    mujoco.mj_setConst(m, mujoco.MjData(m))


results = []
media = []


def report(title, m, d, tau, note=""):
    rows = sorted(((name(m, i), tau[i]) for i in range(m.nu)), key=lambda x: -x[1])[:6]
    results.append((title, rows, note, fallen(m, d)))


def scenario(title, pose, secs=3.0, hand_load=None, cam=None, img=None, interp=None):
    m, d = P.load()
    if hand_load:
        set_hand_load(m, *hand_load)
    start = P.STAND
    P.apply(m, d, start if interp else pose)
    P.settle_on_floor(m, d)
    r = P.renderer(m, 480, 360) if (VIDEO or img) else None
    frames = [] if (VIDEO and interp) else None
    if interp:
        steps = int(interp / m.opt.timestep)
        s0 = {k: v for k, v in start.items()}
        for i in range(steps):
            a = 0.5 - 0.5 * math.cos(math.pi * i / steps)
            cur = {k: s0.get(k, 0) * (1 - a) + pose.get(k, 0) * a for k in set(s0) | set(pose)}
            P.apply(m, d, cur, set_qpos=False)
            mujoco.mj_step(m, d)
            if frames is not None and i % 25 == 0:
                frames.append(P.snap(r, m, d, **(cam or {})))
    tau = run(m, d, secs, frames, r, 25, cam)
    c, off = support_check(m, d)
    note = f"baricentro a {c[2]*100:.1f} cm da terra, {off[0]*100:+.1f} cm avanti rispetto al centro dei piedi"
    if hand_load:
        h = d.site_xpos[mujoco.mj_name2id(m, mujoco.mjtObj.mjOBJ_SITE, f"presa_{hand_load[0]}")]
        note += f"; mano a {h[2]*100:.1f} cm da terra e {h[0]*100:+.1f} cm avanti"
    report(title, m, d, tau, note)
    if img and r is not None:
        import imageio
        p = os.path.join(OUT, img)
        imageio.imwrite(p, P.snap(r, m, d, **(cam or {})))
        media.append(p)
    if interp and frames is not None:
        steps = int(interp / m.opt.timestep)
        for i in range(steps):
            a = 0.5 - 0.5 * math.cos(math.pi * i / steps)
            cur = {k: pose.get(k, 0) * (1 - a) + start.get(k, 0) * a for k in set(start) | set(pose)}
            P.apply(m, d, cur, set_qpos=False)
            mujoco.mj_step(m, d)
            if i % 25 == 0:
                frames.append(P.snap(r, m, d, **(cam or {})))
    if frames:
        import imageio
        p = os.path.join(OUT, (img or title)[:-4] + ".mp4")
        imageio.mimsave(p, frames, fps=20, macro_block_size=8)
        media.append(p)
    return m, d


def _single_support_model(side, roll, weld=False):
    other = "dx" if side == "sx" else "sx"
    sgn = 1 if side == "sx" else -1
    if weld:
        xml = open(P.XML).read().replace(
            "</worldbody>", f'</worldbody>\n  <equality><weld body1="piede_{side}" solref="0.004 1"/></equality>')
        m = mujoco.MjModel.from_xml_string(xml)
    else:
        m = mujoco.MjModel.from_xml_path(P.XML)
    d = mujoco.MjData(m)
    pose = {**P.STAND, **P.legs(-15, 30, side=side, roll=sgn * roll), **P.legs(-40, 70, side=other, roll=sgn * roll)}
    P.apply(m, d, pose)
    # bacino ruotato in modo che il piede d'appoggio resti piatto al suolo
    ang = math.radians(-sgn * roll)
    d.qpos[3:7] = [math.cos(ang / 2), math.sin(ang / 2), 0, 0]
    mujoco.mj_forward(m, d)
    z = d.site_xpos[mujoco.mj_name2id(m, mujoco.mjtObj.mjOBJ_SITE, f"pianta_{side}")][2]
    d.qpos[2] -= z - 0.0005
    mujoco.mj_forward(m, d)
    return m, d


def single_support(side="sx"):
    """Appoggio singolo: piede d'appoggio piatto e vincolato al suolo, l'altra
    gamba sollevata, bacino inclinato finche' il baricentro sta sopra il piede
    d'appoggio (come a meta' di un passo lento)."""
    best = None
    for roll in np.arange(0, 30.5, 0.5):
        m, d = _single_support_model(side, roll)
        c = P.com(m, d)
        foot = d.site_xpos[mujoco.mj_name2id(m, mujoco.mjtObj.mjOBJ_SITE, f"pianta_{side}")]
        err = abs(c[1] - foot[1])
        if best is None or err < best[0]:
            best = (err, roll)
    roll = best[1]
    m, d = _single_support_model(side, roll, weld=True)
    tau = run(m, d, 3.0)
    c = P.com(m, d)
    foot = d.site_xpos[mujoco.mj_name2id(m, mujoco.mjtObj.mjOBJ_SITE, f"pianta_{side}")]
    other = "dx" if side == "sx" else "sx"
    swing = d.site_xpos[mujoco.mj_name2id(m, mujoco.mjtObj.mjOBJ_SITE, f"pianta_{other}")]
    note = (f"bacino inclinato di {roll:.1f} gradi; baricentro a {abs(c[1]-foot[1])*100:.1f} cm di lato "
            f"e {(c[0]-foot[0])*100:+.1f} cm avanti rispetto al centro del piede; piede sollevato a {swing[2]*100:.1f} cm")
    report(f"Appoggio singolo sul piede {side} (statico)", m, d, tau, note)
    if VIDEO:
        import imageio
        r = P.renderer(m, 480, 360)
        p = os.path.join(OUT, "appoggio_singolo.png")
        imageio.imwrite(p, P.snap(r, m, d, azim=180, elev=-5, dist=0.9, look=(0, 0, 0.2)))
        media.append(p)
    return roll


# posa trovata con una ricerca a griglia (mano piu' bassa restando stabile, solo i piedi a terra):
# accovacciata + busto piegato di 60 gradi con il giunto in vita
CROUCH = {**P.legs(-100, 130, a_ankle=-20), "vita_beccheggio": 60,
          "spalla_beccheggio_sx": -30, "spalla_beccheggio_dx": -30,
          "spalla_rollio_sx": 8, "spalla_rollio_dx": 8, "gomito_sx": 0, "gomito_dx": 0,
          "collo_beccheggio": -20, "pinza_sx": 20}
REACH = {**P.STAND, "spalla_beccheggio_sx": -90, "gomito_sx": 0, "spalla_rollio_sx": 5}
HEAD_DOWN = {**P.STAND, "collo_beccheggio": 35}

if __name__ == "__main__":
    front = dict(azim=150, elev=-10, dist=0.9, look=(0, 0, 0.2))
    side = dict(azim=95, elev=-8, dist=0.9, look=(0.03, 0, 0.17))
    scenario("In piedi, ginocchia piegate 30 gradi", P.STAND, img="in_piedi.png", cam=front)
    single_support("sx")
    scenario("Accovacciata per raccogliere da terra, oggetto 100 g in mano", CROUCH, hand_load=("sx", 0.1),
             img="accovacciata.png", cam=side, interp=1.5 if VIDEO else None)
    scenario("Braccio teso in avanti con oggetto 100 g", REACH, hand_load=("sx", 0.1), img="braccio_teso.png", cam=front)
    scenario("Testa inclinata in avanti al massimo", HEAD_DOWN)

    lines = ["# Risultati prove statiche in MuJoCo", "",
             "Generato da `sim/prove_statiche.py` sul modello `sim/scimmietta_v3.xml` (proporzioni foto 20, 46 cm, "
             "2,68 kg, 27 giunti con la vita). Coppie medie a regime (N.m) sui 6 giunti piu' caricati. Riferimento STS3215 12 V: "
             f"nominale {RATED:.2f} N.m, stallo {STALL:.2f} N.m.", ""]
    for title, rows, note, fell in results:
        lines += [f"## {title}", "", f"Esito: {'**CADUTO**' if fell else 'stabile'}; {note}.", "",
                  "| Giunto | Coppia (N.m) | % della nominale |", "|---|---|---|"]
        for n, t in rows:
            lines.append(f"| {n} | {t:.2f} | {100*t/RATED:.0f}% |")
        lines.append("")
    with open(os.path.join(OUT, "prove_statiche.md"), "w") as f:
        f.write("\n".join(lines))
    print("\n".join(lines))
    print("media:", media)
