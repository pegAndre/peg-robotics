"""Rende i video delle mosse e delle routine e scrive il rapporto di verifica.

Uso (vedi movimenti/README.md; serve ffmpeg nel PATH per i video):
    python movimenti/render.py                              # tutto: video, GIF, rapporto
    python movimenti/render.py saluta raccoglie             # solo alcune mosse o routine
    python movimenti/render.py --solo-verifica              # solo il rapporto, senza video
    python movimenti/render.py --solo-verifica --esporta    # rapporto + traiettorie CSV in movimenti/traiettorie/
Su Linux senza schermo il rendering usa EGL (MUJOCO_GL=egl, impostato in automatico);
su Windows e macOS va bene il default di MuJoCo.

Ogni video ha a sinistra la scimmietta e a destra il pannello del "linguaggio del
corpo": la visiera, i LED, quali parti del corpo si muovono, i sensori usati e
l'equilibrio (baricentro e ZMP dentro il poligono d'appoggio dei piedi).
"""
import math
import os
import subprocess
import sys
from pathlib import Path

if sys.platform.startswith("linux"):
    os.environ.setdefault("MUJOCO_GL", "egl")   # rendering offscreen senza schermo
sys.path.insert(0, str(Path(__file__).parent))

import mujoco  # noqa: E402
import numpy as np  # noqa: E402
from PIL import Image, ImageDraw, ImageFont  # noqa: E402

import modello  # noqa: E402
from cinematica import GRUPPI, VEL_MAX, Corpo, margine  # noqa: E402
from linguaggio import ESPRESSIONI, LED_ANTENNA, LED_CODA, disegna_visiera, foglio_espressioni, luce, occhi_3d  # noqa: E402
from mosse import catalogo, mossa_singola, routine  # noqa: E402

ROOT = Path(__file__).resolve().parent.parent
OUT_VIDEO = ROOT / "docs" / "movimenti" / "video"
OUT_DOC = ROOT / "docs" / "movimenti"
FPS_SIM, FPS_VIDEO = 60, 30
W, H, PANEL = 1280, 720, 420
FONT = "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"
FONTB = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"
F = {k: ImageFont.truetype(FONTB if b else FONT, s) for k, (s, b) in dict(
    titolo=(21, True), sotto=(14, False), sez=(13, True), testo=(13, False), piccolo=(11, False),
    voce=(22, True), nota=(15, False)).items()}
BG, FG, DIM_C, ACC = (24, 24, 29), (236, 236, 240), (150, 150, 160), (255, 170, 60)


# ------------------------------------------------------------------ passo 1: pose e verifiche
def calcola(r, c):
    n = int(r.durata * FPS_SIM) + 1
    frames = []
    c.reset()
    # posa iniziale ben convergente
    m0, t0, o0 = r.a(0.0)
    for _ in range(4):
        m0.posa(c, 0.0, o0)
    for i in range(n):
        t = i / FPS_SIM
        m, tl, o = r.a(t)
        st = m.posa(c, tl, o)
        c.passivi(t, st.get("coda_onda", 0.0))
        c.forward()
        fr = dict(t=t, mossa=m, tl=tl, o=o, st=st, qpos=c.d.qpos.copy(), com=c.com(), poli=c.appoggio(),
                  res=dict(getattr(c, "res", {})), bacino=c.d.qpos[:3].copy())
        if st.get("oggetto_mano"):
            s = st["oggetto_mano"]
            p = c.site_pos(f"presa_{s}")
            R = c.site_mat(f"presa_{s}")
            fr["ogg"] = (p + R @ np.array([0, 0, 0.012]), math.atan2(R[1, 0], R[0, 0]), True)
        elif st.get("oggetto"):
            _, p, yaw = st["oggetto"]
            fr["ogg"] = (np.array(p), yaw, False)
        else:
            fr["ogg"] = None
        frames.append(fr)
    # oggetto lasciato: resta dov'e' (o nella posizione iniziale della routine)
    last = (np.array(r.oggetto), 0.6, False) if r.oggetto else None
    for fr in frames:
        if fr["ogg"] is None:
            fr["ogg"] = last
        else:
            last = fr["ogg"] if not fr["ogg"][2] else (fr["ogg"][0].copy(), fr["ogg"][1], False)
    # ZMP dal moto del baricentro (modello carrello-tavolo)
    com = np.array([f["com"] for f in frames])
    k = np.exp(-0.5 * (np.arange(-6, 7) / 2.5) ** 2)
    k /= k.sum()
    cs = np.stack([np.convolve(np.pad(com[:, j], 6, mode="edge"), k, mode="valid") for j in range(3)], 1)
    acc = np.zeros_like(cs)
    acc[1:-1] = (cs[2:] - 2 * cs[1:-1] + cs[:-2]) * FPS_SIM ** 2
    for i, f in enumerate(frames):
        f["zmp"] = cs[i, :2] - cs[i, 2] / 9.81 * acc[i, :2]
        f["m_com"] = margine(f["com"][:2], f["poli"])
        f["m_zmp"] = margine(f["zmp"], f["poli"])
    # velocita' dei giunti (gradi/s)
    q = np.array([f["qpos"] for f in frames])
    vel = {}
    for g in [n for n in modello.GIUNTI]:
        a = q[:, c.qadr[g]]
        a = np.convolve(np.pad(a, 3, mode="edge"), np.ones(7) / 7, mode="valid")
        v = np.abs(np.gradient(np.degrees(a))) * FPS_SIM
        vel[g] = v
    for i, f in enumerate(frames):
        f["vel"] = {g: vel[g][i] for g in vel}
    return frames


def verifica(nome, frames, c):
    """Riassunto numerico di una mossa o routine."""
    statico = [f for f in frames if len(f["poli"]) >= 3]
    m_com = min((f["m_com"] for f in statico), default=float("nan"))
    m_zmp = min((f["m_zmp"] for f in statico), default=float("nan"))
    res_mani = max((v for f in frames for k, v in f["res"].items() if k.startswith("mano")), default=0.0)
    res_piedi = max((v for f in frames for k, v in f["res"].items() if k.startswith("piede")), default=0.0)
    vmax, vj = 0.0, ""
    for g, servo in modello.GIUNTI.items():
        v = max(f["vel"][g] for f in frames)
        p = v / VEL_MAX[servo]
        if p > vmax:
            vmax, vj = p, g
    limiti = set()
    for f in frames:
        for g in modello.GIUNTI:
            if g.startswith("pinza"):
                continue          # pinza chiusa a 0 e' normale
            lo, hi = c.rng[g]
            a = math.degrees(f["qpos"][c.qadr[g]])
            if a < lo + 1.0 or a > hi - 1.0:
                limiti.add(g)
    gruppi = [n for n, js in GRUPPI.items() if any(max(f["vel"][j] for f in frames) > 15 for j in js)]
    return dict(nome=nome, durata=frames[-1]["t"], m_com=m_com, m_zmp=m_zmp, res_mani=res_mani, res_piedi=res_piedi,
                vmax=vmax, vj=vj, limiti=sorted(limiti), gruppi=gruppi)


# ------------------------------------------------------------------ passo 2: video
class Scena:
    def __init__(self, c):
        self.c = c
        m = c.m
        self.r = mujoco.Renderer(m, H, W - PANEL)
        self.g_occhi = {s: m.geom(f"occhio_{s}").id for s in ("sx", "dx")}
        self.base = {g: (m.geom_size[g].copy(), m.geom_pos[g].copy(), m.geom_quat[g].copy()) for g in self.g_occhi.values()}
        self.mat = {n: m.material(n).id for n in ("occhi", "led_coda", "led_antenna")}
        # oggetti di scena che possono coprire il robot (mobili): diventano trasparenti quando lo coprono
        self.scena = {}
        for b in range(m.nbody):
            n = m.body(b).name
            if m.body_mocapid[b] >= 0 and n != "oggetto":
                self.scena[n] = [g for g in range(m.ngeom) if m.geom_bodyid[g] == b]
        self.alpha = {n: 1.0 for n in self.scena}
        self.corpo = {m.body(n).id for n in ("testa", "busto", "bacino")}

    def aspetto(self, st, t):
        m = self.c.m
        o = occhi_3d(st["espressione"], t, st.get("sguardo", (0, 0)))
        for s, g in self.g_occhi.items():
            size, pos, quat = self.base[g]
            k = 1.0 - (o["asim"] if s == "sx" else -0.3 * o["asim"])
            m.geom_size[g] = [size[0], size[1] * o["l"] * k, size[2] * max(0.06, o["h"]) * k]
            m.geom_pos[g] = pos + np.array([0, o["dx"] * 0.006, -o["dy"] * 0.009])
            tg = o["taglio"] * (1 if s == "sx" else -1)
            q = np.zeros(4)
            mujoco.mju_mulQuat(q, quat, np.array([math.cos(tg * 0.6), math.sin(tg * 0.6), 0, 0]))
            m.geom_quat[g] = q
        m.mat_rgba[self.mat["occhi"]][:3] = o["rgb"]
        m.mat_emission[self.mat["occhi"]] = o["em"]
        for nome, tab, key in (("led_coda", LED_CODA, "coda"), ("led_antenna", LED_ANTENNA, "antenna")):
            s = tab[st.get(key, "ok" if key == "coda" else "tenue")]
            lv = luce(s["schema"], t, s["luce"])
            col = np.array(s["colore"]) / 255.0
            m.mat_rgba[self.mat[nome]][:3] = col * (0.35 + 0.65 * lv) + 0.12 * (1 - lv)
            m.mat_emission[self.mat[nome]] = 0.15 + 0.9 * lv

    def oggetti(self, r, fr):
        c = self.c
        for n in c.mocap:
            c.d.mocap_pos[c.mocap[n]] = [0, 0, -10]   # fuori scena, sotto il pavimento (la porta e' alta 2,1 m)
        for n, (x, y, yaw) in r.props.items():
            if n in c.mocap:
                c.d.mocap_pos[c.mocap[n]] = [x, y, 0.0]
                c.d.mocap_quat[c.mocap[n]] = [math.cos(yaw / 2), 0, 0, math.sin(yaw / 2)]
        if fr["ogg"] is not None:
            p, yaw, _ = fr["ogg"]
            c.d.mocap_pos[c.mocap["oggetto"]] = p
            c.d.mocap_quat[c.mocap["oggetto"]] = [math.cos(yaw / 2), 0, 0, math.sin(yaw / 2)]

    def trasparenze(self, cam, subito=False):
        """Rende semitrasparente un mobile quando sta tra la camera e il robot (testa, busto, bacino)."""
        m, d = self.c.m, self.c.d
        a, e = math.radians(cam.azimuth), math.radians(cam.elevation)
        avanti = np.array([math.cos(e) * math.cos(a), math.cos(e) * math.sin(a), math.sin(e)])
        pos = np.array(cam.lookat) - cam.distance * avanti
        copre = set()
        for b in self.corpo:
            v = d.xpos[b] - pos
            dist = np.linalg.norm(v)
            for n, geoms in self.scena.items():
                if d.mocap_pos[m.body_mocapid[m.geom_bodyid[geoms[0]]]][2] < -5:
                    continue
                for g in geoms:   # i mobili sono fatti di box e cilindri
                    x = mujoco.mju_rayGeom(d.geom_xpos[g], d.geom_xmat[g], m.geom_size[g], pos, v / dist, m.geom_type[g])
                    if 0 <= x < dist:
                        copre.add(n)
                        break
        for n, geoms in self.scena.items():
            obiettivo = 0.2 if n in copre else 1.0
            self.alpha[n] = obiettivo if subito else self.alpha[n] + 0.3 * (obiettivo - self.alpha[n])
            for g in geoms:
                if self.alpha[n] > 0.99:
                    m.geom_rgba[g] = [0.5, 0.5, 0.5, 1.0]
                else:
                    col = m.mat_rgba[m.geom_matid[g]].copy() if m.geom_matid[g] >= 0 else m.geom_rgba[g].copy()
                    col[3] = self.alpha[n]
                    m.geom_rgba[g] = col

    def vista(self, cam):
        self.r.update_scene(self.c.d, camera=cam)
        return self.r.render()


def camere(frames, routine_lunga):
    """Camera che segue il bacino, con raccordi morbidi tra le mosse."""
    n = len(frames)
    look = np.array([f["bacino"][:2] for f in frames])
    az = np.array([f["mossa"].camera["az"] + math.degrees(f["o"].yaw) for f in frames])
    az = np.degrees(np.unwrap(np.radians(az)))
    el = np.array([f["mossa"].camera["el"] for f in frames], float)
    di = np.array([f["mossa"].camera["dist"] for f in frames], float) * (1.3 if routine_lunga else 1.0)
    al = np.array([f["mossa"].camera["alt"] for f in frames], float)
    sig = FPS_SIM * (0.6 if routine_lunga else 0.35)
    k = np.exp(-0.5 * (np.arange(-3 * int(sig), 3 * int(sig) + 1) / sig) ** 2)
    k /= k.sum()

    def sm(a):
        p = len(k) // 2
        if a.ndim == 1:
            return np.convolve(np.pad(a, p, mode="edge"), k, mode="valid")
        return np.stack([sm(a[:, j]) for j in range(a.shape[1])], 1)
    look, az, el, di, al = sm(look), sm(az), sm(el), sm(di), sm(al)
    out = []
    for i in range(n):
        cam = mujoco.MjvCamera()
        cam.lookat[:] = [look[i, 0], look[i, 1], al[i]]
        cam.azimuth, cam.elevation, cam.distance = az[i], el[i], di[i]
        out.append(cam)
    return out


def pannello(fr, r, info_gruppi, t, durata):
    img = Image.new("RGB", (PANEL, H), BG)
    d = ImageDraw.Draw(img)
    m, st = fr["mossa"], fr["st"]
    y = 16
    d.text((20, y), r.titolo if len(r.passi) > 1 else m.titolo, font=F["titolo"], fill=FG)
    y += 30
    sotto = f"{m.attivita}  |  {m.titolo}" if len(r.passi) > 1 else m.attivita
    d.text((20, y), sotto[:52], font=F["sotto"], fill=DIM_C)
    y += 24
    d.rounded_rectangle([20, y, PANEL - 20, y + 5], radius=2, fill=(55, 55, 62))
    d.rounded_rectangle([20, y, 20 + (PANEL - 40) * min(1, t / durata), y + 5], radius=2, fill=ACC)
    y += 16
    d.text((20, y), "VISIERA", font=F["sez"], fill=DIM_C)
    d.text((PANEL - 20, y), st["espressione"], font=F["sez"], fill=FG, anchor="ra")
    y += 18
    img.paste(disegna_visiera(st["espressione"], t, st.get("sguardo", (0, 0)), w=PANEL - 40, h=118), (20, y))
    y += 128
    # LED
    for nome, tab, key in (("Coda", LED_CODA, "coda"), ("Antenna", LED_ANTENNA, "antenna")):
        s = tab[st.get(key, "ok" if key == "coda" else "tenue")]
        lv = luce(s["schema"], t, s["luce"])
        col = tuple(int(c * (0.25 + 0.75 * lv)) for c in s["colore"])
        d.ellipse([20, y + 1, 34, y + 15], fill=col, outline=(90, 90, 100))
        d.text((42, y), f"LED {nome.lower()}: {s['descr']}"[:50], font=F["testo"], fill=FG)
        y += 20
    y += 6
    d.text((20, y), "PARTI DEL CORPO IN MOVIMENTO", font=F["sez"], fill=DIM_C)
    y += 20
    for g, js in GRUPPI.items():
        v = max(fr["vel"][j] for j in js)
        a = min(1.0, v / 120.0)
        d.text((20, y), g, font=F["testo"], fill=FG if a > 0.08 else DIM_C)
        d.rounded_rectangle([110, y + 3, PANEL - 20, y + 12], radius=4, fill=(45, 45, 52))
        if a > 0.01:
            d.rounded_rectangle([110, y + 3, 110 + (PANEL - 130) * a, y + 12], radius=4, fill=(90, 190, 255) if a < 0.85 else ACC)
        y += 18
    y += 6
    d.text((20, y), "SENSORI E SERVIZI", font=F["sez"], fill=DIM_C)
    y += 18
    for s in st.get("sensori", ())[:4]:
        d.text((28, y), "- " + s, font=F["testo"], fill=FG)
        y += 17
    # equilibrio
    y = H - 178
    d.text((20, y), "EQUILIBRIO (vista dall'alto)", font=F["sez"], fill=DIM_C)
    box = (20, y + 20, 170, y + 170)
    d.rounded_rectangle(box, radius=8, fill=(34, 34, 40))
    cx, cy = (box[0] + box[2]) / 2, (box[1] + box[3]) / 2
    yaw = fr["o"].yaw
    c0 = np.array(fr["bacino"][:2])
    R = np.array([[math.cos(-yaw), -math.sin(-yaw)], [math.sin(-yaw), math.cos(-yaw)]])
    sc = 900.0

    def P(p):
        q = R @ (np.array(p) - c0)
        return (cx - q[1] * sc, cy - q[0] * sc)
    poli = fr["poli"]
    if len(poli) >= 3:
        d.polygon([P(p) for p in poli], fill=(60, 90, 70), outline=(110, 200, 130))
    p = P(fr["zmp"])
    d.ellipse([p[0] - 5, p[1] - 5, p[0] + 5, p[1] + 5], fill=ACC)
    p = P(fr["com"][:2])
    d.ellipse([p[0] - 8, p[1] - 8, p[0] + 8, p[1] + 8], outline=(90, 190, 255), width=3)
    xx = 182
    d.text((xx, y + 24), "piedi a terra", font=F["testo"], fill=(110, 200, 130))
    d.text((xx, y + 44), "baricentro", font=F["testo"], fill=(90, 190, 255))
    d.text((xx, y + 64), "ZMP (spinta sul suolo)", font=F["testo"], fill=ACC)
    if len(poli) >= 3:
        mz = fr["m_zmp"] * 1000
        ok = mz > 5
        d.text((xx, y + 92), f"margine ZMP: {mz:+.0f} mm", font=F["sez"], fill=(110, 200, 130) if ok else (255, 90, 70))
        d.text((xx, y + 112), "stabile" if ok else ("al limite" if mz > -5 else "fuori: cadrebbe"), font=F["testo"], fill=DIM_C)
    else:
        d.text((xx, y + 92), "un solo piede a terra", font=F["testo"], fill=DIM_C)
    return img


def sovrimpressione(img, fr):
    d = ImageDraw.Draw(img)
    st = fr["st"]
    if st.get("nota"):
        d.rounded_rectangle([14, 14, 24 + d.textlength(st["nota"], font=F["nota"]), 40], radius=6, fill=(20, 20, 24))
        d.text((19, 18), st["nota"], font=F["nota"], fill=(220, 220, 225))
    if st.get("voce"):
        chi = st.get("chi") or "Peg"
        testo = f"{chi}: {st['voce']}"
        w = d.textlength(testo, font=F["voce"])
        x0 = (img.width - w) / 2
        d.rounded_rectangle([x0 - 14, H - 74, x0 + w + 14, H - 34], radius=10,
                            fill=(20, 20, 24) if chi == "Peg" else (40, 30, 20))
        d.text((x0, H - 66), testo, font=F["voce"], fill=(255, 255, 255) if chi == "Peg" else (255, 210, 150))
    return img


def video(r, frames, scena, path):
    c = scena.c
    cams = camere(frames, len(r.passi) > 1)
    path.parent.mkdir(parents=True, exist_ok=True)
    cmd = ["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS_VIDEO),
           "-i", "-", "-c:v", "libx264", "-preset", "medium", "-crf", "24", "-pix_fmt", "yuv420p", "-movflags", "+faststart", str(path)]
    p = subprocess.Popen(cmd, stdin=subprocess.PIPE)
    step = FPS_SIM // FPS_VIDEO
    durata = frames[-1]["t"]
    for i in range(0, len(frames), step):
        fr = frames[i]
        c.d.qpos[:] = fr["qpos"]
        scena.oggetti(r, fr)
        scena.aspetto(fr["st"], fr["t"])
        mujoco.mj_forward(c.m, c.d)
        scena.trasparenze(cams[i], subito=(i == 0))
        vista = Image.fromarray(scena.vista(cams[i]))
        vista = sovrimpressione(vista, fr)
        out = Image.new("RGB", (W, H))
        out.paste(vista, (0, 0))
        out.paste(pannello(fr, r, None, fr["t"], durata), (W - PANEL, 0))
        p.stdin.write(out.tobytes())
        if len(r.passi) > 1 and i == (len(frames) // 2) // step * step:   # anteprima delle routine a meta' video
            out.save(path.with_suffix(".jpg"), quality=88)
    p.stdin.close()
    p.wait()


def gif(path_mp4, path_gif, larghezza=320, fps=10):
    """GIF leggera (solo la parte 3D) per la galleria di docs/MOVIMENTI.md."""
    vf = (f"fps={fps},crop={W - PANEL}:{H}:0:0,scale={larghezza}:-1:flags=lanczos,split[a][b];"
          "[a]palettegen=max_colors=48:stats_mode=diff[p];[b][p]paletteuse=dither=none:diff_mode=rectangle")
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", str(path_mp4), "-vf", vf, str(path_gif)], check=True)


def esporta(r, frames, c, path):
    """Traiettoria di riferimento (30 Hz): posa del bacino e angoli dei 27 giunti per nome, in gradi."""
    nomi = list(modello.GIUNTI)
    righe = ["t,bacino_x,bacino_y,bacino_z,bacino_qw,bacino_qx,bacino_qy,bacino_qz," + ",".join(nomi)]
    for f in frames[::FPS_SIM // FPS_VIDEO]:
        q = f["qpos"]
        righe.append(f"{f['t']:.3f}," + ",".join(f"{v:.4f}" for v in q[:7]) + "," +
                     ",".join(f"{math.degrees(q[c.qadr[n]]):.2f}" for n in nomi))
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text("\n".join(righe) + "\n")


def rapporto(righe, path):
    L = ["# Verifica automatica delle mosse", "",
         "Generato da `movimenti/render.py`. Per ogni mossa e routine: margine minimo del baricentro e dello ZMP "
         "dal bordo del poligono d'appoggio (positivo = dentro, stabile), errore massimo della IK su mani e piedi "
         "(se la mano non arriva al bersaglio), velocita' massima richiesta a un servo rispetto a quella a vuoto "
         "(STS3215 270 gradi/s, SCS0009 600 gradi/s), giunti arrivati a fine corsa.", "",
         "| Mossa / routine | Durata | Margine baricentro | Margine ZMP | Errore mano | Velocita' servo max | Giunti a fine corsa | Parti usate |",
         "|---|---|---|---|---|---|---|---|"]
    for v in righe:
        L.append(f"| {v['nome']} | {v['durata']:.1f} s | {v['m_com']*1000:+.0f} mm | {v['m_zmp']*1000:+.0f} mm | "
                 f"{v['res_mani']*1000:.0f} mm | {v['vmax']*100:.0f}% ({v['vj']}) | {', '.join(v['limiti']) or '-'} | "
                 f"{', '.join(v['gruppi'])} |")
    L += ["", "Lettura: margine ZMP sotto +5 mm = mossa al limite, da rallentare o da verificare in simulazione dinamica; "
          "velocita' sopra l'80% = il servo non ce la fa sotto carico, da rallentare."]
    path.write_text("\n".join(L) + "\n")


def main(argv):
    modello.build()
    c = Corpo()
    solo_verifica = "--solo-verifica" in argv
    nomi = [a for a in argv if not a.startswith("--")]
    lavori = [mossa_singola(m) for m in catalogo()] + routine()
    if nomi:
        lavori = [r for r in lavori if r.nome in nomi]
    scena = None if solo_verifica else Scena(c)
    righe = []
    OUT_VIDEO.mkdir(parents=True, exist_ok=True)
    for r in lavori:
        frames = calcola(r, c)
        v = verifica(r.titolo, frames, c)
        righe.append(v)
        if "--esporta" in argv:
            esporta(r, frames, c, ROOT / "movimenti" / "traiettorie" / f"{r.nome}.csv")
        print(f"{r.nome:28s} {v['durata']:5.1f}s  com {v['m_com']*1000:+5.0f}mm  zmp {v['m_zmp']*1000:+5.0f}mm  "
              f"mano {v['res_mani']*1000:4.0f}mm  vel {v['vmax']*100:3.0f}% {v['vj']}  limiti {v['limiti']}", flush=True)
        if scena:
            mp4 = OUT_VIDEO / f"{r.nome}.mp4"
            video(r, frames, scena, mp4)
            if len(r.passi) == 1:
                (OUT_DOC / "gif").mkdir(exist_ok=True)
                gif(mp4, OUT_DOC / "gif" / f"{r.nome}.gif")
    if not nomi or "--rapporto" in argv:
        rapporto(righe, OUT_DOC / "VERIFICA_MOSSE.md")
        foglio_espressioni(OUT_DOC / "espressioni_visiera.png")


if __name__ == "__main__":
    main(sys.argv[1:])
