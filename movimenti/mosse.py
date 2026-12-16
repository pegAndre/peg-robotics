"""Libreria delle mosse della scimmietta e routine delle attivita' quotidiane.

Ogni mossa e' un'animazione a keyframe: per ogni istante dice dove stanno i piedi,
cosa fanno busto, braccia, collo, orecchie e coda, e lo stato "espressivo"
(visiera, LED, voce, sensori usati). La IK di tutto il corpo (cinematica.py)
calcola gli angoli di gambe e braccia e tiene il baricentro sopra i piedi.

Le mosse partono e finiscono nella posa "in piedi", cosi' si possono concatenare
nelle routine (Buongiorno, Giro di guardia, Dove ho lasciato, Riordino).
"""
import math

import numpy as np

from cinematica import IN_PIEDI, LATI, ease
from linguaggio import orecchie_giunti

PIEDE_X, PIEDE_Y = 0.006, 0.0383     # pianta del piede rispetto al bacino in piedi
Z = 0.169                             # altezza del bacino in piedi
COM_X = 0.004                         # baricentro voluto, appena davanti al centro dei piedi
MANO_RIPOSO = (0.072, 0.1195, 0.139)
TIENI = (0.09, -0.085, 0.22 - Z)        # mano destra che tiene un oggetto davanti al petto, rispetto al bacino  # punta della pinza sinistra in posa in piedi (la destra ha y opposta)
BRACCIA_RIPOSO = {k: v for k, v in IN_PIEDI.items() if k.startswith(("spalla", "gomito"))}


# ------------------------------------------------------------------ strumenti
class K:
    """Keyframe (tempo, valore) con interpolazione morbida; valore numero, tupla o dict."""

    def __init__(self, *keys):
        self.k = sorted(keys, key=lambda x: x[0])

    def __call__(self, t):
        k = self.k
        if t <= k[0][0]:
            return k[0][1]
        for (t0, v0), (t1, v1) in zip(k, k[1:]):
            if t <= t1:
                a = ease((t - t0) / (t1 - t0)) if t1 > t0 else 1.0
                return _mix(v0, v1, a)
        return k[-1][1]


def _mix(a, b, s):
    if isinstance(a, dict):
        return {n: a.get(n, b.get(n, 0)) * (1 - s) + b.get(n, a.get(n, 0)) * s for n in set(a) | set(b)}
    if isinstance(a, (tuple, list)):
        return tuple(x * (1 - s) + y * s for x, y in zip(a, b))
    return a * (1 - s) + b * s


def finestra(t, t0, t1, rampa=0.3):
    """1 dentro [t0, t1], con rampe morbide ai bordi."""
    return ease((t - t0) / rampa) * (1 - ease((t - t1 + rampa) / rampa))


def eventi(t, lista, default=None):
    """lista di (t_inizio, valore): restituisce l'ultimo valore iniziato."""
    v = default
    for t0, val in lista:
        if t >= t0:
            v = val
    return v


def com_da_zmp(ts, zmp, zc=0.215, g=9.81):
    """Traiettoria del baricentro che realizza lo ZMP voluto (pendolo inverso lineare, problema ai limiti):
    zmp = y - zc/g * y''. Risolta con differenze finite; agli estremi il baricentro sta sopra lo ZMP."""
    n = len(ts)
    dt = ts[1] - ts[0]
    a = zc / (g * dt * dt)
    A = np.zeros((n, n))
    i = np.arange(1, n - 1)
    A[i, i] = 1 + 2 * a
    A[i, i - 1] = -a
    A[i, i + 1] = -a
    A[0, 0] = A[-1, -1] = 1.0
    return np.linalg.solve(A, np.asarray(zmp, float))


class Origine:
    def __init__(self, x=0.0, y=0.0, yaw=0.0):
        self.x, self.y, self.yaw = x, y, yaw

    def w(self, x, y, z=0.0):
        c, s = math.cos(self.yaw), math.sin(self.yaw)
        return (self.x + c * x - s * y, self.y + s * x + c * y, z)

    def l(self, p):
        c, s = math.cos(self.yaw), math.sin(self.yaw)
        dx, dy = p[0] - self.x, p[1] - self.y
        return (c * dx + s * dy, -s * dx + c * dy, p[2])

    def dopo(self, dx, dy, dyaw):
        x, y, _ = self.w(dx, dy)
        return Origine(x, y, self.yaw + dyaw)


def stato(**kw):
    s = dict(espressione="neutro", sguardo=(0.0, 0.0), coda="ok", antenna="tenue", voce=None,
             chi=None, sensori=("IMU",), nota="", coda_onda=0.0)
    s.update(kw)
    return s


# ------------------------------------------------------------------ mossa base
class Mossa:
    nome = "mossa"
    titolo = "Mossa"
    descr = ""
    attivita = "Base"
    durata = 4.0
    fine = (0.0, 0.0, 0.0)
    camera = dict(az=150, el=-10, dist=1.0, alt=0.24)

    def __init__(self, **kw):
        for k, v in kw.items():
            setattr(self, k, v)
        self.props = getattr(self, "props", {})

    # posa in piedi con baricentro sopra i piedi; giunti: angoli di busto, braccia, testa...
    def in_piedi(self, c, o, giunti=None, mani=None, z=Z, com=(COM_X, 0.0), rpy=(0, 0, 0), piedi=None, iters=12,
                 bacino_w=(3.0, 3.0, 3.0)):
        g = dict(BRACCIA_RIPOSO)
        g.update({"vita_beccheggio": 0, "collo_imbardata": 0, "collo_beccheggio": 0, "collo_rollio": 0,
                  "polso_sx": 0, "polso_dx": 0, "pinza_sx": 10, "pinza_dx": 10, "coda": 0,
                  "orecchio_sx": 0, "orecchio_dx": 0})
        g.update(giunti or {})
        c.set(g)
        if piedi is None:
            piedi = {"sx": (PIEDE_X, PIEDE_Y, 0.0, 0.0), "dx": (PIEDE_X, -PIEDE_Y, 0.0, 0.0)}
        pw = {s: (*o.w(p[0], p[1], p[2])[:2], p[2], o.yaw + p[3]) for s, p in piedi.items()}
        mw = {s: o.w(*p) for s, p in (mani or {}).items()}
        cw = o.w(com[0], com[1])[:2]
        return c.ik(pw, mani=mw, com_xy=cw, bacino_z=z, bacino_rpy=(rpy[0], rpy[1], o.yaw + rpy[2]), iters=iters,
                    bacino_w=bacino_w)

    def posa(self, c, t, o):
        self.in_piedi(c, o)
        return stato()


# ------------------------------------------------------------------ mosse base
class Respiro(Mossa):
    nome, titolo, attivita = "respiro", "In attesa: respira e si guarda intorno", "Base"
    descr = "Fermo in piedi: piccolo respiro, sguardo che segue la stanza, orecchie e coda vive. E' la posa di riposo tra un compito e l'altro."
    durata = 6.0

    def posa(self, c, t, o):
        yaw = K((0, 0), (1.0, 28), (2.4, 28), (3.4, -24), (4.8, -24), (5.8, 0))(t)
        orc = K((0, (0, 0)), (1.9, (0, 0)), (2.1, (30, 0)), (2.5, (0, 0)), (4.2, (0, 0)), (4.4, (0, 30)), (4.8, (0, 0)))(t)
        g = {"collo_imbardata": yaw, "collo_beccheggio": 3 * math.sin(0.9 * t), "coda": 12 * math.sin(2 * math.pi * 0.35 * t),
             "spalla_beccheggio_sx": -10 + 2 * math.sin(2 * math.pi * 0.3 * t), "spalla_beccheggio_dx": -10 + 2 * math.sin(2 * math.pi * 0.3 * t + 1)}
        g.update(orecchie_giunti(*orc))
        self.in_piedi(c, o, g, z=Z - 0.003 * (0.5 + 0.5 * math.sin(2 * math.pi * 0.3 * t)))
        return stato(sguardo=(yaw / 60, 0), sensori=("Camera: persone", "Microfoni: parola di attivazione", "IMU"),
                     nota="Respiro e sguardo che segue la stanza", coda_onda=6)


# Le gambe hanno 5 giunti (anca x3, ginocchio, caviglia di beccheggio) come Open Duck: senza rollio di
# caviglia il piede resta piatto solo se la gamba sta nel suo piano verticale, quindi il peso si sposta
# di lato inclinando bacino e busto sull'anca (dondolio "a pinguino"), non traslando il bacino.
ZMP_LATO = 0.6         # ZMP voluto durante l'appoggio singolo: frazione della distanza del piede dal centro
ROLLIO_BACINO_W = 0.3  # peso (debole) del rollio del bacino nella IK: e' libero di dondolare
COMPENSA_TESTA = 0.5   # il collo compensa meta' del dondolio per tenere la camera piu' dritta


def passo_ik(c, piedi, mani, com_xy, zb, yaw, iters=10):
    """IK di un istante della camminata: piedi piatti, baricentro voluto, bacino libero di dondolare."""
    c.ik(piedi, mani=mani, com_xy=com_xy, bacino_z=zb, bacino_rpy=(0, 0, yaw),
         bacino_w=(ROLLIO_BACINO_W, 3.0, 3.0), iters=iters)
    w, x, y, z = c.d.qpos[3:7]
    rollio = math.degrees(math.atan2(2 * (w * x + y * z), 1 - 2 * (x * x + y * y)))
    c.set({"collo_rollio": c.get("collo_rollio") - COMPENSA_TESTA * rollio})
    c.ik(piedi, mani=mani, com_xy=com_xy, bacino_z=zb, bacino_rpy=(0, 0, yaw),
         bacino_w=(ROLLIO_BACINO_W, 3.0, 3.0), iters=4)
    return rollio


_PRESA = {}


def presa_tenuta(c, lato):
    """Angoli del braccio che tiene l'oggetto davanti al petto (TIENI), calcolati una volta da fermo.
    Camminando il braccio resta bloccato in questa posa e segue il dondolio del busto."""
    if lato not in _PRESA:
        q = c.d.qpos.copy()
        c.reset()
        y = TIENI[1] if lato == "dx" else -TIENI[1]
        Mossa().in_piedi(c, Origine(), {f"pinza_{lato}": 8}, mani={lato: (TIENI[0], y, Z + TIENI[2])}, iters=40)
        _PRESA[lato] = {f"{j}_{lato}": c.get(f"{j}_{lato}") for j in ("spalla_beccheggio", "spalla_rollio", "gomito", "polso")}
        _PRESA[lato][f"pinza_{lato}"] = 8
        c.d.qpos[:] = q
        c.forward()
    return _PRESA[lato]


class Cammina(Mossa):
    nome, titolo, attivita = "cammina", "Cammina", "Base"
    descr = ("Camminata lenta (circa 0,07 m/s) a piedi sempre piatti: senza rollio di caviglia il peso passa da un piede "
             "all'altro dondolando bacino e busto sull'anca; braccia vicine al corpo, collo che compensa meta' del "
             "dondolio e guarda il pavimento davanti.")
    passi = 10
    s = 0.04          # distanza tra un appoggio e il successivo (m)
    Ts = 0.60         # durata di un passo (s)
    alza = 0.010      # altezza del piede in volo (m)
    ds = 0.08         # frazione del passo in doppio appoggio, all'inizio e alla fine
    abbassa = 0.025   # bacino piu' basso che da fermo: ginocchia piegate, gamba mai tesa
    t0 = 0.6          # spostamento iniziale del peso
    camera = dict(az=130, el=-10, dist=1.05, alt=0.22)
    oggetto_in_mano = None
    espr = "neutro"
    led = "ok"

    def __init__(self, **kw):
        super().__init__(**kw)
        n = self.passi
        self.durata = self.t0 + n * self.Ts + 0.7
        # appoggi: alterna sx, dx; il primo e l'ultimo sono mezzi passi
        self.plan = []
        pos = {"sx": 0.0, "dx": 0.0}
        for k in range(n):
            lato = "sx" if k % 2 == 0 else "dx"
            altro = "dx" if lato == "sx" else "sx"
            dest = pos[altro] + self.s if k < n - 1 else pos[altro]
            ta = self.t0 + k * self.Ts
            self.plan.append((ta, ta + self.Ts, lato, pos[lato], dest))
            pos[lato] = dest
        self.fine = (pos["sx"], 0.0, 0.0)
        self.dist = pos["sx"]
        # ZMP voluto: al centro, poi sul piede d'appoggio durante ogni passo, di nuovo al centro alla fine
        ds = self.ds * self.Ts
        punti = [(0.0, (PIEDE_X, 0.0)), (self.t0 - 0.25, (PIEDE_X, 0.0))]
        for ta, tb, lato, x0, x1 in self.plan:
            altro = "dx" if lato == "sx" else "sx"
            xs = PIEDE_X + 0.004 + self._x_fermo(altro, ta)
            ys = (1 if altro == "sx" else -1) * PIEDE_Y * ZMP_LATO
            punti += [(ta + ds, (xs, ys)), (tb - ds, (xs, ys))]
        xf = PIEDE_X + pos["sx"]
        punti += [(self.plan[-1][1] + 0.05, (xf, 0.0)), (self.durata, (xf, 0.0))]
        self.ts = np.arange(0.0, self.durata + 1e-9, 1 / 120)
        px = np.interp(self.ts, [p[0] for p in punti], [p[1][0] for p in punti])
        py = np.interp(self.ts, [p[0] for p in punti], [p[1][1] for p in punti])
        self.cx, self.cy = com_da_zmp(self.ts, px), com_da_zmp(self.ts, py)

    def _x_fermo(self, lato, t):
        x = 0.0
        for ta, tb, l, x0, x1 in self.plan:
            if l == lato and tb <= t + 1e-9:
                x = x1
        return x

    def piede(self, lato, t):
        x, z = 0.0, 0.0
        for ta, tb, l, x0, x1 in self.plan:
            if l != lato:
                continue
            if t >= tb:
                x = x1
            elif t > ta:
                a = (t - ta) / (tb - ta)
                b = min(max((a - self.ds) / (1 - 2 * self.ds), 0), 1)
                x = x0 + (x1 - x0) * ease(b)
                z = self.alza * 0.5 * (1 - math.cos(2 * math.pi * b))   # stacco e appoggio dolci
                return x, z
            else:
                return x0 if x == 0.0 else x, 0.0
        return x, z

    def posa(self, c, t, o):
        piedi = {}
        for lato, sy in (("sx", 1), ("dx", -1)):
            x, z = self.piede(lato, t)
            piedi[lato] = (PIEDE_X + x, sy * PIEDE_Y, z, 0.0)
        u = (t - self.t0) / self.Ts
        sw = math.sin(math.pi * u) * finestra(t, self.t0, self.t0 + self.passi * self.Ts, 0.45)
        braccia = {"spalla_beccheggio_sx": -10 + 10 * sw, "spalla_beccheggio_dx": -10 - 10 * sw,
                   "spalla_rollio_sx": 10, "spalla_rollio_dx": 10}
        g = {**braccia, "collo_beccheggio": 12, "coda": -14 * sw, "collo_rollio": -2 * sw}
        giu = ease(t / 0.5) * (1 - ease((t - self.durata + 0.5) / 0.5))
        zb = Z - self.abbassa * giu + 0.002 * abs(sw)
        if self.oggetto_in_mano:
            g.update(presa_tenuta(c, self.oggetto_in_mano))
        base = {**BRACCIA_RIPOSO, "vita_beccheggio": 3, "polso_sx": 0, "polso_dx": 0, "pinza_sx": 10, "pinza_dx": 10,
                "orecchio_sx": 0, "orecchio_dx": 0, "collo_imbardata": 0, **g}
        c.set(base)
        pw = {s: (*o.w(p[0], p[1])[:2], p[2], o.yaw) for s, p in piedi.items()}
        # baricentro pianificato dallo ZMP; il bacino lo insegue dondolando (piedi sempre piatti)
        cw = o.w(float(np.interp(t, self.ts, self.cx)), float(np.interp(t, self.ts, self.cy)))
        passo_ik(c, pw, None, cw[:2], zb, o.yaw)
        return stato(espressione=self.espr, coda=self.led, sensori=("IMU", "ToF: ostacoli", "Camera: pavimento", "Contatti piedi"),
                     nota=f"{self.passi} passi da {self.s*100:.0f} cm, {self.s/self.Ts:.2f} m/s", oggetto_mano=self.oggetto_in_mano)


class Gira(Mossa):
    nome, titolo, attivita = "gira", "Gira sul posto di 90 gradi", "Base"
    descr = ("Rotazione sul posto a piccoli passi: le anche (imbardata) ruotano un piede alla volta di circa 18 gradi, "
             "con il peso portato sul piede d'appoggio dondolando il bacino.")
    angolo = 90.0
    passi = 5
    Ts = 0.6
    ds = 0.12
    alza = 0.010
    abbassa = 0.020
    t0 = 0.6
    camera = dict(az=150, el=-14, dist=0.95, alt=0.22)
    espr = "neutro"
    oggetto_in_mano = None

    def __init__(self, **kw):
        super().__init__(**kw)
        self.k_tot = self.passi + 1
        self.durata = self.t0 + self.k_tot * self.Ts + 0.7
        self.fine = (0.0, 0.0, math.radians(self.angolo))
        A = math.radians(self.angolo)
        self.primo, self.secondo = ("sx", "dx") if A > 0 else ("dx", "sx")
        self.plan = []
        cur = {"sx": 0.0, "dx": 0.0}
        for k in range(self.k_tot):
            lato = self.primo if k % 2 == 0 else self.secondo
            dest = A * min(1.0, (k + 1) / self.passi) if k < self.k_tot - 1 else A
            ta = self.t0 + k * self.Ts
            self.plan.append((ta, ta + self.Ts, lato, cur[lato], dest))
            cur[lato] = dest
        dsT = self.ds * self.Ts
        punti = [(0.0, 0.0), (self.t0 - 0.25, 0.0)]
        for ta, tb, lato, y0, y1 in self.plan:
            ys = (-1 if lato == "sx" else 1) * PIEDE_Y * ZMP_LATO
            punti += [(ta + dsT, ys), (tb - dsT, ys)]
        punti += [(self.plan[-1][1] + 0.05, 0.0), (self.durata, 0.0)]
        self.ts = np.arange(0.0, self.durata + 1e-9, 1 / 120)
        self.cy = com_da_zmp(self.ts, np.interp(self.ts, [p[0] for p in punti], [p[1] for p in punti]))

    def posa(self, c, t, o):
        A = math.radians(self.angolo)
        yaw, z = {"sx": 0.0, "dx": 0.0}, {"sx": 0.0, "dx": 0.0}
        for lato in LATI:
            for ta, tb, l, y0, y1 in self.plan:
                if l != lato:
                    continue
                if t >= tb:
                    yaw[lato] = y1
                elif t > ta:
                    b = min(max(((t - ta) / self.Ts - self.ds) / (1 - 2 * self.ds), 0), 1)
                    yaw[lato] = y0 + (y1 - y0) * ease(b)
                    z[lato] = self.alza * 0.5 * (1 - math.cos(2 * math.pi * b))
                    break
                else:
                    break
        piedi = {}
        for lato, sy in (("sx", 1), ("dx", -1)):
            cy, sy_ = math.cos(yaw[lato]), math.sin(yaw[lato])
            px, py = PIEDE_X * cy - sy * PIEDE_Y * sy_, PIEDE_X * sy_ + sy * PIEDE_Y * cy
            piedi[lato] = (*o.w(px, py)[:2], z[lato], o.yaw + yaw[lato])
        by = 1.2 * float(np.interp(t, self.ts, self.cy))
        pyaw = 0.5 * (yaw["sx"] + yaw["dx"])
        sw = by / 0.02
        avanti = ease(t / 0.6) * (1 - ease((t - (self.durata - 1.2)) / 0.9))
        zb = Z - self.abbassa * ease(t / 0.5) * (1 - ease((t - self.durata + 0.5) / 0.5))
        g = {"collo_imbardata": 0.6 * math.degrees(A - pyaw) * avanti, "coda": -12 * sw,
             "vita_beccheggio": 3, "collo_beccheggio": 6}
        if self.oggetto_in_mano:
            g.update(presa_tenuta(c, self.oggetto_in_mano))
        base = {**BRACCIA_RIPOSO, "polso_sx": 0, "polso_dx": 0, "pinza_sx": 10, "pinza_dx": 10, "orecchio_sx": 0, "orecchio_dx": 0,
                "collo_rollio": 0, **g}
        c.set(base)
        cw = Origine(o.x, o.y, o.yaw + pyaw).w(COM_X, by / 1.2)
        passo_ik(c, piedi, None, cw[:2], zb, o.yaw + pyaw)
        return stato(espressione=self.espr, sguardo=(0.3 * (1 if A > 0 else -1), 0), sensori=("IMU", "ToF: ostacoli", "Contatti piedi"),
                     nota=f"{self.k_tot} passi, {abs(self.angolo):.0f} gradi", oggetto_mano=self.oggetto_in_mano)


class Saluta(Mossa):
    nome, titolo, attivita = "saluta", "Saluta con la mano", "Buongiorno"
    descr = "Alza il braccio destro e saluta muovendo avambraccio e polso; testa inclinata, occhi felici, orecchie in avanti, coda che scodinzola."
    durata = 5.0
    frase = "Buongiorno Andrea!"
    camera = dict(az=165, el=-8, dist=0.9, alt=0.26)

    def posa(self, c, t, o):
        su = finestra(t, 0.3, 4.6, 1.3)
        w = math.sin(2 * math.pi * 1.4 * (t - 1.0)) * finestra(t, 1.0, 3.9, 0.4)
        g = {"spalla_beccheggio_dx": -10 - 140 * su, "spalla_rollio_dx": 12 + 18 * su + 10 * w, "gomito_dx": 25 + 30 * su,
             "polso_dx": 28 * w, "pinza_dx": 10 + 35 * su,
             "collo_rollio": 12 * su, "collo_beccheggio": -10 * su, "coda": 24 * math.sin(2 * math.pi * 1.8 * t) * su}
        g.update(orecchie_giunti(30 * su, 30 * su))
        self.in_piedi(c, o, g, z=Z - 0.004 * (0.5 + 0.5 * math.sin(2 * math.pi * 1.4 * t)) * su)
        return stato(espressione="felice" if t > 0.5 else "neutro", coda="ascolta" if 1.0 < t < 4.2 else "ok",
                     voce=self.frase if 1.0 < t < 4.4 else None, coda_onda=10 * su,
                     sensori=("Camera: volto", "Microfoni", "IMU"), nota="Saluto: braccio dx, polso, testa, orecchie, coda")


class SiNo(Mossa):
    nome, titolo, attivita = "si_no", "Annuisce e scuote la testa", "Buongiorno"
    descr = "Si' (collo in beccheggio) e no (collo in imbardata) per rispondere senza parole, con orecchie che accompagnano."
    durata = 4.4
    camera = dict(az=160, el=-6, dist=0.8, alt=0.3)

    def posa(self, c, t, o):
        si = 12 * math.sin(2 * math.pi * 1.6 * (t - 0.3)) * finestra(t, 0.3, 1.9, 0.25)
        no = 20 * math.sin(2 * math.pi * 1.3 * (t - 2.3)) * finestra(t, 2.3, 3.9, 0.25)
        g = {"collo_beccheggio": si, "collo_imbardata": no, "coda": 8 * math.sin(2 * math.pi * 0.6 * t)}
        b = ease((t - 1.9) / 0.4)          # orecchie da "contente" a "giu'" senza scatti
        e = (15 + 0.8 * si) * (1 - b) - 15 * b
        g.update(orecchie_giunti(e, e))
        self.in_piedi(c, o, g)
        return stato(espressione="felice" if t < 2.1 else "triste", voce="Si'!" if 0.3 < t < 1.9 else ("No..." if 2.3 < t < 3.9 else None),
                     sensori=("Microfoni", "Camera: volto"), nota="Collo: si' = beccheggio, no = imbardata")


class Curioso(Mossa):
    nome, titolo, attivita = "curioso", "Curioso: inclina la testa", "Dove ho lasciato...?"
    descr = "Inclina la testa e porta una mano al mento: ha sentito una domanda e ci sta pensando. Orecchie asimmetriche, antenna blu mentre chiede all'LLM."
    durata = 4.5
    camera = dict(az=160, el=-6, dist=0.85, alt=0.28)

    def posa(self, c, t, o):
        a = finestra(t, 0.2, 4.1, 0.9)
        g = {"collo_rollio": -18 * a, "collo_beccheggio": -8 * a, "collo_imbardata": 10 * a, "vita_beccheggio": 6 * a,
             "spalla_beccheggio_dx": -10 - 55 * a, "spalla_rollio_dx": 12 - 10 * a, "gomito_dx": 25 + 95 * a, "polso_dx": 30 * a,
             "coda": 18 * math.sin(2 * math.pi * 0.4 * t) * a}
        g.update(orecchie_giunti(30 * a, -20 * a))
        self.in_piedi(c, o, g)
        return stato(espressione="curioso" if t < 2.2 else "pensa", antenna="cloud" if t > 2.2 else "tenue", coda="ascolta",
                     sensori=("Microfoni: domanda", "LLM (cloud)"), nota="Testa inclinata, mano al mento, orecchie asimmetriche")


class Indica(Mossa):
    nome, titolo, attivita = "indica", "Indica un punto", "Dove ho lasciato...?"
    descr = "Guarda e indica con il braccio teso il punto dove ha visto l'oggetto, poi torna in posa."
    durata = 4.2
    punto = (0.6, -0.5, 0.1)          # nel riferimento della mossa
    frase = "Le chiavi sono vicino al divano!"
    lato = "dx"
    camera = dict(az=145, el=-8, dist=1.0, alt=0.26)

    def posa(self, c, t, o):
        a = finestra(t, 0.2, 3.7, 0.6)
        s = self.lato
        P = np.array(self.punto)
        spalla = np.array([0, (1 if s == "sx" else -1) * 0.086, 0.286])   # perno spalla in posa eretta
        v = P - spalla
        v = v / np.linalg.norm(v)
        mano = spalla + v * 0.15
        rif = np.array([MANO_RIPOSO[0], (1 if s == "sx" else -1) * MANO_RIPOSO[1], MANO_RIPOSO[2]])
        target = tuple(rif * (1 - a) + mano * a)
        g = {"coda": 10 * math.sin(2 * math.pi * 0.8 * t) * a, "pinza_" + s: 10 - 10 * a}
        g.update(orecchie_giunti(25 * a, 25 * a))
        self.in_piedi(c, o, g, mani={s: target}, iters=14)
        c.guarda(o.w(*self.punto[:2], self.punto[2]), peso=a)
        return stato(espressione="felice" if t > 1.0 else "neutro", voce=self.frase if 0.8 < t < 3.8 else None,
                     sensori=("Memoria degli oggetti", "Mappa"), nota="Braccio teso verso il punto, testa che guarda")


class ScattaFoto(Mossa):
    nome, titolo, attivita = "scatta_foto", "Guarda e scatta una foto", "Giro di guardia"
    descr = "Si ferma davanti al punto di controllo, alza la testa verso l'oggetto (manopole del fornello), scatta con flash dell'antenna e controlla l'esito."
    durata = 4.6
    punto = (0.42, 0.0, 0.74)
    frase = "Fornello: spento."
    camera = dict(az=120, el=-6, dist=1.15, alt=0.3)

    def posa(self, c, t, o):
        a = finestra(t, 0.2, 4.0, 0.6)
        g = {"vita_beccheggio": -8 * a, "coda": 6 * math.sin(2 * math.pi * 0.5 * t)}
        g.update(orecchie_giunti(25 * a, 25 * a))
        self.in_piedi(c, o, g)
        c.guarda(o.w(*self.punto[:2], self.punto[2]), peso=a)
        foto = 1.6 < t < 2.6
        return stato(espressione="foto" if foto else ("felice" if t > 2.9 else "concentrato"), antenna="flash" if foto else "tenue",
                     coda="foto" if foto else "lavora", voce=self.frase if 2.8 < t < 4.4 else None,
                     sensori=("Camera: foto", "Visione: stato manopole"), nota="Collo in su, flash, controllo dell'esito")


class Raccoglie(Mossa):
    nome, titolo, attivita = "raccoglie", "Si accovaccia e raccoglie le chiavi", "Riordino / portami"
    descr = "Guarda l'oggetto, si accovaccia piegando ginocchia e vita (60 gradi, il massimo), allunga la mano destra, chiude la pinza e si rialza tenendolo davanti al petto."
    durata = 8.3
    ogg = (0.09, -0.074)
    camera = dict(az=115, el=-14, dist=0.85, alt=0.18)
    vita_max = 60.0       # gradi di vita in fondo alla discesa
    giu_z = 0.055         # quanto scende il bacino (m)
    braccio_sx = 30.0     # braccio sinistro: negativo = in avanti, positivo = indietro (contrappeso)

    def posa(self, c, t, o):
        ox, oy = self.ogg
        giu = finestra(t, 1.1, 6.9, 1.6)
        vita = self.vita_max * giu
        z = Z - self.giu_z * giu
        riposo = (MANO_RIPOSO[0], -MANO_RIPOSO[1], MANO_RIPOSO[2])
        sopra = (ox - 0.005, oy, 0.06)
        presa = (ox, oy, 0.014)
        petto = (0.09, -0.085, 0.22)
        # ultimi centimetri lenti: vicino al braccio teso il gomito deve girare in fretta
        mano = K((0, riposo), (1.1, riposo), (2.8, sopra), (3.7, presa), (4.5, presa), (5.3, sopra), (7.0, petto))(t)
        pinza = K((0, 10), (1.6, 10), (2.6, 55), (3.9, 55), (4.4, 8))(t)
        g = {"vita_beccheggio": vita, "pinza_dx": pinza, "polso_dx": 0, "coda": 10 * math.sin(2 * math.pi * 0.5 * t) + 8 * giu,
             "spalla_beccheggio_sx": -10 + self.braccio_sx * giu, "spalla_rollio_sx": 25 * giu, "gomito_sx": 25 + 20 * giu}
        g.update(orecchie_giunti(20, 20))
        self.in_piedi(c, o, g, mani={"dx": mano}, z=z, com=(COM_X, 0.0), iters=16)
        b = ease((t - 5.0) / 1.6)
        guardo = tuple(np.array(o.w(ox, oy, 0.0)) * (1 - b) + np.array(o.w(0.6, 0.0, 0.32)) * b)
        c.guarda(guardo, peso=min(1.0, t / 0.8) * (1 - ease((t - 6.9) / 1.0)))
        in_mano = t >= 4.35
        return stato(espressione="concentrato" if 0.8 < t < 4.6 else ("felice" if t > 5.6 else "neutro"), coda="lavora",
                     voce="Preso!" if 5.8 < t < 7.9 else None, oggetto_mano="dx" if in_mano else None,
                     oggetto=None if in_mano else ("mondo", o.w(ox, oy, 0.002), o.yaw + 0.6),
                     sensori=("Camera: chiavi", "Visione: posa di presa", "Corrente pinza", "IMU"),
                     nota="Vita 60 gradi + ginocchia: la mano arriva a terra con il baricentro sopra i piedi")


class PosaInCesta(Mossa):
    nome, titolo, attivita = "posa_cesta", "Posa l'oggetto nella cesta", "Riordino / portami"
    descr = "Davanti alla cesta bassa si piega in avanti, porta la mano sopra il bordo, apre la pinza e lascia cadere l'oggetto."
    durata = 6.0
    cesta = (0.20, -0.04)
    camera = dict(az=115, el=-16, dist=0.95, alt=0.18)

    def __init__(self, **kw):
        super().__init__(**kw)
        self.props = {"cesta": (self.cesta[0], self.cesta[1], 0.0)}

    def posa(self, c, t, o):
        cx, cy = self.cesta
        giu = finestra(t, 0.6, 4.8, 1.3)
        petto = (0.09, -0.085, 0.22)
        sopra = (cx - 0.06, cy - 0.03, 0.125)
        riposo = (MANO_RIPOSO[0], -MANO_RIPOSO[1], MANO_RIPOSO[2])
        mano = K((0, petto), (0.6, petto), (2.2, sopra), (3.4, sopra), (5.4, riposo))(t)
        pinza = K((0, 8), (2.4, 8), (2.8, 50), (4.0, 50), (5.0, 10))(t)
        g = {"vita_beccheggio": 35 * giu, "pinza_dx": pinza, "coda": 8 * math.sin(2 * math.pi * 0.5 * t)}
        g.update(orecchie_giunti(20, 20))
        self.in_piedi(c, o, g, mani={"dx": mano}, z=Z - 0.02 * giu, iters=16)
        c.guarda(o.w(cx, cy, 0.03), peso=giu)
        rilascio = 2.65
        if t < rilascio:
            ogg = None
            om = "dx"
        else:
            om = None
            p0 = np.array(o.w(*sopra))
            dt = t - rilascio
            zf = 0.012
            zz = max(zf, p0[2] - 0.034 - 0.5 * 9.81 * dt * dt)
            ogg = ("mondo", (o.w(cx - 0.03, cy)[0], o.w(cx - 0.03, cy)[1], zz), o.yaw + 0.6)
        return stato(espressione="concentrato" if t < 3.0 else "felice", coda="lavora" if t < 3.0 else "ok",
                     voce="Fatto, in cesta." if 3.4 < t < 5.6 else None, oggetto_mano=om, oggetto=ogg,
                     sensori=("Camera: cesta", "Corrente pinza"), nota="Mano sopra il bordo (12 cm), pinza aperta")


class Porge(Mossa):
    nome, titolo, attivita = "porge", "Porge l'oggetto", "Riordino / portami"
    descr = "Allunga il braccio verso la mano della persona, aspetta di sentire la presa (corrente della pinza) e solo allora apre."
    durata = 5.4
    camera = dict(az=140, el=-6, dist=0.95, alt=0.26)

    def posa(self, c, t, o):
        petto = (0.09, -0.085, 0.22)
        fuori = (0.15, -0.085, 0.265)
        riposo = (MANO_RIPOSO[0], -MANO_RIPOSO[1], MANO_RIPOSO[2])
        mano = K((0, petto), (0.4, petto), (1.8, fuori), (4.0, fuori), (5.2, riposo))(t)
        pinza = K((0, 8), (2.9, 8), (3.3, 45), (4.3, 45), (4.9, 10))(t)
        g = {"pinza_dx": pinza, "collo_beccheggio": -18, "coda": 18 * math.sin(2 * math.pi * 1.6 * t) * (t > 3.3)}
        g.update(orecchie_giunti(30, 30))
        self.in_piedi(c, o, g, mani={"dx": mano}, iters=14)
        preso = t > 3.05
        if preso:
            p = np.array(o.w(*fuori)) + np.array([0.0, 0, -0.03])
            dt = t - 3.05
            p = p + np.array(o.w(1, 0)[:2] + (0,)) * 0 + np.array([math.cos(o.yaw), math.sin(o.yaw), 0.6]) * 0.25 * dt
            ogg = ("mondo", tuple(p), o.yaw + 0.6) if dt < 0.9 else None
        else:
            ogg = None
        return stato(espressione="felice", voce="Ecco a te!" if 1.4 < t < 3.4 else ("Grazie!" if 3.6 < t < 5.2 else None),
                     coda="ok", oggetto_mano=None if preso else "dx", oggetto=ogg,
                     sensori=("Camera: mano della persona", "Corrente pinza: sente la presa"), nota="Apre solo quando sente la presa")


class Sveglia(Mossa):
    nome, titolo, attivita = "sveglia", "Si sveglia sulla base e si stiracchia", "Buongiorno"
    descr = "Accovacciato sulla base di ricarica: apre gli occhi, alza la testa, si alza in piedi e si stiracchia con le braccia in alto."
    durata = 6.5
    inverso = False
    camera = dict(az=150, el=-10, dist=0.95, alt=0.22)

    def __init__(self, **kw):
        super().__init__(**kw)
        self.props = {"base_ricarica": (0.0, 0.0, 0.0)}
        if self.inverso:
            self.titolo, self.nome = "Si siede sulla base e si addormenta", "si_siede"
            self.descr = "Si accovaccia sulla base di ricarica, abbassa testa e orecchie e chiude gli occhi."
            self.durata = 4.5

    def posa(self, c, t, o):
        if self.inverso:
            seduto = ease(t / 2.4)
            stira = 0.0
            sonno = ease((t - 1.6) / 1.6)
        else:
            seduto = 1 - ease((t - 1.6) / 1.6)
            stira = finestra(t, 3.3, 6.2, 1.2)
            sonno = 1 - ease((t - 0.3) / 1.4)
        g = {"vita_beccheggio": 22 * seduto, "collo_beccheggio": 30 * sonno - 15 * stira,
             "spalla_beccheggio_sx": -10 - 160 * stira + 10 * seduto, "spalla_beccheggio_dx": -10 - 160 * stira + 10 * seduto,
             "spalla_rollio_sx": 12 + 10 * stira, "spalla_rollio_dx": 12 + 10 * stira, "gomito_sx": 25 - 15 * stira + 30 * seduto,
             "gomito_dx": 25 - 15 * stira + 30 * seduto, "coda": 10 * math.sin(2 * math.pi * 0.6 * t) * (1 - sonno)}
        g.update(orecchie_giunti(-30 * sonno + 15 * stira, -30 * sonno + 15 * stira))
        self.in_piedi(c, o, g, z=Z - 0.06 * seduto - 0.003 * stira)
        if self.inverso:
            espr = "dorme" if t > 2.6 else ("assonnato" if t > 1.2 else "neutro")
            led = "carica" if t > 2.6 else "ok"
        else:
            espr = "dorme" if t < 0.6 else ("assonnato" if t < 2.6 else ("felice" if stira > 0.3 else "neutro"))
            led = "carica" if t < 1.6 else "ok"
        return stato(espressione=espr, coda=led, antenna="tenue", sensori=("Orologio: 7:30", "Base: contatti di carica", "IMU"),
                     nota="Accovacciato sulla base -> in piedi -> stiracchiata" if not self.inverso else "Si accovaccia sulla base")


class Festa(Mossa):
    nome, titolo, attivita = "festa", "Contento: piccolo balletto", "Base"
    descr = "Compito riuscito: due molleggi sulle ginocchia, braccia in alto, coda che scodinzola veloce, occhi felici."
    durata = 3.6
    camera = dict(az=160, el=-8, dist=0.95, alt=0.24)

    def posa(self, c, t, o):
        a = finestra(t, 0.1, 3.5, 1.2)
        b = 0.6 * math.sin(2 * math.pi * 1.6 * (t - 0.2)) * a
        g = {"spalla_beccheggio_sx": -10 - 120 * a + 10 * b, "spalla_beccheggio_dx": -10 - 120 * a - 10 * b,
             "spalla_rollio_sx": 12 + 30 * a, "spalla_rollio_dx": 12 + 30 * a, "gomito_sx": 25 + 20 * a, "gomito_dx": 25 + 20 * a,
             "collo_rollio": 10 * b, "coda": 25 * math.sin(2 * math.pi * 1.8 * t) * a, "pinza_sx": 10 + 30 * a, "pinza_dx": 10 + 30 * a}
        g.update(orecchie_giunti(30 * a, 30 * a))
        self.in_piedi(c, o, g, z=Z - 0.010 * a * (0.5 + 0.5 * math.sin(2 * math.pi * 2.4 * t)))
        return stato(espressione="felice", coda="ok", coda_onda=10 * a, voce="Evviva!" if 0.6 < t < 2.8 else None,
                     nota="Molleggio, braccia in alto, coda veloce")


class Cerca(Mossa):
    nome, titolo, attivita = "cerca", "Cerca con lo sguardo", "Dove ho lasciato...?"
    descr = "Scansiona la stanza girando la testa da un lato all'altro (camera grandangolare): confronta quello che vede con la memoria degli oggetti."
    durata = 4.5
    camera = dict(az=155, el=-8, dist=0.95, alt=0.26)

    def posa(self, c, t, o):
        a = finestra(t, 0.2, 4.2, 0.5)
        g = {"collo_imbardata": 55 * math.sin(2 * math.pi * 0.28 * (t - 0.2)) * a, "collo_beccheggio": 8 * a,
             "coda": 10 * math.sin(2 * math.pi * 0.5 * t)}
        g.update(orecchie_giunti(20 * a, 20 * a))
        self.in_piedi(c, o, g)
        return stato(espressione="cerca", coda="lavora", sensori=("Camera: rilevamento oggetti", "Mappa"),
                     nota="Scansione a 110 gradi con il collo")


class Ascolta(Mossa):
    nome, titolo, attivita = "ascolta", "Ascolta una domanda", "Dove ho lasciato...?"
    descr = "Sente la parola di attivazione: gira la testa verso chi parla (direzione dai microfoni nelle orecchie), orecchie in avanti, LED azzurro."
    durata = 3.6
    domanda = "Peg, dove ho lasciato le chiavi?"
    verso = 35.0
    camera = dict(az=160, el=-6, dist=0.9, alt=0.28)

    def posa(self, c, t, o):
        a = finestra(t, 0.3, 3.4, 0.4)
        g = {"collo_imbardata": self.verso * a, "collo_beccheggio": -10 * a, "collo_rollio": -6 * a,
             "coda": 6 * math.sin(2 * math.pi * 0.5 * t)}
        g.update(orecchie_giunti(30 * a, 30 * a))
        self.in_piedi(c, o, g)
        return stato(espressione="ascolta" if t > 0.3 else "neutro", coda="ascolta", chi="Andrea", voce=self.domanda if 0.3 < t < 3.3 else None,
                     sensori=("Microfoni: parola di attivazione", "Direzione del suono", "Riconoscimento vocale"),
                     nota="Testa verso chi parla, orecchie avanti")


# ------------------------------------------------------------------ routine
class Routine:
    def __init__(self, nome, titolo, descr, passi, props=None, oggetto=None):
        self.nome, self.titolo, self.descr = nome, titolo, descr
        self.passi = passi
        self.props_extra = props or {}
        self.oggetto = oggetto            # posizione iniziale dell'oggetto nel mondo
        o = Origine()
        self.tempi = []
        tt = 0.0
        for m in passi:
            self.tempi.append((tt, tt + m.durata, m, o))
            tt += m.durata
            o = o.dopo(*m.fine)
        self.durata = tt
        self.props = {}
        for t0, t1, m, o in self.tempi:
            for n, (x, y, yaw) in m.props.items():
                px, py, _ = o.w(x, y)
                self.props[n] = (px, py, o.yaw + yaw)
        self.props.update(self.props_extra)

    def a(self, t):
        for t0, t1, m, o in self.tempi:
            if t < t1:
                return m, t - t0, o
        t0, t1, m, o = self.tempi[-1]
        return m, m.durata, o


def mossa_singola(m):
    """Una mossa da sola, come routine di un solo passo."""
    return Routine(m.nome, m.titolo, m.descr, [m])


def catalogo():
    return [
        Respiro(), Cammina(), Gira(), Saluta(), SiNo(), Curioso(), Ascolta(), Cerca(), Indica(),
        ScattaFoto(props={"fornello": (0.62, 0.0, math.pi)}), Raccoglie(), PosaInCesta(), Porge(),
        Sveglia(), Sveglia(inverso=True), Festa(),
    ]


def routine():
    R = []
    R.append(Routine(
        "routine_buongiorno", "Buongiorno e routine",
        "Alle 7:30 si sveglia sulla base, si stiracchia, va verso la persona, saluta, dice meteo e impegni e ricorda di bere.",
        [Sveglia(), Cammina(passi=8), Gira(angolo=60), Saluta(frase="Buongiorno Andrea! Oggi 8 gradi e sole."),
         SiNo(), Indica(punto=(0.5, 0.35, 0.05), lato="sx", frase="Ricordati il bicchiere d'acqua!"), Festa()]))
    R.append(Routine(
        "routine_giro_guardia", "Giro di guardia",
        "Quando esci: va ai punti di controllo, scatta una foto e controlla fornello e porta, poi manda il riepilogo sul telefono.",
        [Cammina(passi=10), ScattaFoto(props={"fornello": (0.62, 0.0, math.pi)}), Gira(angolo=-90), Cammina(passi=8),
         ScattaFoto(punto=(0.55, -0.12, 0.62), frase="Porta d'ingresso: chiusa.", props={"porta": (0.62, 0.0, math.pi)}),
         SiNo(), Respiro()]))
    R.append(Routine(
        "routine_dove_ho_lasciato", "Dove ho lasciato...?",
        "Ascolta la domanda, ripesca nella memoria dove ha visto le chiavi, indica la direzione, accompagna la persona e le ritrova.",
        [Ascolta(), Curioso(), Indica(punto=(0.9, -0.75, 0.1), frase="Le ho viste vicino al divano alle 18:40. Andiamo!"),
         Gira(angolo=-45), Cammina(passi=10), Cerca(),
         Indica(punto=(0.24, -0.09, 0.0), frase="Eccole!"), Festa()],
        props={}))
    R.append(Routine(
        "routine_riordino", "Riordino e portami...",
        "Trova le chiavi a terra, le raccoglie, cammina con l'oggetto in mano fino alla cesta e lo posa.",
        [Cerca(), Cammina(passi=6), Raccoglie(), Gira(angolo=-90, oggetto_in_mano="dx"),
         Cammina(passi=6, oggetto_in_mano="dx", espr="concentrato", led="lavora"), PosaInCesta(), Festa()]))
    # oggetti fissi nel mondo per le routine
    r = R[2]
    m, _, o = r.tempi[6][2], None, r.tempi[6][3]
    px, py, _ = o.w(0.24, -0.09)
    r.oggetto = (px, py, 0.002)
    dx, dy, _ = r.tempi[3][3].w(0.75, -0.55)
    r.props["divano"] = (dx, dy, r.tempi[3][3].yaw + math.pi / 2)
    r4 = R[3]
    o = r4.tempi[2][3]
    px, py, _ = o.w(*Raccoglie.ogg)
    r4.oggetto = (px, py, 0.002)
    return R
