"""Cinematica per le animazioni: IK di tutto il corpo, baricentro, ZMP, poligono d'appoggio.

Ogni fotogramma di una mossa dice cosa si vuole (piedi a terra in un certo punto,
una mano su un oggetto, il bacino a una certa altezza, gli angoli dei giunti
espressivi) e la IK trova gli angoli di gambe, braccia e bacino che lo realizzano,
tenendo il baricentro sopra i piedi quando il bacino non e' imposto.
"""
import math
from pathlib import Path

import mujoco
import numpy as np

XML = Path(__file__).with_name("scimmietta_anim.xml")

LATI = ("sx", "dx")
GAMBA = ("anca_imbardata", "anca_rollio", "anca_beccheggio", "ginocchio", "caviglia")
BRACCIO = ("spalla_beccheggio", "spalla_rollio", "gomito")

# posa base "in piedi" (gradi), uguale a sim/posture.py (STAND)
IN_PIEDI = {}
for _s in LATI:
    IN_PIEDI.update({f"anca_beccheggio_{_s}": -15, f"ginocchio_{_s}": 30, f"caviglia_{_s}": -15,
                     f"spalla_beccheggio_{_s}": -10, f"spalla_rollio_{_s}": 12, f"gomito_{_s}": 25})

# velocita' massime a vuoto dei servo (gradi/s): STS3215 12 V 0,222 s/60 gradi; SCS0009 6 V 0,1 s/60 gradi
VEL_MAX = {"STS3215": 270.0, "SCS0009": 600.0}

# gruppi di giunti per il pannello "canali del corpo"
GRUPPI = {
    "Gambe": [f"{j}_{s}" for s in LATI for j in GAMBA],
    "Vita": ["vita_beccheggio"],
    "Braccia": [f"{j}_{s}" for s in LATI for j in BRACCIO + ("polso",)],
    "Pinze": ["pinza_sx", "pinza_dx"],
    "Collo": ["collo_imbardata", "collo_beccheggio", "collo_rollio"],
    "Orecchie": ["orecchio_sx", "orecchio_dx"],
    "Coda": ["coda"],
}


def ease(a):
    a = min(max(a, 0.0), 1.0)
    return 0.5 - 0.5 * math.cos(math.pi * a)


def rotz(yaw):
    c, s = math.cos(yaw), math.sin(yaw)
    return np.array([[c, -s, 0], [s, c, 0], [0, 0, 1.0]])


def quat_rpy(roll, pitch, yaw):
    q = np.zeros(4)
    mat = np.zeros(9)
    cr, sr, cp, sp, cy, sy = (math.cos(roll), math.sin(roll), math.cos(pitch), math.sin(pitch),
                              math.cos(yaw), math.sin(yaw))
    R = np.array([[cy * cp, cy * sp * sr - sy * cr, cy * sp * cr + sy * sr],
                  [sy * cp, sy * sp * sr + cy * cr, sy * sp * cr - cy * sr],
                  [-sp, cp * sr, cp * cr]])
    mat[:] = R.ravel()
    mujoco.mju_mat2Quat(q, mat)
    return q


PESO_PIANTA = (20.0, 20.0, 20.0)   # rollio, beccheggio, imbardata della pianta


def rot_err(R, Rd, w=(1, 1, 1)):
    e = 0.5 * (np.cross(R[:, 0], Rd[:, 0]) + np.cross(R[:, 1], Rd[:, 1]) + np.cross(R[:, 2], Rd[:, 2]))
    return e * np.array(w)


class Corpo:
    def __init__(self, xml=XML):
        self.m = mujoco.MjModel.from_xml_path(str(xml))
        self.d = mujoco.MjData(self.m)
        m = self.m
        self.jid = {m.joint(i).name: i for i in range(m.njnt)}
        self.qadr = {n: m.jnt_qposadr[i] for n, i in self.jid.items()}
        self.vadr = {n: m.jnt_dofadr[i] for n, i in self.jid.items()}
        self.rng = {n: np.degrees(m.jnt_range[i]) for n, i in self.jid.items()}
        self.site = {m.site(i).name: i for i in range(m.nsite)}
        self.mocap = {m.body(i).name: m.body_mocapid[i] for i in range(m.nbody) if m.body_mocapid[i] >= 0}
        self.foot_geom = {s: [g for g in range(m.ngeom) if m.geom_bodyid[g] == m.body(f"piede_{s}").id][-1] for s in LATI}
        self.foot_half = {s: m.geom_rbound[self.foot_geom[s]] for s in LATI}
        # mezza lunghezza e larghezza della suola (mesh scalata): dalla scala della mesh
        gid = self.foot_geom["sx"]
        mid = m.geom_dataid[gid]
        self.suola = (m.mesh_scale[mid][0], m.mesh_scale[mid][1]) if mid >= 0 else (0.047, 0.03)
        self.reset()

    # ------------------------------------------------------------ stato
    def reset(self):
        d = self.d
        mujoco.mj_resetData(self.m, d)
        self.set(IN_PIEDI)
        d.qpos[0:3] = [0, 0, 0.17]
        d.qpos[3:7] = [1, 0, 0, 0]
        for k in self.mocap.values():
            self.d.mocap_pos[k] = [0, 0, -1]
        mujoco.mj_forward(self.m, d)

    def set(self, angoli):
        for n, deg in angoli.items():
            if n in self.qadr:
                lo, hi = self.rng[n]
                self.d.qpos[self.qadr[n]] = math.radians(min(max(deg, lo), hi))

    def get(self, n):
        return math.degrees(self.d.qpos[self.qadr[n]])

    def angoli(self, nomi):
        return {n: self.get(n) for n in nomi}

    def forward(self):
        mujoco.mj_forward(self.m, self.d)

    def site_pos(self, nome):
        return self.d.site_xpos[self.site[nome]].copy()

    def site_mat(self, nome):
        return self.d.site_xmat[self.site[nome]].reshape(3, 3).copy()

    def com(self):
        return self.d.subtree_com[self.m.body("bacino").id].copy()

    # ------------------------------------------------------------ passivi (dita, coda)
    def passivi(self, t, coda_onda=0.0):
        d = self.d
        for s in LATI:
            g = self.get(f"pinza_{s}")
            for k in range(3):
                d.qpos[self.qadr[f"dito{k}_{s}"]] = math.radians(0.5 * g - 8)
        base = self.get("coda")
        for i in range(2, 10):
            n = f"coda_seg{i}"
            if n in self.qadr:
                d.qpos[self.qadr[n]] = math.radians(0.18 * base * math.cos(0.5 * i) +
                                                   coda_onda * math.sin(2 * math.pi * 1.2 * t - 0.6 * i))

    # ------------------------------------------------------------ IK di tutto il corpo
    def ik(self, piedi, mani=None, bacino=None, com_xy=None, bacino_z=None, bacino_rpy=(0, 0, 0),
           liberi_braccia=(), iters=30, lam=1e-3, bacino_w=(3.0, 3.0, 3.0)):
        """piedi: {lato: (x, y, z, yaw)} posizione della pianta e imbardata; None = piede libero.
        mani: {lato: (x, y, z)} punto della presa. bacino: (x, y, z, roll, pitch, yaw) imposto,
        altrimenti il bacino e' libero e si usa com_xy (baricentro voluto) e bacino_z."""
        m, d = self.m, self.d
        mani = mani or {}
        dofs = []
        if bacino is None:
            dofs += list(range(6))
        else:
            d.qpos[0:3] = bacino[:3]
            d.qpos[3:7] = quat_rpy(*bacino[3:])
        for s, p in piedi.items():
            if p is not None:
                dofs += [self.vadr[f"{j}_{s}"] for j in GAMBA]
        for s in mani:
            dofs += [self.vadr[f"{j}_{s}"] for j in BRACCIO]
        dofs = np.array(sorted(set(dofs)))
        ref = {n: self.get(n) for n in IN_PIEDI}
        jacp, jacr = np.zeros((3, m.nv)), np.zeros((3, m.nv))
        res = {}
        for it in range(iters):
            mujoco.mj_kinematics(m, d)
            mujoco.mj_comPos(m, d)
            rows, errs = [], []
            for s, p in piedi.items():
                if p is None:
                    continue
                sid = self.site[f"pianta_{s}"]
                mujoco.mj_jacSite(m, d, jacp, jacr, sid)
                e = (np.array(p[:3]) - d.site_xpos[sid])
                rows.append(30 * jacp[:, dofs]); errs.append(30 * e)
                # pianta sempre piatta: le gambe non hanno il rollio di caviglia, un piede inclinato
                # poggerebbe su uno spigolo
                w = np.array(PESO_PIANTA)
                Rp = rotz(p[3])        # pesi nel riferimento del piede voluto
                rows.append(w[:, None] * (Rp.T @ jacr[:, dofs]))
                errs.append(w * (Rp.T @ rot_err(d.site_xmat[sid].reshape(3, 3), Rp)))
                res[f"piede_{s}"] = np.linalg.norm(e)
            for s, p in mani.items():
                sid = self.site[f"presa_{s}"]
                mujoco.mj_jacSite(m, d, jacp, jacr, sid)
                e = np.array(p) - d.site_xpos[sid]
                rows.append(20 * jacp[:, dofs]); errs.append(20 * e)
                res[f"mano_{s}"] = np.linalg.norm(e)
            if bacino is None:
                if com_xy is not None:
                    jc = np.zeros((3, m.nv))
                    mujoco.mj_jacSubtreeCom(m, d, jc, m.body("bacino").id)
                    e = np.array(com_xy) - d.subtree_com[m.body("bacino").id][:2]
                    rows.append(30 * jc[:2, dofs]); errs.append(30 * e)
                    res["baricentro"] = np.linalg.norm(e)
                # orientamento e quota del bacino (deboli)
                bid = m.body("bacino").id
                mujoco.mj_jacBody(m, d, jacp, jacr, bid)
                Rb = d.xmat[bid].reshape(3, 3)
                Rd = np.zeros(9)
                mujoco.mju_quat2Mat(Rd, quat_rpy(*bacino_rpy))
                # pesi nel riferimento del bacino voluto (rollio, beccheggio, imbardata): il rollio puo'
                # essere lasciato quasi libero, cosi' il peso si sposta di lato inclinando il bacino sull'anca
                wb = np.array(bacino_w)
                Rd = Rd.reshape(3, 3)
                rows.append(wb[:, None] * (Rd.T @ jacr[:, dofs]))
                errs.append(wb * (Rd.T @ rot_err(Rb, Rd)))
                if bacino_z is not None:
                    rows.append(10 * jacp[2:3, dofs]); errs.append(10 * np.array([bacino_z - d.xpos[bid][2]]))
            # postura di riferimento (molto debole) per i giunti risolti
            reg_rows, reg_err = [], []
            for n, deg in ref.items():
                v = self.vadr[n]
                if v in dofs:
                    r = np.zeros(len(dofs)); r[np.searchsorted(dofs, v)] = 0.03
                    reg_rows.append(r); reg_err.append(0.03 * math.radians(deg - self.get(n)))
            J = np.vstack(rows + ([np.array(reg_rows)] if reg_rows else []))
            e = np.concatenate(errs + ([np.array(reg_err)] if reg_err else []))
            dq = np.linalg.solve(J.T @ J + lam * np.eye(len(dofs)), J.T @ e)
            mx = np.abs(dq).max()
            if mx > 0.12:
                dq *= 0.12 / mx
            full = np.zeros(m.nv)
            full[dofs] = dq
            mujoco.mj_integratePos(m, d.qpos, full, 1.0)
            for n in list(ref) + [f"{j}_{s}" for s in LATI for j in GAMBA]:
                lo, hi = np.radians(self.rng[n])
                a = self.qadr[n]
                d.qpos[a] = min(max(d.qpos[a], lo), hi)
        mujoco.mj_forward(m, d)
        self.res = res
        return res

    def guarda(self, punto, peso=1.0):
        """Gira il collo perche' la camera guardi il punto (imbardata e beccheggio).
        peso < 1 mescola con gli angoli gia' impostati."""
        y0, p0 = self.get("collo_imbardata"), self.get("collo_beccheggio")
        self.forward()
        R = self.d.xmat[self.m.body("busto").id].reshape(3, 3)
        v = R.T @ (np.array(punto) - self.d.xpos[self.m.body("collo_pitch").id])
        yaw = math.degrees(math.atan2(v[1], v[0]))
        # la camera sta circa 8 cm sopra il perno del collo
        pitch = -math.degrees(math.atan2(v[2] - 0.08, math.hypot(v[0], v[1])))
        self.set({"collo_imbardata": peso * yaw + (1 - peso) * y0, "collo_beccheggio": peso * pitch + (1 - peso) * p0})
        self.forward()

    # ------------------------------------------------------------ equilibrio
    def appoggio(self, soglia=0.004):
        """Vertici (xy) del poligono d'appoggio: suole dei piedi a terra."""
        pts = []
        L, W = self.suola
        for s in LATI:
            p = self.site_pos(f"pianta_{s}")
            R = self.site_mat(f"pianta_{s}")
            for sx in (-1, 1):
                for sy in (-1, 1):
                    q = p + R @ np.array([sx * L, sy * W, 0]) + np.array([0.003 * R[0, 0], 0.003 * R[1, 0], 0])
                    if q[2] < soglia:          # solo gli spigoli della suola davvero a terra
                        pts.append(q[:2])
        return hull(pts) if pts else []


def hull(pts):
    pts = sorted(set((round(p[0], 6), round(p[1], 6)) for p in pts))
    if len(pts) < 3:
        return [np.array(p) for p in pts]

    def cross(o, a, b):
        return (a[0] - o[0]) * (b[1] - o[1]) - (a[1] - o[1]) * (b[0] - o[0])
    lower, upper = [], []
    for p in pts:
        while len(lower) >= 2 and cross(lower[-2], lower[-1], p) <= 0:
            lower.pop()
        lower.append(p)
    for p in reversed(pts):
        while len(upper) >= 2 and cross(upper[-2], upper[-1], p) <= 0:
            upper.pop()
        upper.append(p)
    return [np.array(p) for p in lower[:-1] + upper[:-1]]


def margine(punto, poli):
    """Distanza (m) del punto dal bordo del poligono: positiva dentro, negativa fuori."""
    if len(poli) < 3:
        return -1.0
    best = 1e9
    inside = True
    n = len(poli)
    for i in range(n):
        a, b = poli[i], poli[(i + 1) % n]
        e = b - a
        nrm = np.array([e[1], -e[0]]) / (np.linalg.norm(e) + 1e-12)   # normale verso l'esterno (antiorario)
        dist = np.dot(punto - a, nrm)
        if dist > 0:
            inside = False
        # distanza dal segmento
        tt = np.clip(np.dot(punto - a, e) / (np.dot(e, e) + 1e-12), 0, 1)
        best = min(best, np.linalg.norm(punto - (a + tt * e)))
    return best if inside else -best
