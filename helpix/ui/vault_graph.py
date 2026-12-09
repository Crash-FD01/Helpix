# SPDX-FileCopyrightText: 2026 Crash
# SPDX-License-Identifier: GPL-3.0-or-later
"""Vista Grafo del pannello Vault: l'albero del progetto.

Da sinistra a destra: l'obiettivo, i rami (le sezioni con cose da fare: quelle del tipo di progetto, «Prossimi passi»
e ogni sezione con caselle «- [ ]»), i punti. Le righe rientrate sotto un punto sono un sotto-ramo. Punto fatto: spunta
verde; aperto: giallo. Un ramo con tutti i punti fatti si chiude ed è verde.

Si parte dall'essenziale: i rami con punti aperti sono aperti, quelli finiti chiusi; con «Solo aperti» i punti fatti
di ogni ramo si raccolgono in una riga «✓ N fatti». Un clic su un ramo lo apre o lo chiude (Helpix se lo ricorda per
ogni progetto); un clic su un punto apre a destra la scheda semplice, da cui si passa alla vista dettagliata.
Tutto viene da PROJECT.md e dalle note (`project.project_tree`, `Project.notes_mentioning`): niente IA, niente token.
"""
from __future__ import annotations

import hashlib
import html
from dataclasses import dataclass

from PySide6.QtCore import QPointF, QRectF, Qt, Signal
from PySide6.QtGui import QColor, QFont, QFontMetrics, QPainter, QPainterPath, QPen
from PySide6.QtWidgets import (QFrame, QGraphicsItem, QGraphicsObject, QGraphicsScene, QGraphicsView, QHBoxLayout,
                               QLabel, QPushButton, QScrollArea, QStackedWidget, QToolButton, QVBoxLayout, QWidget)

from .. import project as pj
from ..i18n import tr
from ..theme import C, mono_font

GOAL_W, GOAL_H = 170, 104
BR_W, BR_H = 220, 54
IT_W, ROW_H, ROW_STEP = 290, 34, 42
COL_GAP = 40
INDENT = 26
BRANCH_GAP = 22
BR_X = GOAL_W + COL_GAP
IT_X = BR_X + BR_W + COL_GAP
YELLOW, YELLOW_EDGE = "#F5B400", "#B07800"   # il «giallo» dei punti aperti, uguale nei due temi


def state_key(text: str) -> str:
    """Impronta di un ramo o di un punto per ricordare se è aperto: nelle impostazioni (in chiaro anche con il vault
    cifrato) non va mai il testo del progetto."""
    return hashlib.sha256(text.encode("utf-8")).hexdigest()[:16]


def _qc(key: str, alpha: float = 1.0) -> QColor:
    c = QColor(C[key])
    c.setAlphaF(alpha)
    return c


def _check(p: QPainter, center: QPointF, r: float):
    p.setPen(Qt.PenStyle.NoPen)
    p.setBrush(_qc("ok"))
    p.drawEllipse(center, r, r)
    pen = QPen(QColor(C["page"]), max(1.4, r / 4.5))
    pen.setCapStyle(Qt.PenCapStyle.RoundCap)
    pen.setJoinStyle(Qt.PenJoinStyle.RoundJoin)
    p.setPen(pen)
    path = QPainterPath(center + QPointF(-r * 0.45, 0.05 * r))
    path.lineTo(center + QPointF(-r * 0.12, r * 0.38))
    path.lineTo(center + QPointF(r * 0.48, -r * 0.32))
    p.setBrush(Qt.BrushStyle.NoBrush)
    p.drawPath(path)


def _dot(p: QPainter, center: QPointF, r: float):
    p.setPen(QPen(QColor(YELLOW_EDGE), 1.4))
    p.setBrush(QColor(YELLOW))
    p.drawEllipse(center, r - 0.7, r - 0.7)


def _chevron(p: QPainter, center: QPointF, open_: bool, color: QColor):
    pen = QPen(color, 1.6)
    pen.setCapStyle(Qt.PenCapStyle.RoundCap)
    pen.setJoinStyle(Qt.PenJoinStyle.RoundJoin)
    p.setPen(pen)
    p.setBrush(Qt.BrushStyle.NoBrush)
    path = QPainterPath()
    if open_:
        path.moveTo(center + QPointF(-4, -2))
        path.lineTo(center + QPointF(0, 2))
        path.lineTo(center + QPointF(4, -2))
    else:
        path.moveTo(center + QPointF(-2, -4))
        path.lineTo(center + QPointF(2, 0))
        path.lineTo(center + QPointF(-2, 4))
    p.drawPath(path)


@dataclass
class Row:
    kind: str                     # "item", "sub" (punto con figli), "done" (fatti raccolti)
    depth: int
    item: pj.TreeItem | None = None
    container: str = ""           # "done": ramo o sotto-ramo di cui raccoglie i fatti
    count: int = 0
    parent: int | None = None     # indice della riga «sub» da cui pende (None: dal ramo)
    y: float = 0.0


class _Box(QGraphicsObject):
    """Un rettangolo dell'albero: obiettivo, ramo, punto, sotto-ramo o riga dei fatti raccolti."""

    def __init__(self, view: "TreeView", kind: str, w: float, h: float, data=None, depth: int = 0):
        super().__init__()
        self.view, self.kind, self.w, self.h, self.data, self.depth = view, kind, w, h, data, depth
        self.container = ""
        self.hot = False
        self.setAcceptHoverEvents(kind != "goal")
        if kind != "goal":
            self.setCursor(Qt.CursorShape.PointingHandCursor)
        tip = {"branch": lambda: data.title, "item": lambda: data.text, "sub": lambda: data.text}.get(kind)
        if tip:
            self.setToolTip(tip())

    def boundingRect(self) -> QRectF:  # noqa: N802
        return QRectF(-3, -3, self.w + 6, self.h + 6)

    def rect(self) -> QRectF:
        return QRectF(0, 0, self.w, self.h)

    # -------------------------------------------------------------- disegno
    def paint(self, p: QPainter, _opt, _w=None):
        p.setRenderHint(QPainter.RenderHint.Antialiasing)
        base = QFont(self.view.font())
        getattr(self, "_paint_" + self.kind)(p, self.rect(), base)

    @staticmethod
    def _text(p, rect: QRectF, text: str, font: QFont, color: QColor):
        p.setFont(font)
        p.setPen(color)
        el = QFontMetrics(font).elidedText(text, Qt.TextElideMode.ElideRight, int(rect.width()))
        p.drawText(rect, int(Qt.AlignmentFlag.AlignVCenter | Qt.AlignmentFlag.AlignLeft), el)

    @staticmethod
    def _count(p, r: QRectF, num: str, base: QFont, top: float = 0, height: float | None = None) -> float:
        w = QFontMetrics(base).horizontalAdvance(num) + 4
        p.setFont(base)
        p.setPen(_qc("secondary"))
        p.drawText(QRectF(r.width() - 10 - w, top, w, height if height is not None else r.height()),
                   int(Qt.AlignmentFlag.AlignRight | Qt.AlignmentFlag.AlignVCenter), num)
        return w

    def _paint_goal(self, p, r, base):
        p.setPen(Qt.PenStyle.NoPen)
        p.setBrush(_qc("accentBg"))
        p.drawRoundedRect(r, 12, 12)
        small = QFont(base)
        small.setPointSizeF(max(7.5, base.pointSizeF() - 1.5))
        small.setBold(True)
        p.setFont(small)
        p.setPen(QColor("#FFFFFF"))
        p.drawText(r.adjusted(12, 10, -12, 0), int(Qt.AlignmentFlag.AlignTop | Qt.AlignmentFlag.AlignLeft),
                   tr("OBIETTIVO"))
        bold = QFont(base)
        bold.setBold(True)
        p.setFont(bold)
        text = self.data or tr("(scrivilo in PROJECT.md, sezione Obiettivo)")
        fm = QFontMetrics(bold)
        area = r.adjusted(12, 14 + QFontMetrics(small).height(), -12, -8)
        lines, cur = [], ""
        for w in text.split():
            t = (cur + " " + w).strip()
            if not cur or fm.horizontalAdvance(t) <= area.width():
                cur = t
            else:
                lines.append(cur)
                cur = w
        lines.append(cur)
        maxl = max(1, int(area.height() // fm.lineSpacing()))
        if len(lines) > maxl:
            lines = lines[:maxl]
            lines[-1] = lines[-1] + " …"
        y = area.top()
        for ln in lines:
            el = fm.elidedText(ln, Qt.TextElideMode.ElideRight, int(area.width()))
            p.drawText(QRectF(area.left(), y, area.width(), fm.lineSpacing()),
                       int(Qt.AlignmentFlag.AlignLeft | Qt.AlignmentFlag.AlignVCenter), el)
            y += fm.lineSpacing()

    def _paint_branch(self, p, r, base):
        b: pj.TreeBranch = self.data
        done, total = b.counts()
        open_ = self.view.is_open(b.path)
        if b.done:
            p.setPen(QPen(_qc("ok") if self.hot else _qc("ok", 0.55), 1.0))
            p.setBrush(_qc("okBg"))
        else:
            p.setPen(QPen(_qc("accent") if self.hot else _qc("border"), 1.6 if self.hot else 1.0))
            p.setBrush(_qc("panel"))
        p.drawRoundedRect(r.adjusted(0.5, 0.5, -0.5, -0.5), 10, 10)
        _chevron(p, QPointF(16, 18), open_, _qc("ok") if b.done else _qc("secondary"))
        bold = QFont(base)
        bold.setBold(True)
        num = f"{done}/{total}"
        if b.done:
            self._text(p, QRectF(28, 6, r.width() - 60, 22), b.title, bold, _qc("okText"))
            self._text(p, QRectF(28, 26, r.width() - 60, 20), tr("Ramo chiuso · {n}").format(n=num), base,
                       _qc("okText"))
            _check(p, QPointF(r.width() - 18, r.height() / 2), 9)
            return
        nw = self._count(p, r, num, base, 7, 22)
        self._text(p, QRectF(28, 7, r.width() - 44 - nw, 22), b.title, bold, _qc("text"))
        bar = QRectF(12, r.height() - 14, r.width() - 24, 4)
        p.setPen(Qt.PenStyle.NoPen)
        p.setBrush(_qc("warnBg"))
        p.drawRoundedRect(bar, 2, 2)
        if total and done:
            p.setBrush(_qc("ok"))
            p.drawRoundedRect(QRectF(bar.left(), bar.top(), bar.width() * done / total, bar.height()), 2, 2)

    def _paint_item(self, p, r, base):
        it: pj.TreeItem = self.data
        sel = self.view.selected == it.path
        p.setBrush(_qc("okBg") if it.done else _qc("warnBg"))
        if sel:
            p.setPen(QPen(_qc("accent"), 2.0))
        elif self.hot:
            p.setPen(QPen(_qc("accent", 0.6), 1.2))
        else:
            p.setPen(Qt.PenStyle.NoPen)
        p.drawRoundedRect(r.adjusted(1, 1, -1, -1), 8, 8)
        c = QPointF(18, r.height() / 2)
        if it.done:
            _check(p, c, 8)
        else:
            _dot(p, c, 8)
        f = QFont(base)
        f.setBold(sel)
        self._text(p, QRectF(34, 0, r.width() - 44, r.height()), it.text, f,
                   _qc("okText") if it.done else _qc("warnText"))

    def _paint_sub(self, p, r, base):
        it: pj.TreeItem = self.data
        sel = self.view.selected == it.path
        done, total = it.counts()
        p.setBrush(_qc("okBg") if it.done else _qc("panel"))
        border = _qc("ok", 0.55) if it.done else _qc("border")
        if sel:
            p.setPen(QPen(_qc("accent"), 2.0))
        else:
            p.setPen(QPen(_qc("accent", 0.6) if self.hot else border, 1.0))
        p.drawRoundedRect(r.adjusted(1, 1, -1, -1), 8, 8)
        _chevron(p, QPointF(16, r.height() / 2), self.view.is_open(it.path),
                 _qc("ok") if it.done else _qc("secondary"))
        nw = self._count(p, r, f"{done}/{total}", base)
        bold = QFont(base)
        bold.setBold(True)
        self._text(p, QRectF(30, 0, r.width() - 44 - nw, r.height()), it.text, bold,
                   _qc("okText") if it.done else _qc("text"))

    def _paint_done(self, p, r, base):
        pen = QPen(_qc("ok") if self.hot else _qc("ok", 0.6), 1.0)
        pen.setStyle(Qt.PenStyle.DashLine)
        p.setPen(pen)
        p.setBrush(_qc("page"))
        p.drawRoundedRect(r.adjusted(1, 1, -1, -1), 8, 8)
        _check(p, QPointF(18, r.height() / 2), 8)
        n = self.data
        label = tr("1 fatto") if n == 1 else tr("{n} fatti").format(n=n)
        self._text(p, QRectF(34, 0, r.width() - 110, r.height()), label, base, _qc("okText"))
        bold = QFont(base)
        bold.setBold(True)
        p.setFont(bold)
        p.setPen(_qc("okText"))
        p.drawText(QRectF(r.width() - 90, 0, 80, r.height()),
                   int(Qt.AlignmentFlag.AlignRight | Qt.AlignmentFlag.AlignVCenter), tr("Mostra"))

    # -------------------------------------------------------------- mouse
    def hoverEnterEvent(self, ev):  # noqa: N802
        self.hot = True
        self.update()

    def hoverLeaveEvent(self, ev):  # noqa: N802
        self.hot = False
        self.update()

    def mousePressEvent(self, ev):  # noqa: N802
        if ev.button() == Qt.MouseButton.LeftButton and self.kind != "goal":
            ev.accept()
        else:
            super().mousePressEvent(ev)

    def mouseReleaseEvent(self, ev):  # noqa: N802
        if ev.button() == Qt.MouseButton.LeftButton and self.rect().contains(ev.pos()):
            self.view.box_clicked(self, ev.pos())
            return
        super().mouseReleaseEvent(ev)

    def mouseDoubleClickEvent(self, ev):  # noqa: N802
        if self.kind == "sub" and ev.pos().x() >= 30:
            self.view.toggle(self.data.path)
            return
        super().mouseDoubleClickEvent(ev)


class _Lines(QGraphicsItem):
    """I collegamenti, disegnati tutti insieme: tratti orizzontali e verticali ad angolo retto."""

    def __init__(self):
        super().__init__()
        self.segs: list[tuple[QPointF, QPointF, bool]] = []   # (da, a, verde)
        self._rect = QRectF()
        self.setZValue(-1)

    def add(self, a: QPointF, b: QPointF, green: bool = False):
        self.prepareGeometryChange()
        self.segs.append((a, b, green))
        self._rect = self._rect.united(QRectF(a, b).normalized().adjusted(-2, -2, 2, 2))

    def boundingRect(self) -> QRectF:  # noqa: N802
        return self._rect

    def paint(self, p: QPainter, _opt, _w=None):
        for a, b, green in self.segs:
            p.setPen(QPen(_qc("ok") if green else _qc("border"), 1.6))
            p.drawLine(a, b)


class TreeView(QGraphicsView):
    """Il disegno dell'albero. Rotella: scorre; Ctrl + rotella: zoom; trascinando lo sfondo ci si sposta."""

    item_selected = Signal(str)        # percorso del punto scelto ("" = nessuno)
    state_changed = Signal()

    def __init__(self, parent=None):
        super().__init__(parent)
        self.setScene(QGraphicsScene(self))
        self.setRenderHint(QPainter.RenderHint.Antialiasing)
        self.setDragMode(QGraphicsView.DragMode.ScrollHandDrag)
        self.setAlignment(Qt.AlignmentFlag.AlignLeft | Qt.AlignmentFlag.AlignTop)
        self.setFrameShape(QFrame.Shape.NoFrame)
        self.tree: pj.Tree | None = None
        self.overrides: dict[str, bool] = {}   # percorso → aperto/chiuso scelto dall'utente
        self.saved: dict[str, bool] = {}       # impronta del percorso → aperto/chiuso, dalle impostazioni
        self.show_done: set[str] = set()       # contenitori di cui mostrare i fatti con «Solo aperti»
        self.only_open = True
        self.selected = ""
        self.boxes: dict[str, _Box] = {}       # percorso → rettangolo (rami e punti visibili)
        self.rows: list[Row] = []
        self._zoom = 1.0

    # -------------------------------------------------------------- stato
    def is_open(self, path: str) -> bool:
        if path in self.overrides:
            return self.overrides[path]
        h = state_key(path)
        if h in self.saved:
            return self.saved[h]
        node = self._node(path)
        return node is not None and not node.done   # di partenza: aperto se c'è ancora qualcosa da fare

    def _node(self, path: str):
        if self.tree is None or not path:
            return None
        for b in self.tree.branches:
            if b.path == path:
                return b
        _b, chain = self.tree.find(path)
        return chain[-1] if chain else None

    def toggle(self, path: str):
        self.overrides[path] = not self.is_open(path)
        self.rebuild()
        self.state_changed.emit()

    def set_all(self, open_: bool):
        if self.tree is None:
            return

        def walk(items):
            for it in items:
                if it.children:
                    self.overrides[it.path] = open_
                    walk(it.children)
        for b in self.tree.branches:
            self.overrides[b.path] = open_
            walk(b.items)
        if not open_:
            self.show_done.clear()
        self.rebuild()
        self.state_changed.emit()

    def set_only_open(self, on: bool):
        self.only_open = on
        self.show_done.clear()
        self.rebuild()
        self.state_changed.emit()

    def state(self) -> dict:
        """Da salvare nelle impostazioni: solo impronte, mai i nomi dei rami e dei punti."""
        merged = dict(self.saved)
        merged.update({state_key(k): v for k, v in self.overrides.items()})
        return {"open": sorted(k for k, v in merged.items() if v),
                "closed": sorted(k for k, v in merged.items() if not v),
                "only_open": self.only_open}

    def set_state(self, st: dict | None):
        st = st if isinstance(st, dict) else {}
        self.overrides = {}
        self.saved = {k: True for k in st.get("open", []) if isinstance(k, str)}
        self.saved.update({k: False for k in st.get("closed", []) if isinstance(k, str)})
        self.only_open = bool(st.get("only_open", True))

    # -------------------------------------------------------------- righe e disegno
    def _rows(self, items, depth: int, container: str, parent: int | None, out: list[Row]):
        hide = self.only_open and container not in self.show_done
        hidden = 0
        for it in items:
            if hide and it.done:
                hidden += 1
                continue
            if it.children:
                out.append(Row("sub", depth, it, parent=parent))
                if self.is_open(it.path):
                    self._rows(it.children, depth + 1, it.path, len(out) - 1, out)
            else:
                out.append(Row("item", depth, it, parent=parent))
        if hidden:
            out.append(Row("done", depth, None, container=container, count=hidden, parent=parent))

    def set_tree(self, tree: pj.Tree):
        self.tree = tree
        if self.selected and self._node(self.selected) is None:
            self.selected = ""
        self.rebuild()

    def rebuild(self):
        sc = self.scene()
        sc.clear()
        self.boxes = {}
        self.rows = []
        tree = self.tree
        if tree is None:
            return
        lines = _Lines()
        y = 0.0
        centers: list[tuple[float, bool]] = []
        for b in tree.branches:
            rows: list[Row] = []
            if self.is_open(b.path):
                self._rows(b.items, 0, b.path, None, rows)
            n = len(rows)
            span = n * ROW_STEP - (ROW_STEP - ROW_H) if n else 0
            h = max(span, BR_H)
            rows_top = y + (h - span) / 2
            br_top = y + (h - BR_H) / 2
            box = _Box(self, "branch", BR_W, BR_H, b)
            box.setPos(BR_X, br_top)
            sc.addItem(box)
            self.boxes[b.path] = box
            bc = br_top + BR_H / 2
            centers.append((bc, b.done))
            base = len(self.rows)
            for k, r in enumerate(rows):
                r.y = rows_top + k * ROW_STEP
                if r.parent is not None:
                    r.parent += base
                x = IT_X + r.depth * INDENT
                w = IT_W - r.depth * INDENT
                if r.kind == "done":
                    rb = _Box(self, "done", w, ROW_H, r.count, r.depth)
                    rb.container = r.container
                else:
                    rb = _Box(self, r.kind, w, ROW_H, r.item, r.depth)
                    self.boxes[r.item.path] = rb
                rb.setPos(x, r.y)
                sc.addItem(rb)
                self.rows.append(r)
            # collegamenti del ramo: ai punti di primo livello, poi dai sotto-rami ai loro figli
            first = [r for r in rows if r.depth == 0]
            if first:
                tx = IT_X - COL_GAP / 2
                lines.add(QPointF(BR_X + BR_W, bc), QPointF(tx, bc), b.done)
                ys = [r.y + ROW_H / 2 for r in first] + [bc]
                lines.add(QPointF(tx, min(ys)), QPointF(tx, max(ys)))
                for r in first:
                    green = r.kind == "done" or (r.item is not None and r.item.done)
                    lines.add(QPointF(tx, r.y + ROW_H / 2), QPointF(IT_X, r.y + ROW_H / 2), green)
            for idx in range(base, len(self.rows)):
                r = self.rows[idx]
                if r.parent is None:
                    continue
                par = self.rows[r.parent]
                lx = IT_X + par.depth * INDENT + 13
                cy = r.y + ROW_H / 2
                lines.add(QPointF(lx, par.y + ROW_H), QPointF(lx, cy))
                green = r.kind == "done" or (r.item is not None and r.item.done)
                lines.add(QPointF(lx, cy), QPointF(IT_X + r.depth * INDENT, cy), green)
            y += h + BRANCH_GAP
        # obiettivo e tronco
        if centers:
            top_c, bot_c = centers[0][0], centers[-1][0]
            gy = (top_c + bot_c) / 2 - GOAL_H / 2
        else:
            gy = 0
        goal = _Box(self, "goal", GOAL_W, GOAL_H, tree.goal)
        goal.setPos(0, gy)
        sc.addItem(goal)
        if centers:
            tx = BR_X - COL_GAP / 2
            gc = gy + GOAL_H / 2
            lines.add(QPointF(GOAL_W, gc), QPointF(tx, gc))
            lines.add(QPointF(tx, min(top_c, gc)), QPointF(tx, max(bot_c, gc)))
            for c, done in centers:
                lines.add(QPointF(tx, c), QPointF(BR_X, c), done)
        sc.addItem(lines)
        sc.setSceneRect(sc.itemsBoundingRect().adjusted(-24, -24, 24, 24))

    # -------------------------------------------------------------- clic
    def box_clicked(self, box: _Box, pos: QPointF):
        if box.kind == "branch":
            self.toggle(box.data.path)
        elif box.kind == "done":
            self.show_done.add(box.container)
            self.rebuild()
        elif box.kind == "sub" and pos.x() < 30:     # la freccetta: apre o chiude
            self.toggle(box.data.path)
        elif box.kind in ("item", "sub"):
            self.select(box.data.path)

    def select(self, path: str):
        self.selected = path
        for b in self.boxes.values():
            b.update()
        self.item_selected.emit(path)

    # -------------------------------------------------------------- zoom
    def zoom_by(self, factor: float):
        new = max(0.35, min(2.5, self._zoom * factor))
        f = new / self._zoom
        self._zoom = new
        self.scale(f, f)

    def wheelEvent(self, ev):  # noqa: N802
        if ev.modifiers() & Qt.KeyboardModifier.ControlModifier:
            self.zoom_by(1.15 if ev.angleDelta().y() > 0 else 1 / 1.15)
            ev.accept()
            return
        super().wheelEvent(ev)

    def drawBackground(self, p: QPainter, rect: QRectF):  # noqa: N802
        p.fillRect(rect, _qc("page"))


def _status_html(done: bool) -> str:
    if done:
        return (f'<span style="background:{C["okBg"]}; color:{C["okText"]}; font-weight:600">'
                f'&nbsp;✓ {html.escape(tr("Fatto"))}&nbsp;</span>')
    return (f'<span style="background:{C["warnBg"]}; color:{C["warnText"]}; font-weight:600">'
            f'&nbsp;● {html.escape(tr("Aperto"))}&nbsp;</span>')


def _section_label(text: str) -> QLabel:
    lab = QLabel(text.upper())
    lab.setObjectName("secondary")
    f = lab.font()
    f.setBold(True)
    f.setPointSizeF(max(7.5, f.pointSizeF() - 1.5))
    lab.setFont(f)
    return lab


def _wrap(text: str = "", secondary: bool = False) -> QLabel:
    lab = QLabel(text)
    lab.setWordWrap(True)
    lab.setTextFormat(Qt.TextFormat.PlainText)
    lab.setTextInteractionFlags(Qt.TextInteractionFlag.TextSelectableByMouse)
    if secondary:
        lab.setObjectName("secondary")
    return lab


class GraphPage(QWidget):
    """Barra (conteggi, Tutti / Solo aperti, Apri tutto, Chiudi tutto), l'albero con la scheda semplice a destra,
    e la vista dettagliata di un punto."""

    activated = Signal(str)             # apri questa nota (percorso nel vault)
    done_requested = Signal(str, bool)  # percorso del punto, fatto sì/no
    resume_requested = Signal(str)      # riprendi con l'IA da questo punto (percorso)
    state_changed = Signal(dict)        # aperto/chiuso e filtro, da ricordare per il progetto

    def __init__(self, parent=None):
        super().__init__(parent)
        self.mentions = lambda _text: []   # il pannello la imposta: note che citano un punto
        self.stack = QStackedWidget()
        v = QVBoxLayout(self)
        v.setContentsMargins(0, 12, 0, 0)
        v.addWidget(self.stack)

        # --- pagina 0: albero e scheda
        page = QWidget()
        pv = QVBoxLayout(page)
        pv.setContentsMargins(0, 0, 0, 0)
        pv.setSpacing(8)
        bar = QHBoxLayout()
        bar.setSpacing(8)
        self.legend = QLabel()
        self.legend.setTextFormat(Qt.TextFormat.RichText)
        bar.addWidget(self.legend, 1)
        self.btn_all = QToolButton()
        self.btn_all.setText(tr("Tutti"))
        self.btn_all.setToolTip(tr("Mostra anche i punti fatti"))
        self.btn_open = QToolButton()
        self.btn_open.setText(tr("Solo aperti"))
        self.btn_open.setToolTip(tr("I punti fatti di ogni ramo si raccolgono in una riga: un clic li mostra"))
        for b in (self.btn_all, self.btn_open):
            b.setCheckable(True)
            bar.addWidget(b)
        self.btn_all.clicked.connect(lambda: self.view.set_only_open(False))
        self.btn_open.clicked.connect(lambda: self.view.set_only_open(True))
        self.btn_expand = QPushButton(tr("Apri tutto"))
        self.btn_collapse = QPushButton(tr("Chiudi tutto"))
        bar.addWidget(self.btn_expand)
        bar.addWidget(self.btn_collapse)
        pv.addLayout(bar)
        row = QHBoxLayout()
        row.setSpacing(10)
        self.frame = QFrame()
        self.frame.setObjectName("vaultGraphFrame")
        fv = QVBoxLayout(self.frame)
        fv.setContentsMargins(1, 1, 1, 1)
        self.view = TreeView()
        fv.addWidget(self.view)
        row.addWidget(self.frame, 1)
        self.card = self._make_card()
        row.addWidget(self.card)
        pv.addLayout(row, 1)
        self.summary = QLabel()
        self.summary.setObjectName("secondary")
        self.summary.setWordWrap(True)
        pv.addWidget(self.summary)
        self.stack.addWidget(page)

        # --- pagina 1: vista dettagliata
        self.detail = self._make_detail()
        self.stack.addWidget(self.detail)

        self.view.item_selected.connect(self._show_card)
        self.view.state_changed.connect(self._view_changed)
        self.btn_expand.clicked.connect(lambda: self.view.set_all(True))
        self.btn_collapse.clicked.connect(lambda: self.view.set_all(False))

    def _view_changed(self):
        self._refresh_bar()
        self.state_changed.emit(self.view.state())

    # -------------------------------------------------------------- scheda semplice
    def _make_card(self) -> QFrame:
        card = QFrame()
        card.setObjectName("vaultGraphCard")
        card.setFixedWidth(290)
        v = QVBoxLayout(card)
        v.setContentsMargins(16, 12, 16, 14)
        v.setSpacing(10)
        top = QHBoxLayout()
        self.card_crumb = _wrap(secondary=True)
        top.addWidget(self.card_crumb, 1)
        close = QToolButton()
        close.setText("✕")
        close.setAccessibleName(tr("Chiudi la scheda"))
        close.setToolTip(tr("Chiudi la scheda"))
        close.clicked.connect(lambda: self.view.select(""))
        top.addWidget(close, 0, Qt.AlignmentFlag.AlignTop)
        v.addLayout(top)
        self.card_title = _wrap()
        f = self.card_title.font()
        f.setBold(True)
        f.setPointSizeF(f.pointSizeF() + 3)
        self.card_title.setFont(f)
        v.addWidget(self.card_title)
        self.card_status = QLabel()
        self.card_status.setTextFormat(Qt.TextFormat.RichText)
        v.addWidget(self.card_status)
        self.card_children = _wrap(secondary=True)
        v.addWidget(self.card_children)
        self.card_note_box = QFrame()
        self.card_note_box.setObjectName("vaultGraphNote")
        nb = QVBoxLayout(self.card_note_box)
        nb.setContentsMargins(0, 6, 0, 0)
        nb.setSpacing(4)
        nb.addWidget(_section_label(tr("Ultima nota che lo cita")))
        self.card_note_title = _wrap()
        f2 = self.card_note_title.font()
        f2.setBold(True)
        self.card_note_title.setFont(f2)
        nb.addWidget(self.card_note_title)
        self.card_note_text = _wrap(secondary=True)
        nb.addWidget(self.card_note_text)
        v.addWidget(self.card_note_box)
        v.addStretch(1)
        self.card_detail = QPushButton(tr("Vista dettagliata"))
        self.card_detail.setObjectName("primary")
        self.card_detail.clicked.connect(self._open_detail)
        self.card_done = QPushButton()
        self.card_done.clicked.connect(lambda: self._toggle_done(self.view.selected))
        self.card_resume = QPushButton(tr("Riprendi con l'IA da qui"))
        self.card_resume.setToolTip(tr("Chat nuova con il contesto del progetto e questo punto come partenza"))
        self.card_resume.clicked.connect(lambda: self.resume_requested.emit(self.view.selected))
        for b in (self.card_detail, self.card_done, self.card_resume):
            v.addWidget(b)
        card.hide()
        return card

    def _item(self, path: str):
        if self.view.tree is None or not path:
            return None, []
        return self.view.tree.find(path)

    def _show_card(self, path: str):
        branch, chain = self._item(path)
        if not chain:
            self.card.hide()
            return
        it = chain[-1]
        self.card_crumb.setText(" › ".join([branch.title] + [c.text for c in chain[:-1]]))
        self.card_title.setText(it.text)
        self.card_status.setText(_status_html(it.done))
        if it.children:
            d, t = it.counts()
            self.card_children.setText(tr("Sotto-ramo: {d} fatti su {t}").format(d=d, t=t))
        self.card_children.setVisible(bool(it.children))
        notes = self.mentions(it.text)
        if notes:
            n = notes[0]
            self.card_note_title.setText(f"{n.date} · {n.title}" if n.date else n.title)
            self.card_note_text.setText(n.summary)
            self.card_note_text.setVisible(bool(n.summary))
        else:
            self.card_note_title.setText(tr("Nessuna nota lo cita ancora"))
            self.card_note_text.hide()
        self.card_done.setText(tr("Segna come aperto") if it.checked else tr("Segna come fatto"))
        # un sotto-ramo fatto perché lo sono tutti i figli non ha una casella sua da togliere
        self.card_done.setVisible(it.checked or not it.done)
        self.card.show()

    def _toggle_done(self, path: str):
        _branch, chain = self._item(path)
        if chain:
            self.done_requested.emit(path, not chain[-1].checked)

    # -------------------------------------------------------------- vista dettagliata
    def _make_detail(self) -> QWidget:
        outer = QScrollArea()
        outer.setWidgetResizable(True)
        outer.setFrameShape(QFrame.Shape.NoFrame)
        w = QWidget()
        outer.setWidget(w)
        v = QVBoxLayout(w)
        v.setContentsMargins(8, 4, 8, 8)
        v.setSpacing(14)
        top = QHBoxLayout()
        self.det_back = QPushButton(tr("← Grafo"))
        self.det_back.clicked.connect(lambda: self.stack.setCurrentIndex(0))
        top.addWidget(self.det_back)
        self.det_crumb = _wrap(secondary=True)
        top.addWidget(self.det_crumb, 1)
        v.addLayout(top)
        head = QHBoxLayout()
        tv = QVBoxLayout()
        self.det_title = _wrap()
        f = self.det_title.font()
        f.setBold(True)
        f.setPointSizeF(f.pointSizeF() + 6)
        self.det_title.setFont(f)
        tv.addWidget(self.det_title)
        self.det_status = QLabel()
        self.det_status.setTextFormat(Qt.TextFormat.RichText)
        tv.addWidget(self.det_status)
        head.addLayout(tv, 1)
        self.det_done = QPushButton()
        self.det_done.clicked.connect(lambda: self._toggle_done(self._detail_path))
        head.addWidget(self.det_done, 0, Qt.AlignmentFlag.AlignTop)
        self.det_resume = QPushButton(tr("Riprendi con l'IA da qui"))
        self.det_resume.setObjectName("primary")
        self.det_resume.clicked.connect(lambda: self.resume_requested.emit(self._detail_path))
        head.addWidget(self.det_resume, 0, Qt.AlignmentFlag.AlignTop)
        v.addLayout(head)
        self.det_children_label = _section_label(tr("Punti del sotto-ramo"))
        v.addWidget(self.det_children_label)
        self.det_children = QLabel()
        self.det_children.setWordWrap(True)
        self.det_children.setTextFormat(Qt.TextFormat.RichText)
        v.addWidget(self.det_children)
        v.addWidget(_section_label(tr("Note delle sessioni che lo citano")))
        self.det_notes = QVBoxLayout()
        self.det_notes.setSpacing(4)
        v.addLayout(self.det_notes)
        v.addWidget(_section_label(tr("In PROJECT.md")))
        self.det_line = _wrap()
        self.det_line.setFont(mono_font())
        v.addWidget(self.det_line)
        v.addStretch(1)
        self._detail_path = ""
        return outer

    def _open_detail(self):
        self._detail_path = self.view.selected
        self._fill_detail()
        self.stack.setCurrentIndex(1)

    def _fill_detail(self):
        branch, chain = self._item(self._detail_path)
        if not chain:
            self.stack.setCurrentIndex(0)
            return
        it = chain[-1]
        self.det_crumb.setText(" › ".join([branch.title] + [c.text for c in chain]))
        self.det_title.setText(it.text)
        self.det_status.setText(_status_html(it.done) + "&nbsp; " +
                                html.escape(tr("Ramo {name}").format(name=branch.title)))
        self.det_done.setText(tr("Segna come aperto") if it.checked else tr("Segna come fatto"))
        self.det_done.setVisible(it.checked or not it.done)
        rows = []
        for c in it.children:
            mark = (f'<span style="color:{C["ok"]}">✓</span>' if c.done
                    else f'<span style="color:{YELLOW_EDGE}">●</span>')
            rows.append(f"{mark} {html.escape(c.text)}")
        self.det_children.setText("<br>".join(rows))
        self.det_children_label.setVisible(bool(it.children))
        self.det_children.setVisible(bool(it.children))
        while self.det_notes.count():
            w = self.det_notes.takeAt(0).widget()
            if w is not None:
                w.deleteLater()
        notes = self.mentions(it.text)
        for n in notes:
            b = QPushButton(f"{n.date} · {n.title}" if n.date else n.title)
            b.setToolTip(n.summary or n.title)
            b.setCursor(Qt.CursorShape.PointingHandCursor)
            b.clicked.connect(lambda _=False, rel=n.rel: self.activated.emit(rel))
            self.det_notes.addWidget(b, 0, Qt.AlignmentFlag.AlignLeft)
        if not notes:
            self.det_notes.addWidget(_wrap(tr("Nessuna nota lo cita ancora: le note nascono con «Salva progetto»."),
                                           secondary=True))
        box = "[x] " if it.checked else ("[ ] " if it.has_box else "")
        self.det_line.setText(tr("riga {n}: - {text}").format(n=it.line + 1, text=box + it.text))

    # -------------------------------------------------------------- dati
    def _refresh_bar(self):
        tree = self.view.tree
        done, total = tree.counts() if tree else (0, 0)
        self.legend.setText(f'<span style="color:{C["ok"]}">✓</span> {html.escape(tr("Fatti"))} <b>{done}</b>'
                            f' &nbsp;&nbsp; <span style="color:{YELLOW_EDGE}">●</span> '
                            f'{html.escape(tr("Aperti"))} <b>{total - done}</b>')
        self.btn_open.setChecked(self.view.only_open)
        self.btn_all.setChecked(not self.view.only_open)

    def set_tree(self, tree: pj.Tree, state: dict | None = None):
        """Albero nuovo (progetto aperto o PROJECT.md cambiato). `state`: aperto/chiuso ricordato per il progetto."""
        if state is not None:
            self.view.set_state(state)
        self.view.set_tree(tree)
        self._refresh_bar()
        if not tree.branches:
            self.summary.setText(tr("Ancora niente da mostrare: i rami sono «Prossimi passi» e le sezioni con caselle "
                                    "«- [ ] cosa da fare». Le aggiunge l'IA quando salvi il progetto, o tu in "
                                    "Modifica."))
        else:
            self.summary.setText(tr("Clic su un ramo per aprirlo o chiuderlo · clic su un punto per la sua scheda · "
                                    "Ctrl + rotella per lo zoom"))
        if self.view.selected:
            self._show_card(self.view.selected)
        else:
            self.card.hide()
        if self.stack.currentIndex() == 1:
            self._fill_detail()

    def reset(self):
        """Progetto diverso: si torna all'albero, senza punto scelto."""
        self.view.selected = ""
        self.view.show_done.clear()
        self.view.overrides = {}
        self.view.saved = {}
        self.card.hide()
        self.stack.setCurrentIndex(0)

    def refresh_theme(self):
        self.view.rebuild()
        self._refresh_bar()
