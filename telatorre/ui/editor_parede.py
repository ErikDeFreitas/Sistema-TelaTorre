"""Desenho da parede: mostra os painéis e as zonas e deixa selecionar painéis com o mouse."""

from __future__ import annotations

from pathlib import Path

from PySide6.QtCore import QPointF, QRectF, Qt, Signal
from PySide6.QtGui import QColor, QFont, QPainter, QPen
from PySide6.QtWidgets import QWidget

from telatorre.modelo import Layout, MonitorParede, Programa, Retangulo, Site, Zona
from telatorre.parede import localizar_painel, retangulo_da_zona

CORES = ["#2e7d32", "#1565c0", "#ef6c00", "#6a1b9a", "#00838f", "#ad1457", "#558b2f", "#4e342e"]


def paineis_entre(parede: list[MonitorParede], a: int, b: int) -> list[int]:
    ma, la, ca = localizar_painel(parede, a)
    mb, lb, cb = localizar_painel(parede, b)
    if ma != mb:
        return []
    monitor = parede[ma]
    return sorted(
        monitor.numeros[l * monitor.colunas + c]
        for l in range(min(la, lb), max(la, lb) + 1)
        for c in range(min(ca, cb), max(ca, cb) + 1)
    )


def zona_do_painel(layout: Layout, numero: int) -> Zona | None:
    return next((z for z in layout.zonas if numero in z.paineis), None)


def _nome(i: int) -> str:
    nome = ""
    i += 1
    while i:
        i, resto = divmod(i - 1, 26)
        nome = chr(65 + resto) + nome
    return nome


def proximo_nome_zona(layout: Layout) -> str:
    usados = {z.nome for z in layout.zonas}
    i = 0
    while _nome(i) in usados:
        i += 1
    return _nome(i)


def resumo_conteudo(zona: Zona) -> str:
    c = zona.conteudo
    if isinstance(c, Site):
        return c.perfil or c.url
    if isinstance(c, Programa):
        return Path(c.executavel).name or "programa"
    return "(vazia)"


class EditorParede(QWidget):
    selecao_mudou = Signal(list)
    zona_clicada = Signal(str)

    def __init__(self, pai: QWidget | None = None):
        super().__init__(pai)
        self.parede: list[MonitorParede] = []
        self.layout_atual: Layout | None = None
        self.selecao: list[int] = []
        self.zona_destacada: str | None = None
        self._inicio: int | None = None
        self.setMinimumSize(640, 200)
        self.setMouseTracking(False)

    def definir(self, parede: list[MonitorParede], layout: Layout | None) -> None:
        self.parede = parede
        self.layout_atual = layout
        self.selecao = []
        self.update()

    # ---------- geometria na tela ----------

    def _escala(self) -> tuple[float, float, float]:
        if not self.parede:
            return 1.0, 0.0, 0.0
        rets = [m.retangulo for m in self.parede]
        x0 = min(r.x for r in rets)
        y0 = min(r.y for r in rets)
        largura = max(r.x + r.largura for r in rets) - x0
        altura = max(r.y + r.altura for r in rets) - y0
        margem = 12
        escala = min((self.width() - 2 * margem) / largura, (self.height() - 2 * margem) / altura)
        dx = (self.width() - largura * escala) / 2 - x0 * escala
        dy = (self.height() - altura * escala) / 2 - y0 * escala
        return escala, dx, dy

    def _para_tela(self, r: Retangulo) -> QRectF:
        escala, dx, dy = self._escala()
        return QRectF(r.x * escala + dx, r.y * escala + dy, r.largura * escala, r.altura * escala)

    def _painel_em(self, ponto: QPointF) -> int | None:
        for monitor in self.parede:
            for n in monitor.numeros:
                if self._para_tela(retangulo_da_zona(self.parede, [n])).contains(ponto):
                    return n
        return None

    # ---------- desenho ----------

    def paintEvent(self, _evento) -> None:
        p = QPainter(self)
        p.setRenderHint(QPainter.RenderHint.Antialiasing)
        p.fillRect(self.rect(), QColor("#1e1e1e"))
        if not self.parede:
            p.setPen(QColor("white"))
            p.drawText(self.rect(), Qt.AlignmentFlag.AlignCenter, "Configure a parede na aba Parede.")
            return
        fonte = QFont(self.font())
        for monitor in self.parede:
            p.setPen(QPen(QColor("#9e9e9e"), 2))
            p.drawRect(self._para_tela(monitor.retangulo))
            for n in monitor.numeros:
                ret = self._para_tela(retangulo_da_zona(self.parede, [n])).adjusted(3, 3, -3, -3)
                p.setPen(QPen(QColor("#616161"), 1, Qt.PenStyle.DashLine))
                p.setBrush(QColor("#2b2b2b"))
                p.drawRect(ret)
                p.setPen(QColor("#9e9e9e"))
                p.drawText(ret.adjusted(6, 4, 0, 0), Qt.AlignmentFlag.AlignLeft | Qt.AlignmentFlag.AlignTop, str(n))
        if self.layout_atual:
            for i, zona in enumerate(self.layout_atual.zonas):
                try:
                    ret = self._para_tela(retangulo_da_zona(self.parede, zona.paineis)).adjusted(6, 6, -6, -6)
                except ValueError:
                    continue
                cor = QColor(CORES[i % len(CORES)])
                cor.setAlpha(200)
                largura_borda = 4 if zona.id == self.zona_destacada else 1
                p.setPen(QPen(QColor("white"), largura_borda))
                p.setBrush(cor)
                p.drawRoundedRect(ret, 6, 6)
                fonte.setBold(True)
                fonte.setPointSize(14)
                p.setFont(fonte)
                p.drawText(ret, Qt.AlignmentFlag.AlignCenter, f"{zona.nome}\n{resumo_conteudo(zona)}")
        if self.selecao:
            try:
                ret = self._para_tela(retangulo_da_zona(self.parede, self.selecao)).adjusted(2, 2, -2, -2)
                p.setPen(QPen(QColor("#40c4ff"), 4))
                p.setBrush(QColor(64, 196, 255, 60))
                p.drawRect(ret)
            except ValueError:
                pass

    # ---------- mouse ----------

    def mousePressEvent(self, evento) -> None:
        self._inicio = self._painel_em(evento.position())
        if self._inicio is not None:
            self.selecao = [self._inicio]
            self.update()

    def mouseMoveEvent(self, evento) -> None:
        if self._inicio is None:
            return
        atual = self._painel_em(evento.position())
        if atual is not None:
            nova = paineis_entre(self.parede, self._inicio, atual)
            if nova and nova != self.selecao:
                self.selecao = nova
                self.update()

    def mouseReleaseEvent(self, evento) -> None:
        if self._inicio is None:
            return
        fim = self._painel_em(evento.position())
        if fim == self._inicio and self.layout_atual:
            zona = zona_do_painel(self.layout_atual, fim)
            if zona is not None:
                self.selecao = []
                self.zona_destacada = zona.id
                self.update()
                self.zona_clicada.emit(zona.id)
                self._inicio = None
                return
        self._inicio = None
        self.selecao_mudou.emit(list(self.selecao))
