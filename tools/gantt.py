"""Gantt del progetto Peg Robotics (scimmietta bipede v3).

Uso: python3 tools/gantt.py
Scrive docs/GANTT.md (tabelle) e docs/gantt.svg (diagramma). Nessuna
dipendenza esterna: basta Python 3.9+.

Per cambiare il piano si modificano solo le attivita' in TASKS: le date si
ricalcolano dalle dipendenze (ogni attivita' parte il giorno dopo la fine
dell'ultima attivita' da cui dipende, oppure dalla data fissa indicata).
"""
from __future__ import annotations

import datetime as dt
from dataclasses import dataclass, field
from pathlib import Path
from xml.sax.saxutils import escape

ROOT = Path(__file__).resolve().parent.parent
OGGI = dt.date(2026, 12, 19)
VERSIONE = "1.3"

# Categorie, nell'ordine fisso della palette (slot 1-7, validati per daltonismo).
CATEGORIE = {
    "PROG": ("Progetto e CAD", "#257de0"),
    "SIM": ("Simulazione", "#f47230"),
    "ACQ": ("Acquisti: ordine e consegna", "#00b894"),
    "STA": ("Stampa 3D", "#f2a600"),
    "MON": ("Montaggio, banco prova e firmware", "#ee7fac"),
    "SW": ("Software e AI", "#008a17"),
    "TEST": ("Test in casa", "#6a4ce2"),
}


@dataclass
class Task:
    id: str
    sezione: str
    nome: str
    cat: str = ""
    settimane: float = 0
    dopo: list[str] = field(default_factory=list)
    inizio: dt.date | None = None
    fine: dt.date | None = None
    stato: str = ""  # "fatto", "in corso" o ""
    milestone: bool = False
    esito: str = ""  # cosa deve uscire / come si verifica


D = dt.date
S0 = "Fase 0-1 · Concept, requisiti, CAD"
S2 = "Fase 2 · Simulazione"
SA = "Tappa A · Gamba di prova al banco"
SB = "Tappa B + Fase 3 · Robot che cammina"
SC = "Tappa C · Testa, collo, orecchie, coda"
S4 = "Fase 4 · Percezione"
SD = "Tappa D + Fase 4b · Braccia e manipolazione"
S5 = "Fase 5 · Voce e cervello"
S6 = "Fase 6-7 · Integrazione e test in casa"

TASKS = [
    # ---- Fase 0-1 ----
    Task("f0", S0, "Concept, requisiti, design v3", "PROG", inizio=D(2026, 12, 15), fine=D(2026, 12, 16),
         stato="fatto", esito="docs/REQUISITI.md, foto 20 approvata"),
    Task("f1", S0, "Fattibilità, BOM, piano acquisti", "PROG", inizio=D(2026, 12, 15), fine=D(2026, 12, 16),
         stato="fatto", esito="docs/FATTIBILITA.md, hardware/BOM.md, hardware/ACQUISTI.md"),
    Task("M0", S0, "M0 · Requisiti approvati", milestone=True, dopo=["f0"], stato="fatto"),
    Task("cad_gamba", S0, "CAD Fusion: gamba e bacino", "PROG", 4, inizio=D(2026, 12, 21),
         esito="servo STS3215 dentro la coscia da 5,7 cm, file STL della gamba"),
    Task("schema", S0, "Schema elettrico: 3 bus servo, energia, STOP", "PROG", 2, inizio=D(2027, 1, 4),
         esito="schema con taglia del fusibile e dei cavi"),
    Task("M1", S0, "M1 · Schema elettrico e primo CAD", milestone=True, dopo=["cad_gamba", "schema"]),
    Task("cad_busto", S0, "CAD: busto, vita con molla, gusci", "PROG", 4, dopo=["cad_gamba"],
         esito="masse reali per il modello di simulazione"),
    Task("cad_testa", S0, "CAD: testa, visiera, collo, orecchie, coda", "PROG", 4, dopo=["cad_busto"]),
    Task("cad_braccia", S0, "CAD: braccia, pinze, braccio leader", "PROG", 3, dopo=["cad_testa"]),
    # ---- Fase 2 ----
    Task("rl", S2, "Training RL della camminata (gratis su CPU)", "SIM", inizio=D(2026, 12, 19),
         fine=D(2026, 12, 19), stato="fatto", esito="fino a 0,57 m/s in simulazione, sim/risultati/camminata_rl.md"),
    Task("gate0", S2, "Verifica coppie di picco in camminata", "SIM", inizio=D(2026, 12, 19), fine=D(2026, 12, 19),
         stato="fatto", esito="picchi sotto 1,8 N.m con STS3250 sulle caviglie (scelta di Andrea)"),
    Task("sim_room", S2, "Stanza tipo, accovacciata e rialzata da terra", "SIM", 3, dopo=["gate0"]),
    Task("M2", S2, "M2 · Video: cammina 2 minuti in simulazione", milestone=True, dopo=["sim_room"]),
    Task("sim_cad", S2, "Modello di simulazione con le masse del CAD", "SIM", 1, dopo=["cad_busto"]),
    # ---- Tappa A ----
    Task("printA", SA, "Stampa gamba sx e supporto banco (14-20 h)", "STA", 2, dopo=["cad_gamba"]),
    Task("ordA", SA, "Ordine tappa A e consegna", "ACQ", 3, dopo=["gate0"],
         esito="motori economici di prova: 6 STS3215, adattatore, alimentatore, filamenti"),
    Task("bancoA", SA, "Banco prova gamba: carico, temperatura, ritardi", "MON", 3, dopo=["ordA", "printA"],
         esito="regge 1,2 kg in accovacciata per 60 s sotto 60 gradi C; temperatura della caviglia"),
    Task("sim_real", SA, "Simulazione con i servo misurati, nuovo training", "SIM", 2, dopo=["bancoA"]),
    # ---- Tappa B + Fase 3 ----
    Task("ordB", SB, "Ordine tappa B e consegna", "ACQ", 3, dopo=["bancoA"],
         esito="seconda gamba, 3 STS3250 per le caviglie, Raspberry Pi 5, batteria, sensori"),
    Task("printB", SB, "Stampa gamba dx, bacino, busto, gusci, ricambi (36-51 h)", "STA", 3,
         dopo=["bancoA", "cad_busto"]),
    Task("sw_base", SB, "Software di bordo: bus servo 50 Hz, IMU, sicurezza", "MON", 4, dopo=["bancoA"],
         esito="arresto d'emergenza, limiti di temperatura e batteria"),
    Task("montB", SB, "Montaggio meccanico ed elettrico, STS3250 sulle caviglie", "MON", 2, dopo=["ordB", "printB"],
         esito="lo STS3215 della caviglia di prova diventa una scorta"),
    Task("walk", SB, "Camminata reale: prove appeso, sim-to-real, guida a distanza", "MON", 5,
         dopo=["montB", "sim_real", "sw_base"]),
    Task("M3", SB, "M3 · Cammina guidato 10 minuti e si rialza", milestone=True, dopo=["walk"]),
    # ---- Tappa C ----
    Task("ordC", SC, "Ordine tappa C e consegna", "ACQ", 3, dopo=["cad_testa", "bancoA"],
         esito="servo collo e orecchie, camera, display, audio"),
    Task("printC", SC, "Stampa testa, visiera, collo, orecchie, coda (16-24 h)", "STA", 2,
         dopo=["printB", "cad_testa"]),
    Task("montC", SC, "Montaggio testa e collo, espressioni, segue un volto", "MON", 2,
         dopo=["ordC", "printC", "montB"], esito="6 espressioni sulla visiera, voce di prova"),
    # ---- Fase 4 ----
    Task("ordE", S4, "Tappa E: AI HAT+ 2 (solo se serve)", "ACQ", 2, dopo=["walk"]),
    Task("perc", S4, "Persone e oggetti di casa, mappa della casa", "SW", 4, dopo=["walk"],
         esito="trova l'oggetto chiesto 7 volte su 10"),
    Task("M4", S4, "M4 · Mappa e ricerca oggetti", milestone=True, dopo=["perc"]),
    # ---- Tappa D + Fase 4b ----
    Task("ordD", SD, "Ordine tappa D e consegna", "ACQ", 3, dopo=["walk"],
         esito="8 STS3215, 2 SCS0009, braccio leader"),
    Task("printD", SD, "Stampa braccia, pinze, braccio leader (18-24 h)", "STA", 2, dopo=["walk", "cad_braccia"]),
    Task("simD", SD, "Braccia e presa in simulazione", "SIM", 3, dopo=["walk"]),
    Task("montD", SD, "Montaggio braccia e braccio leader", "MON", 2, dopo=["ordD", "printD"]),
    Task("demo", SD, "Dimostrazioni con LeRobot (50-100 per compito)", "SW", 3, dopo=["montD", "simD", "perc"]),
    Task("train", SD, "Training policy di presa (risorse gratuite) e prove", "SW", 4, dopo=["demo"]),
    Task("M4b", SD, "M4b · Raccoglie 5 oggetti da terra e li posa", milestone=True, dopo=["train"]),
    # ---- Fase 5 ----
    Task("voce", S5, "Voce in italiano, LLM con azioni, promemoria", "SW", 3, dopo=["demo", "montC"],
         esito="5 turni di dialogo, risposta in meno di 2 s"),
    Task("M5", S5, "M5 · Conversazione e 3 azioni a voce", milestone=True, dopo=["voce"]),
    # ---- Fase 6-7 ----
    Task("printBase", S6, "Stampa base di ricarica (5-6 h)", "STA", 1, dopo=["printD"]),
    Task("integ", S6, "I 4 compiti completi: ricarica, errori, ritorno alla base", "SW", 3,
         dopo=["train", "voce", "printBase"], esito="ogni compito 5 volte di fila senza aiuto"),
    Task("M6", S6, "M6 · I 4 compiti funzionano da soli", milestone=True, dopo=["integ"]),
    Task("test", S6, "Uso quotidiano, diario dei problemi, parti v2", "TEST", 4, dopo=["integ"]),
    Task("M7", S6, "M7 · 2 settimane con meno di 1 intervento al giorno", milestone=True, dopo=["test"]),
]

MESI = ["gen", "feb", "mar", "apr", "mag", "giu", "lug", "ago", "set", "ott", "nov", "dic"]


def calcola(tasks: list[Task]) -> dict[str, Task]:
    per_id = {t.id: t for t in tasks}
    for t in tasks:  # l'ordine di TASKS rispetta gia' le dipendenze
        if t.dopo:
            ultima = max(per_id[d].fine for d in t.dopo)
            if t.milestone:
                t.inizio = t.fine = ultima
                continue
            t.inizio = max(t.inizio or ultima, ultima + dt.timedelta(days=1))
            t.inizio += dt.timedelta(days=-t.inizio.weekday() % 7)  # si parte di lunedi'
        if t.fine is None:
            t.fine = t.inizio + dt.timedelta(days=round(t.settimane * 7) - 1)
    return per_id


def data_breve(d: dt.date, anno: bool = False) -> str:
    s = f"{d.day} {MESI[d.month - 1]}"
    return f"{s} {d.year}" if anno else s


def durata(t: Task) -> str:
    giorni = (t.fine - t.inizio).days + 1
    if giorni < 7:
        return f"{giorni} g"
    sett = round(giorni / 7)
    return f"{sett} sett."


# ---------------------------------------------------------------- SVG
def svg(tasks: list[Task], per_id: dict[str, Task]) -> str:
    t0 = D(2026, 12, 7)
    t1 = D(2027, 10, 17)
    left, right, top = 430, 130, 140
    px_giorno = 3.6
    larg = left + (t1 - t0).days * px_giorno + right
    riga = 23

    def x(d: dt.date) -> float:
        return left + (d - t0).days * px_giorno

    righe: list[tuple[str, object]] = []
    sez = None
    for t in tasks:
        if t.sezione != sez:
            sez = t.sezione
            righe.append(("sez", sez))
        righe.append(("task", t))
    alt = top + len(righe) * riga + 40

    out = [
        f'<svg xmlns="http://www.w3.org/2000/svg" width="{larg:.0f}" height="{alt}" '
        f'viewBox="0 0 {larg:.0f} {alt}" font-family="Inter, DejaVu Sans, Arial, sans-serif">',
        f'<rect width="100%" height="100%" fill="#ffffff"/>',
        '<text x="24" y="36" font-size="22" font-weight="600" fill="#191919">'
        "Peg Robotics · Gantt della scimmietta v3</text>",
        f'<text x="24" y="60" font-size="13" fill="#666666">Una persona a tempo parziale · '
        f"aggiornato al {data_breve(OGGI, True)} · fine stimata {data_breve(per_id['M7'].fine, True)}</text>",
    ]
    # legenda
    lx = 24
    for nome, col in CATEGORIE.values():
        out.append(f'<rect x="{lx}" y="76" width="14" height="10" rx="3" fill="{col}"/>')
        out.append(f'<text x="{lx + 20}" y="85" font-size="12" fill="#191919">{escape(nome)}</text>')
        lx += 20 + len(nome) * 6.6 + 22
    out.append(f'<path d="M{lx + 6} 81 l6 -6 l6 6 l-6 6 z" fill="#191919"/>')
    out.append(f'<text x="{lx + 24}" y="85" font-size="12" fill="#191919">Milestone</text>')

    # mesi e griglia
    griglia_top = top - 14
    mesi = [t0] + [D(2027, m, 1) for m in range(1, 11)]
    for i, m in enumerate(mesi):
        xm = x(m)
        if i > 0:
            out.append(f'<line x1="{xm:.1f}" y1="{griglia_top}" x2="{xm:.1f}" y2="{alt - 30}" '
                       'stroke="#e6e6e6" stroke-width="1"/>')
        fine_mese = mesi[i + 1] if i + 1 < len(mesi) else t1
        etichetta = f"{MESI[m.month - 1]} {m.year}" if m.month in (12, 1) else MESI[m.month - 1]
        out.append(f'<text x="{(xm + x(fine_mese)) / 2:.1f}" y="{griglia_top - 6}" font-size="12" '
                   f'text-anchor="middle" fill="#666666">{etichetta}</text>')

    # righe
    for i, (tipo, obj) in enumerate(righe):
        y = top + i * riga
        if tipo == "sez":
            out.append(f'<rect x="0" y="{y}" width="{larg:.0f}" height="{riga}" fill="#f4f4f4"/>')
            out.append(f'<text x="24" y="{y + 16}" font-size="13" font-weight="600" '
                       f'fill="#191919">{escape(obj)}</text>')
            continue
        t: Task = obj
        prefisso = "✓ " if t.stato == "fatto" else ("▶ " if t.stato == "in corso" else "")
        peso = "600" if t.milestone else "400"
        out.append(f'<text x="40" y="{y + 16}" font-size="12.5" font-weight="{peso}" '
                   f'fill="#191919">{escape(prefisso + t.nome)}</text>')
        if t.milestone:
            cx = x(t.fine) + px_giorno / 2
            out.append(f'<path d="M{cx:.1f} {y + 4} l7 7.5 l-7 7.5 l-7 -7.5 z" fill="#191919" '
                       'stroke="#ffffff" stroke-width="2"/>')
            out.append(f'<text x="{cx + 12:.1f}" y="{y + 16}" font-size="11.5" fill="#191919">'
                       f"{data_breve(t.fine)}</text>")
            continue
        col = CATEGORIE[t.cat][1]
        x0, x1 = x(t.inizio), x(t.fine + dt.timedelta(days=1))
        opac = "0.45" if t.stato == "fatto" else "1"
        out.append(f'<rect x="{x0:.1f}" y="{y + 5}" width="{max(x1 - x0, 6):.1f}" height="13" rx="4" '
                   f'fill="{col}" fill-opacity="{opac}"/>')
        testo = data_breve(t.inizio) if t.inizio == t.fine else f"{data_breve(t.inizio)} – {data_breve(t.fine)}"
        out.append(f'<text x="{max(x1, x0 + 6) + 6:.1f}" y="{y + 16}" font-size="11" '
                   f'fill="#666666">{testo}</text>')

    # oggi
    xo = x(OGGI) + px_giorno / 2
    out.append(f'<line x1="{xo:.1f}" y1="{griglia_top}" x2="{xo:.1f}" y2="{alt - 30}" '
               'stroke="#191919" stroke-width="1.5" stroke-dasharray="4 3"/>')
    out.append(f'<text x="{xo:.1f}" y="{alt - 14}" font-size="12" text-anchor="middle" '
               f'fill="#191919">oggi {data_breve(OGGI)}</text>')
    out.append("</svg>")
    return "\n".join(out)


# ---------------------------------------------------------------- Markdown
def markdown(tasks: list[Task], per_id: dict[str, Task]) -> str:
    fine = per_id["M7"].fine
    mesi_totali = f"{(fine - D(2026, 12, 15)).days / 30.4:.1f}".replace(".", ",")
    r = [
        "# Gantt del progetto: scimmietta v3",
        "",
        f"> Versione {VERSIONE} ({data_breve(OGGI, True)}). Generato da `tools/gantt.py`: per cambiare una durata o una",
        "> dipendenza si modifica lo script e lo si rilancia (`python3 tools/gantt.py`). Fasi e milestone",
        "> da `docs/PIANO.md`, tappe di acquisto da `hardware/ACQUISTI.md`, pezzi in `hardware/DISTINTA_PEZZI.md`.",
        "",
        "![Gantt](gantt.svg)",
        "",
        "## In breve",
        "",
        f"- **Fine stimata dell'MVP: {data_breve(fine, True)}**, circa {mesi_totali} mesi dall'inizio"
        " (il piano ne prevedeva 8-10).",
        "- Ipotesi: una persona a tempo parziale; le settimane partono di lunedì. Le attività in parallelo"
        " sono quasi sempre un lavoro attivo più un'attesa (consegne, stampe, training).",
        "- Regola degli acquisti: si ordina una tappa solo quando la precedente ha superato la sua verifica."
        " Unica eccezione voluta: la tappa C (testa) parte dopo il banco prova della gamba, in parallelo"
        " alla tappa B, perché testa e software restano utili anche se le gambe cambiassero (piano B a ruote).",
        "- La Fase 5 (voce) è messa durante il training delle prese, che gira da solo in cloud.",
        "- La camminata è già allenata (19 dicembre, gratis su CPU, fino a 0,57 m/s in simulazione). Le caviglie"
        " vogliono gli STS3250 (`sim/risultati/camminata_rl.md`), ma per scelta di Andrea **la gamba di prova"
        " monta motori economici (STS3215) e si può ordinare subito**: gli STS3250 arrivano con la tappa B e si"
        " montano nello stesso posto, perché hanno le stesse misure. Da qui in poi il percorso critico è"
        " il CAD della gamba, poi la stampa e il banco prova.",
        "- Anche il training delle prese usa solo risorse gratuite (CPU, Google Colab, Kaggle): le quote"
        " settimanali limitate possono allungarlo.",
        "",
        "## Milestone",
        "",
        "| Milestone | Data | Stato |",
        "|---|---|---|",
    ]
    for t in sorted((t for t in tasks if t.milestone), key=lambda t: t.fine):
        if t.milestone:
            r.append(f"| {t.nome} | {data_breve(t.fine, True)} | {t.stato or 'da fare'} |")
    r += ["", "## Attività"]
    sez = None
    for t in tasks:
        if t.milestone:
            continue
        if t.sezione != sez:
            sez = t.sezione
            r += ["", f"### {sez}", "", "| Attività | Tipo | Inizio | Fine | Durata | Dopo | Esito / verifica | Stato |",
                  "|---|---|---|---|---|---|---|---|"]
        dopo = "; ".join(per_id[d].nome for d in t.dopo) or "-"
        r.append(f"| {t.nome} | {CATEGORIE[t.cat][0]} | {data_breve(t.inizio, True)} | "
                 f"{data_breve(t.fine, True)} | {durata(t)} | {dopo} | {t.esito or '-'} | {t.stato or '-'} |")
    r += [
        "",
        "## Cosa può spostare le date",
        "",
        "| Rischio | Effetto sul piano | Cosa si fa |",
        "|---|---|---|",
        "| Al banco anca e ginocchio risultano troppo lenti con il carico vero | tappa B più cara, consegna"
        " più lunga | 6 STS3250 su anca beccheggio, ginocchio e caviglia (circa +320 EUR,"
        " `sim/risultati/camminata_rl.md`) |",
        "| Il training delle prese non basta con le risorse gratuite | M4b slitta | meno dimostrazioni per"
        " compito, modelli più piccoli; se serve, chiedere ad Andrea se usare qualche ora di GPU a pagamento |",
        "| Il banco prova della gamba non passa (servo troppo caldi) | tappa B ferma | servo Feetech più"
        " forti su anca e caviglia (vedi `docs/FATTIBILITA.md` sezione 7) |",
        "| Consegne lente (AliExpress 2-4 settimane) | tappe di acquisto più lunghe | ordinare servo e"
        " filamenti da OpenELAB o RobotShop, consegna in pochi giorni |",
        "| Rotture nelle prime cadute | montaggio e camminata reale più lunghi | staffe delle gambe di"
        " ricambio già stampate nella tappa B, paraurti in TPU |",
        "| Ferie (Natale, agosto) | tutto slitta di 1-3 settimane | nessuna: le date sono senza ferie |",
        "",
    ]
    return "\n".join(r)


def main() -> None:
    per_id = calcola(TASKS)
    (ROOT / "docs").mkdir(exist_ok=True)
    (ROOT / "docs" / "gantt.svg").write_text(svg(TASKS, per_id), encoding="utf-8")
    (ROOT / "docs" / "GANTT.md").write_text(markdown(TASKS, per_id), encoding="utf-8")
    for t in TASKS:
        tipo = "◆" if t.milestone else " "
        print(f"{tipo} {t.inizio} → {t.fine}  {t.nome}")


if __name__ == "__main__":
    main()
