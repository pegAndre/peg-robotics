"""VecEnv a processi con piu' ambienti per processo.

SubprocVecEnv di Stable-Baselines3 usa un processo per ambiente e una
comunicazione per passo: con un passo di simulazione di meno di 1 ms la
comunicazione costa piu' della fisica. Qui ogni processo gestisce K ambienti e
risponde con un solo messaggio per passo.
"""
import multiprocessing as mp

import numpy as np
from stable_baselines3.common.vec_env.base_vec_env import VecEnv


def _worker(remote, parent, fns):
    parent.close()
    envs = [f() for f in fns]
    while True:
        cmd, data = remote.recv()
        if cmd == "step":
            obs, rew, done, infos = [], [], [], []
            for e, a in zip(envs, data):
                o, r, term, trunc, info = e.step(a)
                d = term or trunc
                if d:
                    info["terminal_observation"] = o
                    info["TimeLimit.truncated"] = trunc and not term
                    o, _ = e.reset()
                obs.append(o); rew.append(r); done.append(d); infos.append(info)
            remote.send((np.stack(obs), np.array(rew, dtype=np.float32), np.array(done), infos))
        elif cmd == "reset":
            remote.send(np.stack([e.reset()[0] for e in envs]))
        elif cmd == "attr":
            remote.send([getattr(e, data) for e in envs])
        elif cmd == "close":
            remote.close()
            break


class BatchedSubprocVecEnv(VecEnv):
    def __init__(self, env_fns, n_workers):
        self.n = len(env_fns)
        chunks = np.array_split(np.arange(self.n), n_workers)
        self.chunks = [c for c in chunks if len(c)]
        ctx = mp.get_context("forkserver")
        self.remotes, self.procs = [], []
        for c in self.chunks:
            r, w = ctx.Pipe()
            p = ctx.Process(target=_worker, args=(w, r, [env_fns[i] for i in c]), daemon=True)
            p.start()
            w.close()
            self.remotes.append(r)
            self.procs.append(p)
        self.remotes[0].send(("attr", "observation_space"))
        obs_space = self.remotes[0].recv()[0]
        self.remotes[0].send(("attr", "action_space"))
        act_space = self.remotes[0].recv()[0]
        super().__init__(self.n, obs_space, act_space)

    def reset(self):
        for r in self.remotes:
            r.send(("reset", None))
        return np.concatenate([r.recv() for r in self.remotes])

    def step_async(self, actions):
        for r, c in zip(self.remotes, self.chunks):
            r.send(("step", actions[c]))

    def step_wait(self):
        res = [r.recv() for r in self.remotes]
        obs = np.concatenate([x[0] for x in res])
        rew = np.concatenate([x[1] for x in res])
        done = np.concatenate([x[2] for x in res])
        infos = [i for x in res for i in x[3]]
        return obs, rew, done, infos

    def close(self):
        for r in self.remotes:
            try:
                r.send(("close", None))
            except Exception:
                pass
        for p in self.procs:
            p.join(timeout=2)

    def get_attr(self, attr_name, indices=None):
        out = []
        for r in self.remotes:
            r.send(("attr", attr_name))
            out += r.recv()
        return out if indices is None else [out[i] for i in self._get_indices(indices)]

    def set_attr(self, attr_name, value, indices=None):
        raise NotImplementedError

    def env_method(self, method_name, *args, indices=None, **kwargs):
        raise NotImplementedError

    def env_is_wrapped(self, wrapper_class, indices=None):
        return [False] * self.n

    def seed(self, seed=None):
        return [None] * self.n
