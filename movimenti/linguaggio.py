"""Linguaggio del corpo della scimmietta: espressioni della visiera, LED, orecchie.

E' il "vocabolario" che i comportamenti usano per comunicare. Lo stesso dizionario
serve per le animazioni (movimenti/render.py) e, piu' avanti, per il software di
bordo (display ST7789 dietro la visiera, LED della coda e dell'antenna, servo
delle orecchie). Vedi docs/COMPORTAMENTI.md.
"""
import math

from PIL import Image, ImageDraw, ImageFilter

AZZURRO = (90, 190, 255)

# ------------------------------------------------------------------ espressioni della visiera
# l, h: larghezza e altezza dell'occhio (1 = neutro); forma: ovale, arco (felice), linea (dorme),
# palpebra (triste/concentrato: taglio obliquo); dy: spostamento verticale; colore RGB.
ESPRESSIONI = {
    "neutro":      dict(l=1.0, h=1.0, forma="ovale", dy=0.0, colore=AZZURRO, descr="attento, pronto"),
    "felice":      dict(l=1.15, h=0.55, forma="arco", dy=-0.08, colore=AZZURRO, descr="saluto, compito riuscito"),
    "curioso":     dict(l=1.0, h=1.0, forma="ovale", dy=0.0, colore=AZZURRO, asimmetria=0.28, descr="ha sentito una domanda, cerca"),
    "sorpreso":    dict(l=1.25, h=1.2, forma="ovale", dy=-0.05, colore=AZZURRO, descr="evento inatteso, persona nuova"),
    "concentrato": dict(l=1.1, h=0.55, forma="palpebra", taglio=0.35, dy=0.05, colore=AZZURRO, descr="sta prendendo un oggetto, cammina su un ostacolo"),
    "triste":      dict(l=1.0, h=0.8, forma="palpebra", taglio=-0.35, dy=0.12, colore=(80, 150, 230), descr="non ha trovato l'oggetto, errore"),
    "assonnato":   dict(l=1.1, h=0.30, forma="ovale", dy=0.15, colore=(70, 140, 210), descr="batteria bassa, sera"),
    "dorme":       dict(l=1.15, h=0.08, forma="linea", dy=0.18, colore=(50, 100, 160), descr="in carica sulla base"),
    "ascolta":     dict(l=0.95, h=1.0, forma="ovale", dy=0.0, colore=AZZURRO, onde=True, descr="parola di attivazione sentita"),
    "pensa":       dict(l=0.9, h=0.9, forma="ovale", dy=-0.05, colore=AZZURRO, puntini=True, descr="aspetta la risposta dell'LLM o cerca nella memoria"),
    "foto":        dict(l=1.0, h=1.0, forma="otturatore", dy=0.0, colore=(255, 255, 255), descr="scatta una foto (giro di guardia)"),
    "cerca":       dict(l=1.0, h=0.85, forma="ovale", dy=0.0, colore=AZZURRO, scansione=True, descr="scansiona la stanza con la camera"),
    "allarme":     dict(l=1.15, h=1.1, forma="ovale", dy=0.0, colore=(255, 80, 60), descr="fornello acceso, porta aperta, caduta"),
    "privacy":     dict(l=1.0, h=0.08, forma="linea", dy=0.0, colore=(170, 110, 255), descr="camera e microfoni spenti"),
}

# ------------------------------------------------------------------ LED della coda (stato del robot)
# colore, schema: fisso, respiro (lento), pulsa (veloce), lampeggio
LED_CODA = {
    "ok":        dict(colore=(90, 220, 120), schema="fisso", luce=0.35, descr="tutto bene, in attesa"),
    "ascolta":   dict(colore=(90, 190, 255), schema="respiro", luce=0.9, descr="sta ascoltando o parlando"),
    "lavora":    dict(colore=(255, 160, 60), schema="pulsa", luce=0.9, descr="sta eseguendo un compito (cerca, porta, controlla)"),
    "foto":      dict(colore=(255, 255, 255), schema="lampeggio", luce=1.0, descr="sta scattando foto"),
    "batteria":  dict(colore=(255, 210, 40), schema="respiro", luce=0.8, descr="batteria sotto il 25%, va in carica"),
    "carica":    dict(colore=(90, 220, 120), schema="respiro", luce=0.5, descr="in carica sulla base"),
    "errore":    dict(colore=(255, 50, 40), schema="fisso", luce=1.0, descr="caduta, STOP premuto, guasto"),
    "privacy":   dict(colore=(170, 110, 255), schema="fisso", luce=0.6, descr="camera e microfoni spenti"),
    "spento":    dict(colore=(0, 0, 0), schema="fisso", luce=0.0, descr="spento"),
}

# ------------------------------------------------------------------ LED dell'antenna (rete e cervello)
LED_ANTENNA = {
    "tenue":   dict(colore=(255, 225, 170), schema="fisso", luce=0.35, descr="acceso, tutto locale"),
    "cloud":   dict(colore=(90, 160, 255), schema="pulsa", luce=1.0, descr="sta usando un servizio cloud (LLM, voce)"),
    "flash":   dict(colore=(255, 255, 255), schema="lampeggio", luce=1.0, descr="flash della foto"),
    "spento":  dict(colore=(0, 0, 0), schema="fisso", luce=0.0, descr="privacy o spento"),
}

# ------------------------------------------------------------------ orecchie (gradi, positivo = in avanti)
ORECCHIE = {
    "neutre": (0, 0), "attente": (30, 30), "indietro": (-35, -35), "curiose": (30, -20), "giu": (-25, -25),
}


def orecchie_giunti(sx_avanti, dx_avanti):
    """Converte "in avanti" (gradi) negli angoli dei servo: l'asse z non e' specchiato (vedi modello.py)."""
    return {"orecchio_sx": -sx_avanti, "orecchio_dx": dx_avanti}


def luce(schema, t, base=1.0):
    if schema == "fisso":
        return base
    if schema == "respiro":
        return base * (0.35 + 0.65 * (0.5 + 0.5 * math.sin(2 * math.pi * 0.5 * t)))
    if schema == "pulsa":
        return base * (0.3 + 0.7 * (0.5 + 0.5 * math.sin(2 * math.pi * 1.6 * t)))
    if schema == "lampeggio":
        return base if (t * 4) % 1.0 < 0.35 else 0.1
    return base


def mix(c1, c2, a):
    return tuple(int(round(x * (1 - a) + y * a)) for x, y in zip(c1, c2))


# ------------------------------------------------------------------ occhi in 3D (modello MuJoCo)
def occhi_3d(espr, t, sguardo=(0.0, 0.0), blink=True):
    """Restituisce (scala_larghezza, scala_altezza, dy, dz, rgb 0-1, emissione) per gli occhi 3D
    e l'eventuale asimmetria (occhio destro piu' piccolo)."""
    e = ESPRESSIONI[espr]
    l, h = e["l"], e["h"]
    if e["forma"] == "arco":
        h *= 0.8
    if e["forma"] == "otturatore":
        ph = (t * 2.0) % 1.0
        h = 1.0 if ph > 0.25 else max(0.08, abs(1 - ph * 8))
    if blink and espr in ("neutro", "curioso", "ascolta", "cerca", "pensa"):
        ph = (t + 0.7) % 3.3
        if ph < 0.14:
            h *= max(0.08, abs(ph - 0.07) / 0.07)
    gx, gy = sguardo
    if e.get("scansione"):
        gx += 0.8 * math.sin(2 * math.pi * 0.45 * t)
    if e.get("puntini"):
        gy -= 0.35
        gx += 0.4
    col = tuple(c / 255 for c in e["colore"])
    em = 0.75
    if e.get("onde"):
        em = 0.55 + 0.35 * (0.5 + 0.5 * math.sin(2 * math.pi * 2 * t))
    if espr == "dorme":
        em = 0.25 + 0.15 * math.sin(2 * math.pi * 0.25 * t)
    return dict(l=l, h=h, dx=gx, dy=-(e["dy"]) - gy, rgb=col, em=em, asim=e.get("asimmetria", 0.0),
                taglio=e.get("taglio", 0.0))


# ------------------------------------------------------------------ visiera in 2D (pannello del video)
def disegna_visiera(espr, t, sguardo=(0.0, 0.0), w=380, h=124):
    """Disegna la visiera come la vedrebbe chi guarda il robot (display a barra dietro l'acrilico fumé)."""
    S = 2
    W, H = w * S, h * S
    img = Image.new("RGB", (W, H), (28, 28, 34))
    d = ImageDraw.Draw(img)
    d.rounded_rectangle([4 * S, 6 * S, W - 4 * S, H - 6 * S], radius=H // 2 - 6 * S, fill=(6, 6, 9), outline=(60, 60, 70), width=2 * S)
    e = ESPRESSIONI[espr]
    o = occhi_3d(espr, t, sguardo)
    col = e["colore"]
    k = o["em"] / 0.75
    col = tuple(min(255, int(c * (0.55 + 0.45 * k))) for c in col)
    glow = Image.new("RGB", (W, H), (0, 0, 0))
    gd = ImageDraw.Draw(glow)
    cx0, cy0 = W / 2, H / 2 + 2 * S
    ew, eh = 34 * S * o["l"], 46 * S * o["h"]
    for side in (-1, 1):
        cx = cx0 + side * 92 * S + o["dx"] * 18 * S
        cy = cy0 + o["dy"] * 22 * S
        sc = 1.0 - (o["asim"] if side > 0 else -o["asim"] * 0.3)
        ww, hh = ew * sc, eh * sc
        box = [cx - ww / 2, cy - hh / 2, cx + ww / 2, cy + hh / 2]
        forma = e["forma"]
        for dr, c in ((gd, col), (d, col)):
            if forma in ("ovale", "otturatore"):
                dr.ellipse(box, fill=c)
            elif forma == "linea":
                dr.rounded_rectangle([cx - ww / 2, cy - 3 * S, cx + ww / 2, cy + 3 * S], radius=3 * S, fill=c)
            elif forma == "arco":
                dr.arc([cx - ww * 0.62, cy - hh * 0.7, cx + ww * 0.62, cy + hh * 1.6], 195, 345, fill=c, width=int(10 * S))
            elif forma == "palpebra":
                dr.ellipse(box, fill=c)
                tg = e["taglio"] * side
                pts = [(cx - ww, cy - hh / 2 - 4 * S - tg * 14 * S), (cx + ww, cy - hh / 2 - 4 * S + tg * 14 * S),
                       (cx + ww, cy - hh * 0.22 + tg * 14 * S), (cx - ww, cy - hh * 0.22 - tg * 14 * S)]
                if dr is d:
                    dr.polygon(pts, fill=(6, 6, 9))
        if forma == "otturatore" and o["h"] < 0.9:
            d.rectangle([cx - ww, cy - eh / 2 - 2, cx + ww, cy - eh / 2 + (1 - o["h"]) * eh / 2], fill=(6, 6, 9))
            d.rectangle([cx - ww, cy + eh / 2 - (1 - o["h"]) * eh / 2, cx + ww, cy + eh / 2 + 2], fill=(6, 6, 9))
    if e.get("onde"):
        for i, a in enumerate((0.5, 1.0, 0.7, 1.0, 0.5)):
            hh = a * (8 + 10 * (0.5 + 0.5 * math.sin(2 * math.pi * 3 * t + i))) * S
            x = cx0 - 16 * S + i * 8 * S
            d.rounded_rectangle([x - 2 * S, cy0 + 30 * S - hh * 0.6, x + 2 * S, cy0 + 30 * S + hh * 0.6], radius=2 * S, fill=mix(col, (6, 6, 9), 0.3))
    if e.get("puntini"):
        for i in range(3):
            a = 0.3 + 0.7 * (((t * 2.5) - i * 0.33) % 1.0 < 0.5)
            d.ellipse([cx0 - 18 * S + i * 18 * S - 4 * S, cy0 + 22 * S, cx0 - 18 * S + i * 18 * S + 4 * S, cy0 + 30 * S], fill=mix((6, 6, 9), col, a))
    # camera al centro
    d.ellipse([cx0 - 11 * S, cy0 - 13 * S, cx0 + 11 * S, cy0 + 9 * S], fill=(40, 44, 52), outline=(120, 124, 130), width=2 * S)
    d.ellipse([cx0 - 5 * S, cy0 - 7 * S, cx0 + 5 * S, cy0 + 3 * S], fill=(15, 25, 40))
    glow = glow.resize((W // 4, H // 4)).filter(ImageFilter.GaussianBlur(4)).resize((W, H))
    img = Image.blend(img, Image.composite(glow, img, glow.convert("L").point(lambda v: min(255, v * 2))), 0.45)
    return img.resize((w, h), Image.LANCZOS)


def foglio_espressioni(path, colonne=4):
    nomi = list(ESPRESSIONI)
    w, h = 380, 124
    righe = (len(nomi) + colonne - 1) // colonne
    out = Image.new("RGB", (colonne * (w + 20) + 20, righe * (h + 64) + 20), (22, 22, 27))
    from PIL import ImageFont
    font = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf", 17)
    small = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf", 13)
    d = ImageDraw.Draw(out)
    for i, n in enumerate(nomi):
        x, y = 20 + (i % colonne) * (w + 20), 20 + (i // colonne) * (h + 64)
        out.paste(disegna_visiera(n, 1.2), (x, y))
        d.text((x + 4, y + h + 6), n, fill=(235, 235, 240), font=font)
        d.text((x + 4, y + h + 28), ESPRESSIONI[n]["descr"], fill=(170, 170, 180), font=small)
    out.save(path)
