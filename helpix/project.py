# SPDX-FileCopyrightText: 2026 Crash
# SPDX-License-Identifier: GPL-3.0-or-later
"""Testo dei progetti (beta): PROJECT.md, contesto per l'IA, aggiornamenti HELPIX-PROJECT, richieste HELPIX-NOTA.

Niente Qt e niente accesso al disco: lavora su stringhe. Specifica: docs/PROGETTI.md.
"""
from __future__ import annotations

import math
import re
import time
import unicodedata
from dataclasses import dataclass, field
from difflib import SequenceMatcher

from .i18n import current, tr

PROJECT_MARKER = "HELPIX-PROJECT"
NOTE_MARKER = "HELPIX-NOTA"
NOTE_MARKERS = ("HELPIX-NOTA", "HELPIX-NOTE")
AGENT_FILE = "HELPIX-PROJECT.md"
TOKEN_LIMIT = 1000          # tetto consigliato di PROJECT.md; si cambia da *Impostazioni dei progetti*
TOKEN_LIMITS = (500, 1000, 2000, 4000)


def set_token_limit(n) -> int:
    """Imposta il tetto (valori fuori dall'elenco: il più vicino). Restituisce quello usato."""
    global TOKEN_LIMIT
    try:
        n = int(n)
    except (TypeError, ValueError):
        n = 1000
    TOKEN_LIMIT = min(TOKEN_LIMITS, key=lambda v: abs(v - n))
    return TOKEN_LIMIT
RECENT_NOTES = 3

# chiave, titolo italiano, titolo inglese, inizi riconosciuti (anche dei file scritti nell'altra lingua)
SECTIONS = [
    ("goal", "Obiettivo", "Goal", ("obiettiv", "goal", "scopo", "objective")),
    ("context", "Contesto", "Context", ("contest", "context", "background")),
    ("decisions", "Decisioni in vigore", "Decisions in force", ("decision",)),
    ("status", "Stato", "Status", ("stato", "status", "state")),
    ("next", "Prossimi passi", "Next steps", ("prossim", "next", "todo", "da fare")),
    ("refs", "Riferimenti", "References", ("riferiment", "referenc", "link")),
    ("private", "Solo per me", "Only for me", ("solo per me", "only for me", "private", "privat")),
]
_DATE = re.compile(r"^\d{4}-\d{2}-\d{2}\b")


# ------------------------------------------------------------------ tipi di progetto
@dataclass(frozen=True)
class ProjectType:
    """Un tipo di progetto: sezioni in più in PROJECT.md (tra Contesto e Decisioni) e un'indicazione per l'IA.

    Le sezioni del tipo si aggiungono a quelle di sempre, che restano (servono al Grafo e agli aggiornamenti).
    I testi sono in italiano: si traducono con tr() quando si usano."""
    key: str
    name: str
    description: str
    sections: tuple[str, ...] = ()
    hint: str = ""
    goal_example: str = ""


PROJECT_TYPES = (
    ProjectType("generico", "Generico", "Le sezioni di sempre: obiettivo, contesto, decisioni, stato, prossimi passi."),
    ProjectType("applicazione", "Applicazione / programma",
                "Un programma, un sito, uno script: funzioni, bug e versioni.",
                ("Funzioni", "Bug e problemi aperti", "Versioni e rilasci"),
                "È un progetto software: scrivi nomi di file, comandi e versioni precisi; tieni separati le funzioni, "
                "i bug ancora aperti e le versioni rilasciate.",
                "es. «App per le spese di casa in Python»"),
    ProjectType("tutor", "Studio / tutor", "Imparare una materia o prepararsi a un esame, un passo alla volta.",
                ("Argomenti", "Esercizi", "Dubbi"),
                "Fai da tutor: spiega un passo alla volta con esempi, verifica che ho capito con una domanda o un "
                "esercizio, non dare subito la soluzione. Tieni traccia degli argomenti fatti e dei dubbi rimasti.",
                "es. «Superare l'esame di statistica»"),
    ProjectType("ricetta", "Ricetta / cucina", "Una ricetta da mettere a punto, prova dopo prova.",
                ("Ingredienti", "Procedimento", "Prove e varianti"),
                "È una ricetta: tieni dosi precise, i passi del procedimento in ordine e cosa è cambiato a ogni prova "
                "con il risultato.",
                "es. «Pane con lievito madre per 4 persone»"),
    ProjectType("pc", "Problema del PC", "Un guasto o una configurazione da sistemare sul computer.",
                ("Sintomi", "Tentativi", "Soluzione"),
                "È un problema del PC: annota i sintomi, i messaggi di errore esatti e ogni comando provato con il "
                "risultato; non riproporre tentativi già falliti; prima di comandi che cambiano il sistema spiega "
                "cosa fanno.",
                "es. «Il Wi-Fi si stacca dopo la sospensione»"),
    ProjectType("scrittura", "Scrittura", "Un libro, una tesi, un articolo: struttura, stile e revisioni.",
                ("Struttura", "Personaggi e temi", "Revisioni"),
                "È un testo da scrivere: rispetta lo stile e le scelte già fatte, segui la struttura e segna cosa è "
                "stato rivisto.",
                "es. «Tesi di laurea sul turismo lento»"),
)
DEFAULT_TYPE = "generico"
_TYPE_KEYS = ("tipo", "type")       # proprietà in cima a PROJECT.md (formato delle proprietà di Obsidian)


def project_types() -> tuple[ProjectType, ...]:
    return PROJECT_TYPES


def get_type(key: str | None) -> ProjectType:
    k = _norm(key or "")
    for t in PROJECT_TYPES:
        if k in (t.key, _norm(t.name), _norm(tr(t.name))):
            return t
    return PROJECT_TYPES[0]


def _front_matter(lines: list[str]) -> tuple[int, int] | None:
    """(inizio, fine) delle proprietà «---» … «---» in cima al file, se ci sono; fine è la riga del secondo «---»."""
    i = 0
    while i < len(lines) and not lines[i].strip():
        i += 1
    if i >= len(lines) or lines[i].strip() != "---":
        return None
    for j in range(i + 1, min(len(lines), i + 40)):
        if lines[j].strip() == "---":
            return i, j
    return None


def front_matter_end(lines: list[str]) -> int:
    """Indice della prima riga dopo le proprietà in cima (0 se non ci sono)."""
    fm = _front_matter(lines)
    return fm[1] + 1 if fm else 0


def project_type(text: str) -> ProjectType:
    """Il tipo scritto nelle proprietà in cima a PROJECT.md («tipo: ricetta»); senza, Generico."""
    lines = (text or "").splitlines()
    fm = _front_matter(lines)
    if fm:
        for line in lines[fm[0] + 1:fm[1]]:
            k, _, v = line.partition(":")
            if _norm(k) in _TYPE_KEYS:
                return get_type(v.strip().strip("\"'"))
    return PROJECT_TYPES[0]


def without_front_matter(text: str) -> str:
    lines = (text or "").splitlines()
    fm = _front_matter(lines)
    if not fm:
        return text
    rest = lines[fm[1] + 1:]
    while rest and not rest[0].strip():
        rest.pop(0)
    return "\n".join(rest) + ("\n" if (text or "").endswith("\n") else "")


def with_type(text: str, key: str) -> str:
    """PROJECT.md con «tipo: key» nelle proprietà in cima (le altre proprietà restano). Generico: niente proprietà
    nuove, così i progetti di sempre restano uguali."""
    lines = (text or "").splitlines()
    fm = _front_matter(lines)
    t = get_type(key)
    if fm:
        props = [ln for ln in lines[fm[0] + 1:fm[1]] if _norm(ln.partition(":")[0]) not in _TYPE_KEYS]
        rest = lines[fm[1] + 1:]
    else:
        props, rest = [], lines
    if t.key != DEFAULT_TYPE:
        props = [f"tipo: {t.key}"] + props
    head = ["---", *props, "---"] if props else []
    out = head + rest
    return "\n".join(out).rstrip("\n") + "\n"


def _norm(text: str) -> str:
    text = unicodedata.normalize("NFKD", text or "").encode("ascii", "ignore").decode("ascii").lower()
    return re.sub(r"\s+", " ", text).strip()


def estimate_tokens(text: str) -> int:
    """Stima grossolana: circa 4 caratteri per token."""
    return math.ceil(len(text or "") / 4)


def section_key(heading: str) -> str | None:
    h = _norm(heading).strip("#: ")
    for key, it, en, starts in SECTIONS:
        if h in (_norm(it), _norm(en)) or any(h.startswith(s) for s in starts):
            return key
    return None


def section_title(key: str) -> str:
    for k, it, en, _ in SECTIONS:
        if k == key:
            return en if current() == "en" else it
    return key


# ------------------------------------------------------------------ PROJECT.md
@dataclass
class Doc:
    preamble: list[str] = field(default_factory=list)
    sections: list[list] = field(default_factory=list)  # [titolo, [righe]]

    def find(self, key: str | None, name: str = "") -> list | None:
        for sec in self.sections:
            if (key and section_key(sec[0]) == key) or (not key and _norm(sec[0]) == _norm(name)):
                return sec
        return None

    def add_section(self, title: str) -> list:
        sec = [title, []]
        private = self.find("private")
        self.sections.insert(self.sections.index(private) if private else len(self.sections), sec)
        return sec


def parse(text: str) -> Doc:
    doc = Doc()
    target = doc.preamble
    for line in (text or "").splitlines():
        if line.startswith("## "):
            sec = [line[3:].strip(), []]
            doc.sections.append(sec)
            target = sec[1]
        else:
            target.append(line)
    return doc


def render(doc: Doc) -> str:
    out = list(doc.preamble)
    while out and not out[-1].strip():
        out.pop()
    for title, lines in doc.sections:
        body = list(lines)
        while body and not body[0].strip():
            body.pop(0)
        while body and not body[-1].strip():
            body.pop()
        out += ["", f"## {title}"] + body
    return "\n".join(out).strip("\n") + "\n"


def title_of(text: str) -> str:
    for line in (text or "").splitlines():
        if line.startswith("# "):
            return line[2:].strip()
    return ""


def strip_private(text: str) -> str:
    """PROJECT.md senza la sezione «Solo per me»: è quello che può uscire verso un'IA."""
    doc = parse(text)
    doc.sections = [s for s in doc.sections if section_key(s[0]) != "private"]
    return render(doc)


def type_sections(kind: str | None) -> list[str]:
    """Titoli (tradotti) delle sezioni in più del tipo."""
    return [tr(s) for s in get_type(kind).sections]


def _all_headings(kind: str | None) -> list[str]:
    """Le sezioni di PROJECT.md di un tipo, nell'ordine del modello, senza «Solo per me»."""
    out = [section_title("goal"), section_title("context"), *type_sections(kind)]
    return out + [section_title(k) for k in ("decisions", "status", "next", "refs")]


def template(name: str, goal: str = "", context: str = "", kind: str | None = None) -> str:
    def title(key):
        return section_title(key)
    lines = [f"# {name.strip()}", "", f"## {title('goal')}", goal.strip() or "-", "",
             f"## {title('context')}", context.strip() or "-", ""]
    for sec in type_sections(kind):
        lines += [f"## {sec}", ""]
    lines += [f"## {title('decisions')}", "",
              f"## {title('status')}", tr("Appena creato."), "", f"## {title('next')}", "",
              f"## {title('refs')}", "", f"## {title('private')}", ""]
    text = "\n".join(lines)
    return with_type(text, kind) if get_type(kind).key != DEFAULT_TYPE else text


def add_type_sections(text: str, kind: str | None) -> str:
    """Un riepilogo incollato (o un progetto a cui si cambia tipo): mette il tipo nelle proprietà e aggiunge le
    sezioni del tipo che mancano, prima di «Decisioni in vigore». Le sezioni che ci sono già non si toccano."""
    if get_type(kind).key != DEFAULT_TYPE or project_type(text).key != DEFAULT_TYPE:
        text = with_type(text, kind)
    doc = parse(text)
    anchor = doc.find("decisions") or doc.find("status")
    for sec in type_sections(kind):
        if doc.find(None, sec) is None:
            new = [sec, []]
            if anchor is not None:
                doc.sections.insert(doc.sections.index(anchor), new)
            else:
                doc.add_section(sec)
    return render(doc)


def import_request(kind: str | None = None) -> str:
    """Richiesta da copiare in un'altra IA (o in un Project di Claude) per avere il contesto già nel formato."""
    heads = ", ".join(_all_headings(kind))
    return tr("Riassumi questo progetto per Helpix in un file Markdown breve (massimo circa 800 parole), con «# nome del "
              "progetto» in cima e queste sezioni «## »: {heads}. Nelle decisioni scrivi solo quelle ancora valide, "
              "una per riga con la data (AAAA-MM-GG). Niente dettagli superati.").format(heads=heads)


def _headings_of(project_text: str) -> list[str]:
    """Le sezioni che ha davvero PROJECT.md (meno «Solo per me»); per un file senza sezioni, quelle del modello."""
    heads = [s[0] for s in parse(project_text).sections if section_key(s[0]) != "private"]
    return heads or _all_headings(project_type(project_text).key)


def type_line(project_text: str) -> str:
    """La riga sul tipo di progetto per l'IA («Tipo di progetto: Ricetta / cucina. …»); vuota per Generico."""
    t = project_type(project_text)
    if t.key == DEFAULT_TYPE:
        return ""
    return tr("Tipo di progetto: {name}. {hint}").format(name=tr(t.name), hint=tr(t.hint))


# ------------------------------------------------------------------ contesto per l'IA
def recent_index_lines(index_text: str, n: int = RECENT_NOTES) -> list[str]:
    lines = [ln.strip() for ln in (index_text or "").splitlines() if ln.strip().startswith("- ")]
    return lines[-n:]


def context_text(name: str, project_text: str, index_text: str, *, for_chat: bool = True,
                 agent_cmds: tuple[str, str] | None = None, focus: str | None = None) -> str:
    """Testo da dare all'IA all'apertura del progetto (mai la sezione «Solo per me»)."""
    body = without_front_matter(strip_private(project_text)).strip()
    recent = recent_index_lines(index_text)
    parts = [tr("Sto lavorando al progetto «{name}» con Helpix. Qui sotto c'è lo stato attuale del progetto "
                "(PROJECT.md): riparti da qui, senza rifare quello che è già deciso o fatto.").format(name=name)]
    kind = type_line(project_text)
    if kind:
        parts.append(kind)
    parts += ["", body, "", "## " + tr("Ultime note")]
    parts += recent or [tr("(nessuna nota ancora)")]
    parts.append("")
    if agent_cmds:
        parts.append(tr("Le note più vecchie sono nell'archivio del progetto. Per leggerne una esegui `{cat}`; per "
                        "cercare `{search}`. Leggile solo quando servono.").format(cat=agent_cmds[0],
                                                                                 search=agent_cmds[1]))
    else:
        parts.append(tr("Le note più vecchie sono in un archivio. Se te ne serve una, scrivi su una riga da sola "
                        "`{marker}: titolo della nota` e te la passerò. Non inventare il contenuto delle note che "
                        "non hai.").format(marker=NOTE_MARKER))
    if focus:   # «Riprendi con l'IA da qui» dal Grafo
        parts += ["", focus]
    if for_chat:
        parts.append(tr("Rispondi in una riga che hai il contesto, poi aspetta la mia domanda."))
    return "\n".join(parts).strip() + "\n"


def _format_rules(today: str, project_text: str = "") -> str:
    heads = ", ".join(_headings_of(project_text))
    return tr("""- una riga «NOTA: » con un titolo breve per questa sessione;
- da 2 a 8 righe su cosa abbiamo fatto, risultati, problemi aperti;
- una riga «MODIFICHE:» e, sotto, solo le modifiche a PROJECT.md, una per riga:
  + Sezione: riga da aggiungere
  - Sezione: riga da togliere, scritta com'è adesso
  ~ Sezione: riga com'è adesso => riga nuova
  = Sezione: nuovo testo dell'intera sezione
Sezioni: {heads}. Non toccare «{private}».
Le decisioni nuove iniziano con la data di oggi ({today}); una decisione che ne sostituisce un'altra si scrive con ~.
Le cose da fare hanno la casella: «[ ] cosa» aperta, «[x] cosa» fatta. Quando una è fatta non toglierla: ~ Sezione: [ ] cosa => [x] cosa.
Aggiorna sempre lo Stato. Se non cambia niente, scrivi solo la NOTA e il testo.""").format(
        heads=heads, private=section_title("private"), today=today)


def update_request(project_text: str, *, today: str | None = None, for_agent: bool = False) -> str:
    """Richiesta all'IA del blocco HELPIX-PROJECT (solo le modifiche, più la nota della sessione).

    Niente blocchi di codice nella richiesta: Helpix cerca nella pagina il blocco che inizia con il marcatore e
    la richiesta stessa non deve sembrare una risposta."""
    today = today or time.strftime("%Y-%m-%d")
    rules = _format_rules(today, project_text)
    if for_agent:
        return tr("Aggiorniamo il file del progetto per Helpix. PROJECT.md attuale è nelle tue istruzioni. Scrivi il "
                  "file {file} (sovrascrivilo), senza blocchi di codice: la prima riga dev'essere {marker}, poi:\n"
                  "{rules}").format(file=AGENT_FILE, marker=PROJECT_MARKER, rules=rules)
    return tr("Aggiorniamo il file del progetto per Helpix. PROJECT.md adesso è così:\n\n<<<\n{text}>>>\n\n"
              "Rispondi con UN SOLO blocco di codice. La prima riga del blocco dev'essere {marker}, poi:\n"
              "{rules}").format(text=strip_private(project_text), marker=PROJECT_MARKER, rules=rules)


def compact_request(project_text: str, *, for_agent: bool = False) -> str:
    tokens = estimate_tokens(strip_private(project_text))
    where = (tr("Scrivi il file {file} (sovrascrivilo), senza blocchi di codice").format(file=AGENT_FILE) if for_agent
             else tr("Rispondi con UN SOLO blocco di codice"))
    text = "" if for_agent else "\n\n<<<\n" + strip_private(project_text) + ">>>"
    return tr("Il file del progetto per Helpix è diventato lungo (circa {tokens} token).{text}\n\nRiscrivilo più "
              "corto (al massimo circa {limit} token) senza perdere decisioni in vigore, vincoli e stato: accorpa, "
              "togli i dettagli superati o che stanno già nelle note. {where}: prima riga {marker}, seconda riga "
              "COMPLETO, poi il nuovo PROJECT.md intero (stesse sezioni, «# titolo» in cima). Non includere «{private}»."
              ).format(tokens=tokens, text=text, limit=TOKEN_LIMIT, where=where, marker=PROJECT_MARKER,
                       private=section_title("private"))


# ------------------------------------------------------------------ lettura del blocco HELPIX-PROJECT
@dataclass
class Update:
    title: str = ""
    body: str = ""
    ops: list[tuple[str, str, str]] = field(default_factory=list)  # (simbolo, sezione, testo)
    full_text: str | None = None  # «COMPLETO»: PROJECT.md intero (compattazione)


_OP = re.compile(r"^\s*([+\-~=])\s*([^:]{2,60}?)\s*:\s*(.*)$")
_CHANGES = re.compile(r"^\s*(modifiche|changes)\s*:?\s*$", re.I)
_NOTE = re.compile(r"^\s*(nota|note)\s*:\s*(.*)$", re.I)


def parse_update(text: str) -> Update | None:
    """Il blocco HELPIX-PROJECT scritto dall'IA (risposta, file dell'agente o testo copiato), o None."""
    if not text or PROJECT_MARKER not in text:
        return None
    # il marcatore su una riga da solo: nella richiesta (copiata per sbaglio) sta in mezzo a una frase
    all_lines = text.replace("﻿", "").splitlines()  # BOM di un file scritto su Windows
    start = next((i for i, ln in enumerate(all_lines) if ln.strip().strip("`").strip() == PROJECT_MARKER), None)
    if start is None:
        return None
    body = "\n".join(all_lines[start + 1:]).split("```")[0]
    lines = body.splitlines()
    while lines and not lines[0].strip():
        lines.pop(0)
    if not lines:
        return None
    if lines[0].strip().upper() in ("COMPLETO", "FULL", "COMPLETE"):
        full = "\n".join(lines[1:]).strip("\n")
        return Update(full_text=full + "\n") if full.strip() else None
    up = Update()
    note: list[str] = []
    in_ops = False
    for line in lines:
        if not in_ops:
            m = _NOTE.match(line)
            if m and not up.title:
                up.title = m.group(2).strip()
                continue
            if _CHANGES.match(line):
                in_ops = True
                continue
            note.append(line)
            continue
        m = _OP.match(line)
        # dopo «= Sezione:» le righe di un elenco («- passo: dettaglio») sono il testo della sezione, non modifiche
        if m and up.ops and up.ops[-1][0] == "=" and section_key(m.group(2)) is None:
            m = None
        if m:
            up.ops.append((m.group(1), m.group(2).strip(), m.group(3).strip()))
        elif line.strip() and up.ops:  # continuazione (per «=» su più righe)
            sym, sec, txt = up.ops[-1]
            up.ops[-1] = (sym, sec, (txt + "\n" + line.rstrip()).strip("\n"))
    up.body = "\n".join(note).strip()
    if "<" in up.title and ">" in up.title:  # la richiesta copiata per sbaglio, non una risposta
        return None
    return up if (up.title or up.body or up.ops) else None


def _clean_line(line: str) -> str:
    t = re.sub(r"^\s*(?:[-*•]|\d+[.)])\s+", "", line or "").strip()
    t = _CHECK.sub("", t)   # «[ ] cosa» e «[x] cosa» valgono come «cosa» quando si cerca la riga
    return _DATE.sub("", t).strip(" -–—:")


def _matches(target: str, line: str) -> bool:
    a, b = _norm(_clean_line(target)).strip(" ."), _norm(_clean_line(line)).strip(" .")
    if not a or not b:
        return False
    if a == b or (len(a) >= 8 and a in b):
        return True
    return SequenceMatcher(None, a, b).ratio() >= 0.85


def _bullet(text: str, key: str | None, today: str) -> str:
    t = text.strip()
    if re.match(r"^\s*(?:[-*•]|\d+[.)])\s+", t):
        t = re.sub(r"^\s*[*•]\s+", "- ", t)
        inner = t[2:].strip() if t.startswith("- ") else t
    else:
        inner = t
        t = "- " + t
    if key == "decisions" and not _DATE.match(inner):
        t = f"- {today} {inner}"
    return t


@dataclass
class Result:
    text: str
    applied: list[str] = field(default_factory=list)
    warnings: list[str] = field(default_factory=list)
    superseded: list[tuple[str, str]] = field(default_factory=list)
    added: list[str] = field(default_factory=list)   # decisioni nuove (senza data), per la nota e il Grafo


def apply_update(project_text: str, update: Update, today: str | None = None) -> Result:
    """Applica le modifiche a PROJECT.md. «Solo per me» non si tocca; le modifiche che non trovano la riga finiscono
    negli avvisi (l'utente le vede nell'anteprima)."""
    today = today or time.strftime("%Y-%m-%d")
    if update.full_text is not None:
        return _apply_full(project_text, update.full_text)
    doc = parse(project_text)
    res = Result("")
    for sym, sec_name, payload in update.ops:
        key = section_key(sec_name)
        label = section_title(key) if key else sec_name
        if key == "private":
            res.warnings.append(tr("Ignorata (sezione «{s}»): {t}").format(s=label, t=payload))
            continue
        sec = doc.find(key, sec_name)
        if sec is None:
            if sym in "+=":
                sec = doc.add_section(section_title(key) if key else sec_name.strip())
            else:
                res.warnings.append(tr("Sezione «{s}» non trovata: {t}").format(s=label, t=payload))
                continue
        lines = sec[1]
        if sym == "=":
            sec[1] = [""] + payload.splitlines()
            res.applied.append(tr("«{s}» riscritta").format(s=label))
        elif sym == "+":
            new = _bullet(payload, key, today)
            if any(_matches(new, ln) for ln in lines if ln.strip()):
                res.warnings.append(tr("Già presente in «{s}»: {t}").format(s=label, t=payload))
                continue
            # i segnaposto del modello («-») spariscono alla prima riga vera
            sec[1] = [ln for ln in lines if ln.strip() not in ("-", "- ")]
            while sec[1] and not sec[1][-1].strip():
                sec[1].pop()
            sec[1].append(new)
            if key == "decisions":
                res.added.append(_clean_line(new))
            res.applied.append(tr("Aggiunta in «{s}»: {t}").format(s=label, t=_clean_line(new)))
        elif sym == "-":
            idx = next((i for i, ln in enumerate(lines) if ln.strip() and _matches(payload, ln)), None)
            if idx is None:
                res.warnings.append(tr("Riga da togliere non trovata in «{s}»: {t}").format(s=label, t=payload))
                continue
            removed = lines.pop(idx)
            res.applied.append(tr("Tolta da «{s}»: {t}").format(s=label, t=_clean_line(removed)))
        elif sym == "~":
            parts = re.split(r"\s*(?:=>|→|->)\s*", payload, maxsplit=1)
            if len(parts) != 2 or not parts[1].strip():
                res.warnings.append(tr("Sostituzione senza «=>»: {t}").format(t=payload))
                continue
            old, new_text = parts
            idx = next((i for i, ln in enumerate(lines) if ln.strip() and _matches(old, ln)), None)
            new = _bullet(new_text, key, today)
            if idx is None:
                res.warnings.append(tr("Riga da sostituire non trovata in «{s}»: {t}").format(s=label, t=old))
                continue
            before = lines[idx]
            lines[idx] = before[:len(before) - len(before.lstrip())] + new   # il rientro (sotto-ramo) resta
            if key == "decisions":
                res.superseded.append((_clean_line(before), _clean_line(new)))
            res.applied.append(tr("Sostituita in «{s}»: {a} → {b}").format(s=label, a=_clean_line(before),
                                                                          b=_clean_line(new)))
    res.text = render(doc)
    return res


def _apply_full(old_text: str, new_text: str) -> Result:
    kind = project_type(old_text).key
    if kind != DEFAULT_TYPE and project_type(new_text).key == DEFAULT_TYPE:
        new_text = with_type(new_text, kind)   # l'IA ha tolto le proprietà in cima: il tipo resta
    new = parse(new_text)
    new.sections = [s for s in new.sections if section_key(s[0]) != "private"]
    if not any(ln.startswith("# ") for ln in new.preamble):
        fm = _front_matter(new.preamble)
        at = fm[1] + 1 if fm else 0     # il titolo va dopo le proprietà, che devono restare in cima
        new.preamble[at:at] = ([""] if fm else []) + [f"# {title_of(old_text) or 'Progetto'}", ""]
    private = parse(old_text).find("private")
    new.sections.append(private if private else [section_title("private"), []])
    text = render(new)
    return Result(text, applied=[tr("PROJECT.md riscritto più corto: da circa {a} a circa {b} token").format(
        a=estimate_tokens(strip_private(old_text)), b=estimate_tokens(strip_private(text)))])


# ------------------------------------------------------------------ note
def note_text(title: str, body: str, source: str, superseded=(), warnings=(), date: str | None = None,
              added=()) -> str:
    date = date or time.strftime("%Y-%m-%d")
    out = [f"# {title.strip() or tr('Sessione')}", "", f"_{date} · {source}_", "", body.strip() or "-"]
    if added:   # così il Grafo sa in quale sessione è nata ogni decisione
        out += ["", "## " + tr("Decisioni prese")]
        out += [f"- {d}" for d in added]
    if superseded:
        out += ["", "## " + tr("Decisioni superate")]
        out += [f"- {a} → {b}" for a, b in superseded]
    if warnings:
        out += ["", "## " + tr("Modifiche non applicate")]
        out += [f"- {w}" for w in warnings]
    return "\n".join(out).rstrip() + "\n"


# ------------------------------------------------------------------ decisioni (per il Grafo)
def decision_key(text: str) -> str:
    """Chiave per riconoscere la stessa decisione scritta in posti diversi (data, elenco e maiuscole non contano)."""
    return _norm(_clean_line(text)).strip(" .")


def decisions_in_force(project_text: str) -> list[tuple[str, str]]:
    """(data, testo) delle righe di «Decisioni in vigore»; data vuota se non c'è."""
    sec = parse(project_text).find("decisions")
    out = []
    for ln in (sec[1] if sec else []):
        t = re.sub(r"^\s*(?:[-*•]|\d+[.)])\s+", "", ln).strip()
        if not t or t in ("-",):
            continue
        m = _DATE.match(t)
        out.append((m.group(0) if m else "", _clean_line(t)))
    return out


# ------------------------------------------------------------------ albero dei punti (vista Grafo)
_CHECK = re.compile(r"^\[([ xX])\]\s*")
_ITEM = re.compile(r"^(?P<indent>[ \t]*)(?:[-*+]|\d+[.)])\s+(?P<rest>.*)$")
# sezioni che non diventano rami: sono il racconto del progetto, non cose da fare
_NOT_BRANCH = {"goal", "context", "decisions", "status", "refs", "private"}


@dataclass
class TreeItem:
    """Un punto del grafo: una riga d'elenco di PROJECT.md, con le righe rientrate sotto come figli.

    `checked` è la casella della riga («- [x]»); un punto con figli è fatto quando lo sono tutti i figli (o quando
    ha la sua casella spuntata)."""
    text: str
    checked: bool
    line: int                       # numero di riga (da 0) in PROJECT.md, per «Segna come fatto»
    path: str                       # chiave stabile («Funzioni/Vault/Grafo ad albero») per ricordare cosa è aperto
    children: list["TreeItem"] = field(default_factory=list)
    has_box: bool = True

    @property
    def done(self) -> bool:
        if self.checked:
            return True
        return bool(self.children) and all(c.done for c in self.children)

    def leaves(self) -> list["TreeItem"]:
        if not self.children:
            return [self]
        out = []
        for c in self.children:
            out += c.leaves()
        return out

    def counts(self) -> tuple[int, int]:
        """(fatti, totale) contando i punti senza figli."""
        if self.checked and self.children:
            n = len(self.leaves())
            return n, n
        if not self.children:
            return (1 if self.checked else 0), 1
        done = total = 0
        for c in self.children:
            d, t = c.counts()
            done, total = done + d, total + t
        return done, total


@dataclass
class TreeBranch:
    title: str
    key: str | None                 # chiave della sezione di sempre («next») o None per quelle del tipo / dell'utente
    items: list[TreeItem] = field(default_factory=list)

    @property
    def path(self) -> str:
        return self.title

    def counts(self) -> tuple[int, int]:
        done = total = 0
        for it in self.items:
            d, t = it.counts()
            done, total = done + d, total + t
        return done, total

    @property
    def done(self) -> bool:
        d, t = self.counts()
        return t > 0 and d == t


@dataclass
class Tree:
    goal: str
    branches: list[TreeBranch] = field(default_factory=list)

    def counts(self) -> tuple[int, int]:
        done = total = 0
        for b in self.branches:
            d, t = b.counts()
            done, total = done + d, total + t
        return done, total

    def find(self, path: str) -> tuple[TreeBranch | None, list[TreeItem]]:
        """Il ramo e la catena di punti (dal primo livello a quello cercato) per una chiave `path`."""
        for b in self.branches:
            chain: list[TreeItem] = []

            def walk(items):
                for it in items:
                    chain.append(it)
                    if it.path == path or walk(it.children):
                        return True
                    chain.pop()
                return False
            if walk(b.items):
                return b, chain
        return None, []


def _indent_width(s: str) -> int:
    return len(s.expandtabs(4))


def project_tree(project_text: str) -> Tree:
    """L'albero del Grafo: l'obiettivo, poi un ramo per ogni sezione che ha cose da fare.

    È un ramo «Prossimi passi» (ogni riga è un punto: senza casella vale aperta) e ogni altra sezione che ha almeno
    una casella «- [ ]» / «- [x]» (quelle del tipo, o sezioni dell'utente). Le righe rientrate sotto una riga ne
    sono i figli: un sotto-ramo. Niente IA: solo il testo del file."""
    lines = (project_text or "").splitlines()
    goal_lines = section_lines(project_text, "goal")
    goal = next((g for g in goal_lines if g.strip() not in ("-", "")), "")
    branches: list[TreeBranch] = []
    cur: TreeBranch | None = None
    raw: list[tuple[int, int, str]] = []     # (riga, rientro, testo dopo il trattino) della sezione corrente

    def close():
        if cur is None:
            return
        has_box = any(_CHECK.match(t) for _, _, t in raw)
        if cur.key != "next" and not has_box:
            return
        stack: list[tuple[int, TreeItem]] = []
        seen: dict[str, int] = {}
        for ln, ind, t in raw:
            m = _CHECK.match(t)
            text = _CHECK.sub("", t).strip() if m else t.strip()
            if not text or text == "-":
                continue
            while stack and stack[-1][0] >= ind:
                stack.pop()
            parent = stack[-1][1] if stack else None
            base = (parent.path if parent else cur.title) + "/" + _norm(text)[:60]
            n = seen.get(base, 0)
            seen[base] = n + 1
            item = TreeItem(text, bool(m and m.group(1) in "xX"), ln, base + (f"#{n}" if n else ""),
                            has_box=bool(m))
            (parent.children if parent else cur.items).append(item)
            stack.append((ind, item))
        if cur.items:
            branches.append(cur)

    for i, line in enumerate(lines):
        if line.startswith("## "):
            close()
            title = line[3:].strip()
            key = section_key(title)
            cur = None if key in _NOT_BRANCH else TreeBranch(title, key)
            raw = []
            continue
        if cur is None:
            continue
        m = _ITEM.match(line)
        if m:
            raw.append((i, _indent_width(m.group("indent")), m.group("rest")))
        elif line.strip() and raw and _indent_width(line) > raw[-1][1]:
            ln, ind, t = raw[-1]
            raw[-1] = (ln, ind, t + " " + line.strip())   # seguito della riga precedente
    close()
    # «Prossimi passi» per ultimo, come nel file di sempre
    branches.sort(key=lambda b: b.key == "next")
    return Tree(goal, branches)


def set_done(project_text: str, line: int, done: bool = True) -> str:
    """PROJECT.md con la casella della riga `line` spuntata (o tolta). Una riga senza casella la riceve."""
    lines = (project_text or "").split("\n")
    if not 0 <= line < len(lines):
        raise IndexError(line)
    m = _ITEM.match(lines[line])
    if not m:
        raise ValueError(lines[line])
    rest = _CHECK.sub("", m.group("rest"))
    bullet = lines[line][len(m.group("indent")):].split(" ", 1)[0]
    lines[line] = f"{m.group('indent')}{bullet} [{'x' if done else ' '}] {rest}"
    return "\n".join(lines)


def focus_line(item_text: str, branch: str) -> str:
    """Per «Riprendi con l'IA da qui»: da quale punto si riparte."""
    return tr("Ripartiamo da questo punto: «{item}» (ramo {branch}).").format(item=item_text, branch=branch)


def section_lines(project_text: str, key: str) -> list[str]:
    """Righe non vuote di una sezione di PROJECT.md, senza il trattino dell'elenco."""
    sec = parse(project_text).find(key)
    out = []
    for ln in (sec[1] if sec else []):
        t = re.sub(r"^\s*(?:[-*•]|\d+[.)])\s+", "", ln).strip()
        if t and t != "-":
            out.append(t)
    return out


def note_decisions(note_text_: str) -> tuple[list[str], list[tuple[str, str]]]:
    """Dalla nota di una sessione: decisioni prese e coppie (superata, nuova)."""
    added, superseded = [], []
    where = None
    titles_added = {"decisioni prese", "decisions taken"}
    titles_sup = {"decisioni superate", "superseded decisions"}
    for ln in (note_text_ or "").splitlines():
        if ln.startswith("## "):
            h = _norm(ln[3:]).strip()
            where = "added" if h in titles_added else "sup" if h in titles_sup else None
            continue
        t = re.sub(r"^\s*[-*•]\s+", "", ln).strip()
        if not t or where is None:
            continue
        if where == "added":
            added.append(_clean_line(t))
        else:
            parts = re.split(r"\s*(?:→|=>|->)\s*", t, maxsplit=1)
            if len(parts) == 2:
                superseded.append((_clean_line(parts[0]), _clean_line(parts[1])))
    return added, superseded


def note_summary(body: str, limit: int = 120) -> str:
    text = " ".join((body or "").split())
    first = re.split(r"(?<=[.!?])\s", text, maxsplit=1)[0]
    return first if len(first) <= limit else first[: limit - 1].rstrip() + "…"


_NOTE_REQ = re.compile(r"^\s*[`*_>]*\s*(?:HELPIX-NOTA|HELPIX-NOTE)\s*[:：]\s*(.+?)\s*[`*_]*\s*$", re.M | re.I)


def parse_note_request(text: str) -> str | None:
    """Titolo della nota chiesta dall'IA con «HELPIX-NOTA: titolo» (testo copiato o risposta), o None."""
    if not text or not any(m in text.upper() for m in NOTE_MARKERS):
        return None
    m = _NOTE_REQ.search(text)
    if not m:
        return None
    title = m.group(1).strip().strip("«»\"'`").strip()
    if not title or title.lower().startswith(("titolo della nota", "title of the note")):
        return None
    return title[:200]


def note_paste(title: str, text: str) -> str:
    return tr("Ecco la nota «{title}» del progetto:\n\n{text}").format(title=title, text=text.strip()) + "\n"


# ------------------------------------------------------------------ «salva nel progetto X» scritto in chat
SAVE_COMMAND_MAX = 300      # oltre è un messaggio per l'IA, non una richiesta a Helpix
_SAVE_VERB = (r"(?:salva(?:lo|la|li|le|re|mi|melo|telo)?|salviamo|salvatelo|aggiorna(?:lo|la|re|mi)?|aggiorniamo"
              r"|save|update)")
_SAVE_CMD = re.compile(r"(?<![\w-])" + _SAVE_VERB + r"(?![\w-])(?P<mid>.{0,160}?)(?<![\w-])(?:progetto|project)"
                       r"(?![\w-])(?P<rest>.*)$", re.I)
_QUESTION_START = re.compile(r"^\W*(?:come|perch[eé]|cosa|dove|quando|quale|why|how|what|where|when|which)\b", re.I)
_CURRENT_WORDS = {"attivo", "attuale", "corrente", "aperto", "questo", "current", "active", "open", "this"}
# la parola subito prima di «progetto»: «salva nel progetto», «aggiorna il progetto», «save to the project»; non
# «salva una copia del file del progetto», che è una richiesta per l'IA
_INTO_WORDS = {"nel", "nello", "nella", "sul", "sullo", "sulla", "su", "al", "allo", "alla", "il", "lo", "in", "into",
               "to", "the", "my", "mio", "our", "nostro"} | _CURRENT_WORDS
_NAME_LEAD = re.compile(r"^(?:(?:che\s+si\s+)?chiamato|denominato|di\s+nome|named|called)\s+", re.I)
_QUOTED = re.compile(r"^[«\"“'`]([^»\"”'`]+)[»\"”'`]")


def parse_save_command(text: str) -> str | None:
    """Richiesta di salvataggio scritta nella chat principale, per Helpix e non per l'IA.

    «ok abbiamo finito, salva quello che abbiamo fatto nel progetto test» → "test" (quello che segue «progetto»: il
    nome si cerca con match_project, che toglie le parole in più); "" = il progetto aperto («salva nel progetto»,
    «aggiorna questo progetto»). None se non è una richiesta di salvataggio (anche le domande: «come salvo…»)."""
    t = " ".join((text or "").split())
    if not t or len(t) > SAVE_COMMAND_MAX or PROJECT_MARKER in t.upper() or _QUESTION_START.match(t):
        return None
    m = _SAVE_CMD.search(t)
    if not m:
        return None
    before = re.findall(r"\w+", m.group("mid").lower())   # «questo progetto», «the current project»
    if before and before[-1] not in _INTO_WORDS:
        return None
    rest = m.group("rest").strip(" \t:;,.!?")
    rest = _NAME_LEAD.sub("", rest)
    quoted = _QUOTED.match(rest)
    if quoted:
        return quoted.group(1).strip()[:120]
    rest = rest.strip("«»\"'`“” ").strip(" .,;:!?")
    first = rest.split()[0].lower().strip(".,;:!?") if rest else ""
    if not rest or first in _CURRENT_WORDS or (before and before[-1] in _CURRENT_WORDS):
        return ""
    return rest[:120]


# «crea progetto tommaso e salvalo»: il verbo, al massimo un articolo o «nuovo», poi «progetto» e il nome
_CREATE_CMD = re.compile(r"(?<![\w-])(?:crea(?:mi|re|te|lo)?|creiamo|create|make)(?![\w-])(?P<mid>(?:\s+\w+){0,2}?)\s+"
                         r"(?:progetto|project)(?![\w-])(?P<rest>.*)$", re.I)
_CREATE_START = re.compile(r"^\W*(?:nuovo|new)\s+(?:progetto|project)(?![\w-])(?P<rest>.*)$", re.I)
_CREATE_MID = {"un", "uno", "il", "lo", "nuovo", "a", "new", "the", "me", "mi", "ci"}
_SAVE_WORD = re.compile(r"(?<![\w-])(?:salva\w*|salviamo|save)(?![\w-])", re.I)
# dove finisce il nome: «tommaso e salvalo», «tommaso dentro helpix», «test con le ultime modifiche», punteggiatura
_NAME_END = re.compile(r"\s+(?:e|ed|and|dentro|in|su|sul|sulla|nel|nella|on|into|con|with|per|for|che|that)\s.*$"
                       r"|\s+(?:e|and)$|[,;:!?(].*$|\.(?:\s.*)?$", re.I)


def project_name_from(rest: str) -> str:
    """Il nome del progetto da una frase: «tommaso e salvalo» → «Tommaso», «"casa al mare"» → «casa al mare».
    Da confermare nella finestra (dove si può correggere)."""
    rest = _NAME_LEAD.sub("", (rest or "").strip(" \t:;,."))
    quoted = _QUOTED.match(rest)
    if quoted:   # tra virgolette: esattamente come scritto
        return " ".join(quoted.group(1).split())[:80]
    name = _NAME_END.sub("", rest.strip("«»\"'`“” ")).strip(" .,;:!?«»\"'`“”")
    name = " ".join(name.split())[:80]
    return name[:1].upper() + name[1:] if name and name == name.lower() else name


def parse_create_command(text: str):
    """«crea progetto tommaso e salvalo», «nuovo progetto Casa»: (nome, anche salvare la conversazione), o None.

    Il nome può essere "" («crea un nuovo progetto»). Anche «crea un progetto Django con login» passa di qui: la
    finestra di conferma offre «Invia all'IA», perché spesso è una richiesta per l'IA."""
    t = " ".join((text or "").split())
    if not t or len(t) > SAVE_COMMAND_MAX or PROJECT_MARKER in t.upper() or _QUESTION_START.match(t):
        return None
    m = _CREATE_START.match(t)
    if not m:
        m = _CREATE_CMD.search(t)
        if not m or any(w not in _CREATE_MID for w in m.group("mid").lower().split()):
            return None
    return project_name_from(m.group("rest")), bool(_SAVE_WORD.search(t))


def same_name(a: str, b: str) -> bool:
    """Lo stesso nome di progetto, a parte maiuscole, accenti, spazi e punteggiatura («Città» = «citta.»)."""
    def key(text):
        return " ".join(w for w in (w.strip(".-+") for w in re.findall(r"[\w.+-]+", _norm(text))) if w)
    return bool(key(a)) and key(a) == key(b)


def match_project(name: str, projects):
    """Il progetto (oggetto con .slug e .name) indicato all'inizio di `name`, o None.

    «test con le ultime modifiche» → il progetto «Test»: si prova la frase intera, poi una parola in meno alla volta;
    prima il nome esatto (maiuscole e accenti non contano, anche lo slug), poi l'inizio del nome se è uno solo."""
    def words_of(text: str) -> list[str]:   # «Test 2.» → test, 2 (il punto della frase non fa parte del nome)
        return [w for w in (w.strip(".-+") for w in re.findall(r"[\w.+-]+", _norm(text))) if w]

    words = words_of(name)[:10]
    if not words:
        return None
    projects = list(projects)
    names = [(p, " ".join(words_of(p.name))) for p in projects]
    for n in range(len(words), 0, -1):
        cand = " ".join(words[:n])
        hits = [p for p, nm in names if nm == cand or p.slug.lower() == cand.replace(" ", "-")]
        if len(hits) == 1:
            return hits[0]
    for n in range(len(words), 0, -1):
        cand = " ".join(words[:n])
        if len(cand) < 3:
            continue
        hits = [p for p, nm in names if nm.startswith(cand)]
        if len(hits) == 1:
            return hits[0]
    return None


# ------------------------------------------------------------------ bozza della sessione
def session_markdown(session) -> str:
    """Bozza della sessione: quello che è passato da Helpix (comandi, output, diagnosi, riepiloghi, note)."""
    def clip(t: str, n: int) -> str:
        t = (t or "").strip()
        return t if len(t) <= n else t[: n - 1].rstrip() + "…"

    when = time.strftime("%Y-%m-%d %H:%M")
    out = [f"# {tr('Bozza della sessione')} — {session.title}", "",
           f"_{tr('Aggiornata')}: {when} · {tr('task')} {session.id}_", ""]
    for m in session.messages:
        ts = time.strftime("%H:%M", time.localtime(m.ts))
        if m.kind == "output":
            out += [f"### {ts} · $ {m.meta.get('cmd', '')} ({tr('codice')} {m.meta.get('rc', '?')})", "```",
                    clip(m.meta.get("output", ""), 2000) or tr("(nessun output)"), "```", ""]
        elif m.kind == "diagnostics":
            out += [f"### {ts} · {tr('Diagnosi')}", "```", clip(m.text, 3000), "```", ""]
        elif m.kind == "summary":
            out += [f"### {ts} · {tr('Riepilogo')}", clip(m.text, 4000), ""]
        elif m.kind == "shot" or (m.images and m.kind == "chat" and not m.text.strip()):
            out += [f"- {ts} · {tr('Screenshot')}: " + ", ".join(p.rsplit('/', 1)[-1] for p in m.images)]
        elif m.role == "note" or m.kind == "note":
            out += [f"> {ts} · {clip(m.text, 300)}", ""]
        elif m.kind == "chat" and m.role in ("user", "assistant") and m.text.strip():
            who = tr("Utente") if m.role == "user" else tr("IA")
            out += [f"**{ts} · {who}:** {clip(m.text, 1500)}", ""]
    return "\n".join(out).rstrip() + "\n"
