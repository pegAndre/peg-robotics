"""Ambiente di training (gymnasium) per la camminata della scimmietta v3.

- Fisica: MuJoCo su CPU, modello sim/scimmietta_v3.xml, passo 2 ms, controllo a 50 Hz.
- Azione: 10 giunti delle gambe (obiettivi di posizione attorno alla posa base).
  Busto, braccia, testa, coda e orecchie restano nella posa di riposo.
- Servo realistici: ogni servo delle gambe e' un motore DC con riduttore. La coppia
  e' clip(kp*errore, +/-stallo) - (stallo/w0)*velocita': in saturazione segue
  esattamente la retta coppia-velocita' del costruttore (STS3215: 2,94 N.m da
  fermo, zero a 4,7 rad/s). Il termine in velocita' e' la forza
  controelettromotrice, che MuJoCo integra come smorzamento implicito.
- Osservazioni (solo sensori disponibili sul robot vero): gravita' vista
  dall'IMU, giroscopio, angoli e velocita' dei giunti delle gambe, ultima
  azione, comando di velocita', fase del passo.
- Comandi: velocita' avanti da -0,15 a 0,6 m/s (Microduck arriva a 0,4),
  laterale +/-0,1, rotazione +/-0,8 rad/s, oppure fermo. Dove i servo non bastano
  la policy impara ad andare il piu' veloce possibile.
- servo='sts3215' (default), 'sts3250', 'misto' (STS3250 su anca beccheggio,
  ginocchio e caviglia, STS3215 su anca imbardata e rollio) o 'caviglie' (STS3250
  solo sulle caviglie) per confrontare i servo.
"""
import math
import os

import gymnasium as gym
import mujoco
import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
XML = os.path.join(HERE, "..", "scimmietta_v3.xml")

LEGS = [f"{j}_{s}" for s in ("sx", "dx") for j in ("anca_imbardata", "anca_rollio", "anca_beccheggio", "ginocchio", "caviglia")]
DEFAULT = {"anca_beccheggio": -15.0, "ginocchio": 30.0, "caviglia": -15.0}
REST = {"spalla_beccheggio_sx": -10, "spalla_beccheggio_dx": -10, "spalla_rollio_sx": 12, "spalla_rollio_dx": 12,
        "gomito_sx": 25, "gomito_dx": 25}
# Servo candidati per le gambe (dati costruttore):
#   STS3215 12 V: stallo 30 kg.cm, 0,222 s/60 gradi, 55 g
#   STS3250 12 V: stallo 50 kg.cm, 0,133 s/60 gradi, 74,5 g
SERVI = {
    "sts3215": dict(stall=30 * 0.0981, w0=math.radians(60) / 0.222, massa=0.055),
    "sts3250": dict(stall=50 * 0.0981, w0=math.radians(60) / 0.133, massa=0.0745),
}
# servo di ogni giunto della gamba (ordine di LEGS per un lato)
CONFIG = {
    "sts3215": ["sts3215"] * 5,
    "sts3250": ["sts3250"] * 5,
    "misto": ["sts3215", "sts3215", "sts3250", "sts3250", "sts3250"],
    "caviglie": ["sts3215", "sts3215", "sts3215", "sts3215", "sts3250"],
}
# corpo che porta il servo di ciascun giunto (anca imbardata/rollio vicino al bacino,
# anca beccheggio e ginocchio nella coscia, caviglia nello stinco)
CORPO_SERVO = ["anca_yaw", "anca_roll", "coscia", "coscia", "stinco"]
DT_CTRL = 0.02
SIM_DT = 0.004          # s: passo di fisica (5 sottopassi per passo di controllo)
GAIT_PERIOD = 0.5          # s: ciclo completo (due passi) del clock di fase
ACTION_SCALE = 0.4         # rad
VX_MIN, VX_MAX, VY_MAX, WZ_MAX = -0.15, 0.60, 0.10, 0.8   # Microduck: fino a 0,4 m/s avanti


def modello(servo="sts3215", ridotto=True):
    """Carica il modello. ridotto=True blocca busto, braccia, testa, coda e orecchie
    nella posa di riposo (stessa massa e inerzia): 16 gradi di liberta' invece di 33,
    fisica circa due volte piu' veloce. La valutazione finale usa il modello completo."""
    s = mujoco.MjSpec.from_file(XML)
    if ridotto:
        for a in list(s.actuators):
            if a.target not in LEGS:
                s.delete(a)
        for j in list(s.joints):
            if j.type == mujoco.mjtJoint.mjJNT_FREE or j.name in LEGS:
                continue
            th = math.radians(REST.get(j.name, 0.0))
            if th:   # ruota il corpo attorno all'asse del giunto, come se il giunto fosse a th
                b = j.parent
                ax = np.array(j.axis, float) / np.linalg.norm(j.axis)
                qr, R, R0 = np.zeros(4), np.zeros(9), np.zeros(9)
                mujoco.mju_axisAngle2Quat(qr, ax, th)
                mujoco.mju_quat2Mat(R, qr)
                q0 = np.array(b.quat, float)
                mujoco.mju_quat2Mat(R0, q0)
                p = np.array(j.pos, float)
                b.pos = np.array(b.pos) + R0.reshape(3, 3) @ (p - R.reshape(3, 3) @ p)
                qn = np.zeros(4)
                mujoco.mju_mulQuat(qn, q0, qr)
                b.quat = qn
            s.delete(j)
    m = s.compile()
    # il modello e' fatto con STS3215: aggiunge la massa in piu' dei servo diversi
    for side in ("sx", "dx"):
        for b, sv in zip(CORPO_SERVO, CONFIG[servo]):
            extra = SERVI[sv]["massa"] - SERVI["sts3215"]["massa"]
            if extra:
                m.body_mass[mujoco.mj_name2id(m, mujoco.mjtObj.mjOBJ_BODY, f"{b}_{side}")] += extra
    return m


class CamminaEnv(gym.Env):
    metadata = {"render_modes": ["rgb_array"], "render_fps": 50}

    def __init__(self, randomize=True, seed=None, render_mode=None, episode_s=20.0, fixed_command=None, servo="sts3215",
                 ridotto=True, sim_dt=None, k_coppie=0.02, k_liscia=0.02):
        cfg = CONFIG[servo] * 2   # sx e dx
        self.stall = np.array([SERVI[s]["stall"] for s in cfg])
        self.w0 = np.array([SERVI[s]["w0"] for s in cfg])
        self.m = modello(servo, ridotto)
        self.k_coppie, self.k_liscia = k_coppie, k_liscia   # pesi delle penalita' su coppia e scatti
        self.d = mujoco.MjData(self.m)
        mujoco.mj_setConst(self.m, self.d)
        self.m.opt.timestep = sim_dt or SIM_DT
        self.n_sub = int(round(DT_CTRL / self.m.opt.timestep))
        self.randomize = randomize
        self.render_mode = render_mode
        self.max_steps = int(episode_s / DT_CTRL)
        self.fixed_command = fixed_command
        self.rng = np.random.default_rng(seed)
        jid = lambda n: mujoco.mj_name2id(self.m, mujoco.mjtObj.mjOBJ_JOINT, n)
        aid = lambda n: mujoco.mj_name2id(self.m, mujoco.mjtObj.mjOBJ_ACTUATOR, n)
        self.leg_q = np.array([self.m.jnt_qposadr[jid(n)] for n in LEGS])
        self.leg_v = np.array([self.m.jnt_dofadr[jid(n)] for n in LEGS])
        self.leg_a = np.array([aid(n) for n in LEGS])
        self.default = np.array([math.radians(DEFAULT.get(n.rsplit("_", 1)[0], 0.0)) for n in LEGS])
        self.lo = np.array([self.m.jnt_range[jid(n)][0] for n in LEGS])
        self.hi = np.array([self.m.jnt_range[jid(n)][1] for n in LEGS])
        self.rest_ctrl = np.zeros(self.m.nu)
        for n, deg in REST.items():
            if aid(n) >= 0:
                self.rest_ctrl[aid(n)] = math.radians(deg)
        self.rest_ctrl[self.leg_a] = self.default
        self.feet = [mujoco.mj_name2id(self.m, mujoco.mjtObj.mjOBJ_GEOM, f"piede_{s}") for s in ("sx", "dx")]
        self.feet_site = [mujoco.mj_name2id(self.m, mujoco.mjtObj.mjOBJ_SITE, f"pianta_{s}") for s in ("sx", "dx")]
        self.floor = mujoco.mj_name2id(self.m, mujoco.mjtObj.mjOBJ_GEOM, "pavimento")
        self.torso = mujoco.mj_name2id(self.m, mujoco.mjtObj.mjOBJ_BODY, "busto")
        self.base_mass = self.m.body_mass.copy()
        self.base_kp = self.m.actuator_gainprm[:, 0].copy()
        self.base_bias = self.m.actuator_biasprm.copy()
        self.base_friction = self.m.geom_friction.copy()
        # motore DC: saturazione a +/-stallo e forza controelettromotrice stallo/w0 come smorzamento
        self.m.actuator_forcerange[self.leg_a, 0] = -self.stall
        self.m.actuator_forcerange[self.leg_a, 1] = self.stall
        self.bemf = self.stall / self.w0
        self.m.dof_damping[self.leg_v] = self.bemf
        self.base_damping = self.m.dof_damping.copy()
        self.base_forcerange = self.m.actuator_forcerange.copy()
        obs_dim = 3 + 3 + 10 + 10 + 10 + 3 + 2
        self.observation_space = gym.spaces.Box(-np.inf, np.inf, (obs_dim,), np.float32)
        self.action_space = gym.spaces.Box(-1.0, 1.0, (10,), np.float32)
        self._renderer = None

    # ------------------------------------------------------------------ utilita'
    def _gravity_body(self):
        R = self.d.xmat[1].reshape(3, 3)
        return R.T @ np.array([0.0, 0.0, -1.0])

    def _gyro(self):
        return self.d.qvel[3:6].copy()  # velocita' angolare del bacino nel suo sistema

    def _base_lin_vel_body(self):
        R = self.d.xmat[1].reshape(3, 3)
        return R.T @ self.d.qvel[0:3]

    def _foot_contacts(self):
        c = [False, False]
        for i in range(self.d.ncon):
            g1, g2 = self.d.contact[i].geom1, self.d.contact[i].geom2
            for k, f in enumerate(self.feet):
                if (g1 == f and g2 == self.floor) or (g2 == f and g1 == self.floor):
                    c[k] = True
        return c

    def _sample_command(self):
        if self.fixed_command is not None:
            return np.array(self.fixed_command, dtype=np.float64)
        if self.rng.random() < 0.15:
            return np.zeros(3)
        return np.array([self.rng.uniform(VX_MIN, VX_MAX), self.rng.uniform(-VY_MAX, VY_MAX) * (self.rng.random() < 0.5),
                         self.rng.uniform(-WZ_MAX, WZ_MAX) * (self.rng.random() < 0.5)])

    def _obs(self):
        ph = 2 * math.pi * self.phase
        return np.concatenate([
            self._gravity_body(), self._gyro() * 0.25,
            self.d.qpos[self.leg_q] - self.default, self.d.qvel[self.leg_v] * 0.05,
            self.last_action, self.cmd / np.array([VX_MAX, VY_MAX, WZ_MAX]),
            [math.sin(ph), math.cos(ph)],
        ]).astype(np.float32)

    # ------------------------------------------------------------------ API gym
    def reset(self, seed=None, options=None):
        if seed is not None:
            self.rng = np.random.default_rng(seed)
        m, d = self.m, self.d
        if self.randomize:
            m.body_mass[:] = self.base_mass * self.rng.uniform(0.9, 1.1, size=self.base_mass.shape)
            m.body_mass[self.torso] += self.rng.uniform(-0.05, 0.15)
            kp = self.base_kp * self.rng.uniform(0.85, 1.15)
            m.actuator_gainprm[:, 0] = kp
            m.actuator_biasprm[:, 1] = -kp
            m.geom_friction[:] = self.base_friction
            m.geom_friction[self.feet, 0] = self.rng.uniform(0.6, 1.2)
            # tensione della batteria: la coppia di stallo e la velocita' a vuoto scalano insieme
            v = self.rng.uniform(0.85, 1.05)
            m.actuator_forcerange[self.leg_a] = self.base_forcerange[self.leg_a] * v
            m.dof_damping[self.leg_v] = self.bemf * self.rng.uniform(0.9, 1.1)
            self.latency = int(self.rng.integers(0, 2))
        else:
            self.latency = 0
        mujoco.mj_resetData(m, d)
        d.qpos[self.leg_q] = self.default
        for n, deg in REST.items():
            j = mujoco.mj_name2id(m, mujoco.mjtObj.mjOBJ_JOINT, n)
            if j >= 0:
                d.qpos[m.jnt_qposadr[j]] = math.radians(deg)
        mujoco.mj_forward(m, d)
        zmin = min(d.site_xpos[s][2] for s in self.feet_site)
        d.qpos[2] -= zmin - 0.001
        if self.randomize:
            d.qpos[self.leg_q] += self.rng.normal(0, 0.03, 10)
        d.ctrl[:] = self.rest_ctrl
        mujoco.mj_forward(m, d)
        self.z0 = d.qpos[2]
        self.cmd = self._sample_command()
        self.phase = self.rng.random() if self.randomize else 0.0
        self.last_action = np.zeros(10)
        self.prev_action = np.zeros(10)
        self.steps = 0
        self.next_push = self.rng.uniform(2, 5)
        self.air_time = np.zeros(2)
        return self._obs(), {}

    def step(self, action):
        m, d = self.m, self.d
        action = np.clip(np.asarray(action, dtype=np.float64), -1, 1)
        applied = self.prev_action if self.latency else action
        target = np.clip(self.default + ACTION_SCALE * applied, self.lo, self.hi)
        d.ctrl[self.leg_a] = target
        mujoco.mj_step(m, d, nstep=self.n_sub)
        qd = d.qvel[self.leg_v]
        tq = d.actuator_force[self.leg_a] - m.dof_damping[self.leg_v] * qd   # coppia netta all'uscita del servo
        tau_sq = float(np.sum(tq ** 2))
        self.last_torque = tq
        self.prev_action = action
        self.steps += 1
        self.phase = (self.phase + DT_CTRL / GAIT_PERIOD) % 1.0
        if self.randomize and self.steps * DT_CTRL >= self.next_push:
            d.xfrc_applied[1, :2] = self.rng.normal(0, 1.5, 2)  # spinta di 1 passo di controllo
            self.next_push += self.rng.uniform(3, 6)
        else:
            d.xfrc_applied[1, :2] = 0

        # ---------------- ricompense
        g = self._gravity_body()
        v = self._base_lin_vel_body()
        wz = self.d.qvel[5]
        contacts = self._foot_contacts()
        moving = np.linalg.norm(self.cmd) > 1e-3
        r = {}
        r["vel_xy"] = 2.0 * math.exp(-float(np.sum((v[:2] - self.cmd[:2]) ** 2)) / 0.05)
        r["vel_yaw"] = 0.75 * math.exp(-(wz - self.cmd[2]) ** 2 / 0.15)
        r["dritto"] = 0.5 * math.exp(-float(g[0] ** 2 + g[1] ** 2) / 0.08)
        r["altezza"] = 0.3 * math.exp(-(d.qpos[2] - self.z0) ** 2 / 0.015 ** 2)
        # appoggi secondo la fase: sx a terra nella prima meta', dx nella seconda
        if moving:
            want = [self.phase < 0.5, self.phase >= 0.5]
            r["fase"] = 0.4 * sum(1.0 if contacts[k] == want[k] else -0.5 for k in range(2))
            sw = 1 if self.phase < 0.5 else 0
            zf = d.site_xpos[self.feet_site[sw]][2]
            h = 0.025 * math.sin(math.pi * (self.phase % 0.5) / 0.5)   # altezza desiderata del piede in volo
            r["alzata"] = 0.5 * math.exp(-(zf - h) ** 2 / 0.01 ** 2)
        else:
            r["fase"] = 0.4 * (contacts[0] + contacts[1])
            r["alzata"] = 0.0
        slip = 0.0
        for k in range(2):
            if contacts[k]:
                vel = np.zeros(6)
                mujoco.mj_objectVelocity(m, d, mujoco.mjtObj.mjOBJ_SITE, self.feet_site[k], vel, 0)
                slip += float(np.sum(vel[3:5] ** 2))
        r["scivolo"] = -2.0 * slip
        r["azione_liscia"] = -self.k_liscia * float(np.sum((action - self.last_action) ** 2))
        r["coppie"] = -self.k_coppie * tau_sq
        r["vel_giunti"] = -1e-3 * float(np.sum(d.qvel[self.leg_v] ** 2))
        r["vz"] = -2.0 * float(d.qvel[2] ** 2)
        r["rollio_beccheggio"] = -0.02 * float(np.sum(d.qvel[3:5] ** 2))
        self.last_action = action

        fallen = d.qpos[2] < 0.10 or g[2] > -0.7  # inclinazione oltre circa 45 gradi
        reward = sum(r.values()) * DT_CTRL * 50 / 50  # scala per passo
        if fallen:
            reward -= 10.0
        truncated = self.steps >= self.max_steps
        if self.fixed_command is None and self.steps % 250 == 0:
            self.cmd = self._sample_command()
        info = {"r": r, "caduto": fallen}
        return self._obs(), float(reward), bool(fallen), bool(truncated), info

    def render(self):
        if self._renderer is None:
            os.environ.setdefault("MUJOCO_GL", "egl")
            self._renderer = mujoco.Renderer(self.m, 360, 480)
        cam = mujoco.MjvCamera()
        cam.lookat[:] = self.d.qpos[:3] + np.array([0, 0, 0.05])
        cam.distance, cam.azimuth, cam.elevation = 0.9, 135, -12
        self._renderer.update_scene(self.d, camera=cam)
        return self._renderer.render()


if __name__ == "__main__":
    import time
    env = CamminaEnv(seed=0)
    obs, _ = env.reset()
    t = time.time()
    n, falls = 2000, 0
    for i in range(n):
        obs, r, term, trunc, info = env.step(env.action_space.sample() * 0.2)
        if term or trunc:
            falls += term
            env.reset()
    dt = time.time() - t
    print(f"{n/dt:.0f} passi di controllo/s su un core, cadute con azioni casuali: {falls}")
