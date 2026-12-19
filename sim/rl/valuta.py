"""Valuta una policy di camminata sul modello COMPLETO (33 gradi di liberta', busto
e braccia tenuti dai loro servo), con passo di fisica 2 ms invece dei 4 ms
dell'allenamento: se cammina anche qui, la policy non sfrutta difetti del modello
semplificato.

Uso:
    python sim/rl/valuta.py runs/sts3215 --servo sts3215 [--video]

Scrive runs/<nome>/valutazione.md (velocita' raggiunta per ogni comando, cadute,
coppie e velocita' dei servo) e, con --video, runs/<nome>/camminata.mp4.
"""
import argparse
import math
import os
import pickle
import sys

import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from env_cammina import CONFIG, LEGS, CamminaEnv  # noqa: E402

COMANDI = [0.0, 0.1, 0.2, 0.3, 0.4, 0.5, 0.6]


class Policy:
    def __init__(self, run):
        from stable_baselines3 import PPO
        self.model = PPO.load(os.path.join(run, "policy.zip"), device="cpu")
        with open(os.path.join(run, "vecnormalize.pkl"), "rb") as f:
            self.vn = pickle.load(f)

    def __call__(self, obs):
        o = self.vn.normalize_obs(obs[None].astype(np.float32))
        return self.model.predict(o, deterministic=True)[0][0]


def episodio(pol, env, secondi, comando=None, video=None):
    """Esegue un episodio. comando: funzione t -> [vx, vy, wz]. Ritorna le misure."""
    obs, _ = env.reset()
    n = int(secondi / 0.02)
    vx, wz, tq, qd, sat = [], [], [], [], []
    caduto = False
    for k in range(n):
        if comando is not None:
            env.cmd = np.array(comando(k * 0.02), dtype=np.float64)
            obs = env._obs()
        obs, _, term, _, _ = env.step(pol(obs))
        R = env.d.xmat[1].reshape(3, 3)
        vx.append((R.T @ env.d.qvel[0:3])[0])
        wz.append(env.d.qvel[5])
        tq.append(np.abs(env.last_torque))
        qd.append(np.abs(env.d.qvel[env.leg_v]))
        lim = env.m.actuator_forcerange[env.leg_a, 1]
        sat.append(np.abs(env.d.actuator_force[env.leg_a]) >= 0.98 * lim)
        if video is not None and k % 2 == 0:
            env.m.light_pos[:, :2] = env.luci0[:, :2] + env.d.qpos[:2]
            video.append((env.render(), env.cmd[0], np.mean(vx[-10:])))
        if term:
            caduto = True
            break
    return dict(vx=np.array(vx), wz=np.array(wz), tq=np.array(tq), qd=np.array(qd), sat=np.array(sat),
                caduto=caduto, durata=len(vx) * 0.02)


def scrivi_video(frames, path):
    import imageio
    from PIL import Image, ImageDraw
    out = []
    for img, cmd, v in frames:
        im = Image.fromarray(img)
        dr = ImageDraw.Draw(im)
        dr.rectangle([0, 0, 300, 44], fill=(0, 0, 0))
        dr.text((8, 6), f"comando: {cmd:.2f} m/s", fill=(255, 255, 255))
        dr.text((8, 24), f"velocita' reale: {v:.2f} m/s", fill=(255, 230, 120))
        out.append(np.asarray(im))
    imageio.mimsave(path, out, fps=25, macro_block_size=8)


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("run")
    ap.add_argument("--servo", default="sts3215")
    ap.add_argument("--video", action="store_true")
    ap.add_argument("--prove", type=int, default=3, help="episodi con disturbi per comando")
    a = ap.parse_args()
    pol = Policy(a.run)
    righe = []
    picchi_tq = np.zeros(10)
    picchi_qd = np.zeros(10)
    rms = np.zeros(10)
    vmax = 0.0
    for c in COMANDI:
        # nominale: modello completo, 2 ms, senza disturbi
        env = CamminaEnv(randomize=False, ridotto=False, sim_dt=0.002, servo=a.servo, fixed_command=[c, 0, 0])
        r = episodio(pol, env, 10.0)
        v = float(np.mean(r["vx"][150:])) if not r["caduto"] else float("nan")
        # con disturbi: masse, attrito, kp, tensione, ritardo e spinte casuali
        cad = 0
        vs = []
        for s in range(a.prove):
            env_r = CamminaEnv(randomize=True, ridotto=False, sim_dt=0.002, servo=a.servo, fixed_command=[c, 0, 0], seed=100 + s)
            rr = episodio(pol, env_r, 10.0)
            cad += rr["caduto"]
            if not rr["caduto"]:
                vs.append(float(np.mean(rr["vx"][150:])))
        if not r["caduto"]:
            picchi_tq = np.maximum(picchi_tq, np.percentile(r["tq"], 99, axis=0))
            picchi_qd = np.maximum(picchi_qd, np.percentile(r["qd"], 99, axis=0))
            if cad == 0:
                vmax = max(vmax, v)
        righe.append((c, v, float(np.mean(r["wz"][150:])) if not r["caduto"] else float("nan"),
                      r["caduto"], cad, float(np.mean(vs)) if vs else float("nan"),
                      float(r["sat"].mean() * 100), float(np.percentile(r["tq"], 99, axis=0).max()),
                      float(np.sqrt(np.mean(r["tq"] ** 2, axis=0)).max())))
        if not r["caduto"]:
            rms = np.maximum(rms, np.sqrt(np.mean(r["tq"] ** 2, axis=0)))
        print(f"cmd {c:.1f}: v {v:.3f} m/s  caduto {r['caduto']}  cadute con disturbi {cad}/{a.prove}  "
              f"saturazione {r['sat'].mean()*100:.0f}%", flush=True)

    env = CamminaEnv(randomize=False, ridotto=False, servo=a.servo)
    nome = os.path.basename(os.path.normpath(a.run))
    md = [f"# Valutazione camminata: {nome} (servo gambe {a.servo.upper()})", "",
          "Modello completo (33 gradi di liberta'), fisica a 2 ms, policy deterministica.",
          "Servo per giunto (sx e dx): " + ", ".join(f"{n.rsplit('_', 1)[0]} {s.upper()}" for n, s in zip(LEGS[:5], CONFIG[a.servo])) + ".",
          "STS3215: stallo 2,94 N.m, nominale 0,98 N.m, 4,7 rad/s a vuoto. STS3250: stallo 4,91 N.m, nominale 1,57 N.m, 7,9 rad/s a vuoto.", "",
          "| comando (m/s) | velocita' reale (m/s) | deriva in rotazione (rad/s) | caduto (nominale) | "
          f"cadute con disturbi (su {a.prove}) | velocita' con disturbi (m/s) | tempo in saturazione (%) | "
          "coppia di picco, 99 percentile (N.m) | coppia media RMS del giunto piu' caricato (N.m) |",
          "|---|---|---|---|---|---|---|---|---|"]
    for c, v, w, cd, cad, vd, sat, tmax, trms in righe:
        md.append(f"| {c:.1f} | {v:.3f} | {w:.2f} | {'si' if cd else 'no'} | {cad} | {vd:.3f} | {sat:.0f} | {tmax:.2f} | {trms:.2f} |")
    md += ["", f"**Velocita' massima stabile (nessuna caduta, anche con disturbi): {vmax:.2f} m/s**", "",
           "Picchi (99 percentile) per giunto, su tutti i comandi senza cadute:", "",
           "| giunto | coppia di picco (N.m) | % dello stallo | coppia RMS max (N.m) | velocita' (rad/s) | % della velocita' a vuoto |",
           "|---|---|---|---|---|---|"]
    for i, n in enumerate(LEGS):
        md.append(f"| {n} | {picchi_tq[i]:.2f} | {picchi_tq[i]/env.stall[i]*100:.0f} | {rms[i]:.2f} | {picchi_qd[i]:.1f} | {picchi_qd[i]/env.w0[i]*100:.0f} |")
    with open(os.path.join(a.run, "valutazione.md"), "w") as f:
        f.write("\n".join(md) + "\n")
    print("\n".join(md))

    if a.video:
        # comando a gradini: fermo, poi 0,2 / 0,4 / 0,6 m/s, poi una curva
        def cmd(t):
            if t < 2:
                return [0, 0, 0]
            if t < 6:
                return [0.2, 0, 0]
            if t < 10:
                return [0.4, 0, 0]
            if t < 14:
                return [0.6, 0, 0]
            return [0.2, 0, 0.6]
        env = CamminaEnv(randomize=False, ridotto=False, sim_dt=0.002, servo=a.servo, render_mode="rgb_array")
        # pavimento disegnato piu' grande (per la fisica e' gia' infinito) e luci che seguono il robot
        mat = env.m.geom_matid[env.floor]
        env.m.mat_texrepeat[mat] *= 50.0 / env.m.geom_size[env.floor, 0]
        env.m.geom_size[env.floor, :2] = 50.0
        env.luci0 = env.m.light_pos.copy()
        frames = []
        r = episodio(pol, env, 18.0, comando=cmd, video=frames)
        scrivi_video(frames, os.path.join(a.run, "camminata.mp4"))
        print("video", os.path.join(a.run, "camminata.mp4"), "caduto" if r["caduto"] else "")
