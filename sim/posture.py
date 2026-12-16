"""Posture di riferimento (angoli in gradi) e utilita' comuni per le prove."""
import math
import os

import mujoco
import numpy as np

XML = os.path.join(os.path.dirname(__file__), "scimmietta_v3.xml")


def load():
    m = mujoco.MjModel.from_xml_path(XML)
    return m, mujoco.MjData(m)


def legs(a_hip, a_knee, a_ankle=None, roll=0.0, side=None):
    """Gambe con piede parallelo al suolo: caviglia = -(anca + ginocchio)."""
    if a_ankle is None:
        a_ankle = -(a_hip + a_knee)
    out = {}
    for s in ([side] if side else ["sx", "dx"]):
        out.update({f"anca_beccheggio_{s}": a_hip, f"ginocchio_{s}": a_knee,
                    f"caviglia_{s}": a_ankle, f"anca_rollio_{s}": roll})
    return out


ARMS_RELAX = {"spalla_beccheggio_sx": -10, "spalla_beccheggio_dx": -10,
              "spalla_rollio_sx": 12, "spalla_rollio_dx": 12,
              "gomito_sx": 25, "gomito_dx": 25}

STAND = {**legs(-15, 30), **ARMS_RELAX}


def apply(m, d, pose, set_qpos=True):
    for name, deg in pose.items():
        aid = mujoco.mj_name2id(m, mujoco.mjtObj.mjOBJ_ACTUATOR, name)
        d.ctrl[aid] = math.radians(deg)
        if set_qpos:
            jid = mujoco.mj_name2id(m, mujoco.mjtObj.mjOBJ_JOINT, name)
            d.qpos[m.jnt_qposadr[jid]] = math.radians(deg)


def settle_on_floor(m, d):
    """Mette il robot appoggiato al suolo (piedi a filo pavimento)."""
    mujoco.mj_forward(m, d)
    zmin = min(d.site_xpos[mujoco.mj_name2id(m, mujoco.mjtObj.mjOBJ_SITE, s)][2]
               for s in ("pianta_sx", "pianta_dx"))
    d.qpos[2] -= zmin - 0.0005
    mujoco.mj_forward(m, d)


def com(m, d):
    return d.subtree_com[0].copy()


def actuator_torques(m, d):
    return {mujoco.mj_id2name(m, mujoco.mjtObj.mjOBJ_ACTUATOR, i): float(d.actuator_force[i])
            for i in range(m.nu)}


def renderer(m, w=640, h=480):
    os.environ.setdefault("MUJOCO_GL", "egl")
    return mujoco.Renderer(m, h, w)


def snap(r, m, d, azim=135, elev=-12, dist=0.95, look=(0, 0, 0.2)):
    cam = mujoco.MjvCamera()
    cam.lookat[:] = np.array(look)
    cam.distance, cam.azimuth, cam.elevation = dist, azim, elev
    r.update_scene(d, camera=cam)
    return r.render()
