"""Allena la camminata con PPO (Stable-Baselines3) su CPU, gratis.

Uso:
    python sim/rl/train.py --nome sts3215 --servo sts3215 --passi 20_000_000 --env 32 --processi 4
I checkpoint vanno in sim/rl/runs/<nome>/ (policy + normalizzazione osservazioni).
Ogni processo simula piu' ambienti (vec_batch.py): su 4 core sono circa 3 volte
piu' passi al secondo del SubprocVecEnv standard.
"""
import argparse
import functools
import os
import sys
import time

import torch
from stable_baselines3 import PPO
from stable_baselines3.common.callbacks import BaseCallback, CheckpointCallback
from stable_baselines3.common.vec_env import VecMonitor, VecNormalize

sys.path.insert(0, os.path.dirname(__file__))
from env_cammina import CamminaEnv  # noqa: E402
from vec_batch import BatchedSubprocVecEnv  # noqa: E402


class Thread(BaseCallback):
    """1 thread torch mentre i processi simulano (altrimenti i thread in attesa attiva
    rubano i core alla fisica), tutti i thread durante l'aggiornamento PPO."""
    def __init__(self, n):
        super().__init__()
        self.n = n

    def _on_rollout_start(self):
        torch.set_num_threads(1)

    def _on_rollout_end(self):
        torch.set_num_threads(self.n)

    def _on_step(self):
        return True


class Log(BaseCallback):
    def __init__(self, path):
        super().__init__()
        self.path = path
        self.t0 = time.time()

    def _on_rollout_end(self):
        ep = [e["r"] for e in self.model.ep_info_buffer]
        ln = [e["l"] for e in self.model.ep_info_buffer]
        if ep:
            with open(self.path, "a") as f:
                f.write(f"{self.num_timesteps}\t{time.time()-self.t0:.0f}\t{sum(ep)/len(ep):.2f}\t{sum(ln)/len(ln):.0f}\n")

    def _on_step(self):
        return True


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--nome", default="sts3215")
    ap.add_argument("--servo", default="sts3215")
    ap.add_argument("--passi", type=float, default=20e6)
    ap.add_argument("--env", type=int, default=64)
    ap.add_argument("--processi", type=int, default=4)
    ap.add_argument("--n_steps", type=int, default=128)
    ap.add_argument("--riprendi", default=None)
    ap.add_argument("--k_coppie", type=float, default=0.02, help="peso della penalita' sulle coppie")
    ap.add_argument("--k_liscia", type=float, default=0.02, help="peso della penalita' sugli scatti dell'azione")
    ap.add_argument("--thread", type=int, default=4, help="thread torch per l aggiornamento PPO")
    a = ap.parse_args()
    torch.set_num_threads(1)
    out = os.path.join(os.path.dirname(__file__), "runs", a.nome)
    os.makedirs(out, exist_ok=True)
    venv = BatchedSubprocVecEnv([functools.partial(CamminaEnv, seed=1000 + i, servo=a.servo, k_coppie=a.k_coppie, k_liscia=a.k_liscia) for i in range(a.env)],
                                a.processi)
    venv = VecMonitor(venv)
    if a.riprendi:
        venv = VecNormalize.load(os.path.join(a.riprendi, "vecnormalize.pkl"), venv)
        model = PPO.load(os.path.join(a.riprendi, "policy.zip"), env=venv, device="cpu")
    else:
        venv = VecNormalize(venv, norm_obs=True, norm_reward=True, clip_obs=10.0, gamma=0.99)
        model = PPO("MlpPolicy", venv, device="cpu", n_steps=a.n_steps, batch_size=2048, n_epochs=5,
                    learning_rate=3e-4, gamma=0.99, gae_lambda=0.95, clip_range=0.2, ent_coef=0.003,
                    vf_coef=0.5, max_grad_norm=1.0, target_kl=0.03,
                    policy_kwargs=dict(net_arch=dict(pi=[256, 256, 128], vf=[256, 256, 128]),
                                       activation_fn=torch.nn.ELU, log_std_init=-1.0),
                    verbose=0, seed=0)

    class Save(CheckpointCallback):
        def _on_step(self):
            if self.n_calls % self.save_freq == 0:
                self.model.save(os.path.join(out, "policy.zip"))
                self.model.get_env().save(os.path.join(out, "vecnormalize.pkl"))
            return True

    model.learn(total_timesteps=int(a.passi), callback=[Thread(a.thread), Log(os.path.join(out, "log.tsv")), Save(save_freq=max(1, 500_000 // a.env), save_path=out)],
                reset_num_timesteps=a.riprendi is None)
    model.save(os.path.join(out, "policy.zip"))
    venv.save(os.path.join(out, "vecnormalize.pkl"))
    print("fatto", out)
