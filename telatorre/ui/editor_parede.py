"""Desenho da parede: mostra os painéis e as zonas e deixa selecionar painéis com o mouse."""

from __future__ import annotations

from pathlib import Path, PureWindowsPath

from PySide6.QtCore import QPointF, QRectF, Qt, Signal
from PySide6.QtGui import QColor, QFont, QPainter, QPen
from PySide6.QtWidgets import QWidget
from tcm_ui.themes import tema

from telatorre.modelo import Layout, Midia, MonitorParede, Programa, Retangulo, Site, Zona
from telatorre.parede import paineis_entre, retangulo_da_zona, retangulo_painel

# cores das zonas: tons 600 da mesma família da identidade TCM (azul #2563EB, verde #16A34A...)
CORES = ["#2563EB", "#16A34A", "#D97706", "#7C3AED", "#0891B2", "#DB2777", "#65A30D", "#475569"]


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
    if isinstance(c, Midia):
        return PureWindowsPath(c.arquivo).name or ("vídeo" if c.tipo == "video" else "imagem")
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
        tema.mudou.connect(self.update)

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
                if self._para_tela(retangulo_painel(self.parede, n)).contains(ponto):
                    return n
        return None

    # ---------- desenho ----------

    def paintEvent(self, _evento) -> None:
        c = tema.tokens()
        p = QPainter(self)
        p.setRenderHint(QPainter.RenderHint.Antialiasing)
        p.setPen(QPen(QColor(c["borda"]), 1))
        p.setBrush(QColor(c["fundo_secundario"]))
        p.drawRoundedRect(QRectF(self.rect()).adjusted(0.5, 0.5, -0.5, -0.5), 12, 12)
        if not self.parede:
            p.setPen(QColor(c["texto_suave"]))
            p.drawText(self.rect(), Qt.AlignmentFlag.AlignCenter, "Configure a parede na aba Parede.")
            return
        fonte = QFont(self.font())
        for monitor in self.parede:
            p.setPen(QPen(QColor(c["borda_forte"]), 2))
            p.setBrush(Qt.BrushStyle.NoBrush)
            p.drawRoundedRect(self._para_tela(monitor.retangulo), 8, 8)
            for n in monitor.numeros:
                ret = self._para_tela(retangulo_painel(self.parede, n)).adjusted(4, 4, -4, -4)
                p.setPen(QPen(QColor(c["borda"]), 1, Qt.PenStyle.DashLine))
                p.setBrush(QColor(c["cartao"]))
                p.drawRoundedRect(ret, 6, 6)
        textos: list[QRectF] = []  # onde ficaram nome e resumo das zonas
        if self.layout_atual:
            for i, zona in enumerate(self.layout_atual.zonas):
                try:
                    ret = self._para_tela(retangulo_da_zona(self.parede, zona.paineis)).adjusted(8, 8, -8, -8)
                except ValueError:
                    continue
                cor = QColor(CORES[i % len(CORES)])
                destacada = zona.id == self.zona_destacada
                cor.setAlpha(235 if destacada else 200)
                p.setPen(QPen(QColor(c["texto"] if destacada else c["branco"]), 3 if destacada else 1))
                p.setBrush(cor)
                p.drawRoundedRect(ret, 8, 8)
                p.setPen(QColor(c["branco"]))
                fonte.setBold(True)
                fonte.setPixelSize(18)
                p.setFont(fonte)
                textos.append(p.drawText(ret.adjusted(0, -12, 0, -12), Qt.AlignmentFlag.AlignCenter, zona.nome))
                fonte.setBold(False)
                fonte.setPixelSize(12)
                p.setFont(fonte)
                textos.append(p.drawText(ret.adjusted(8, 22, -8, 22), Qt.AlignmentFlag.AlignCenter,
                                         resumo_conteudo(zona)))
        # números dos painéis por cima de tudo, para continuarem legíveis dentro das zonas
        fonte.setBold(True)
        fonte.setPixelSize(12)
        p.setFont(fonte)
        for monitor in self.parede:
            for n in monitor.numeros:
                ret = self._para_tela(retangulo_painel(self.parede, n)).adjusted(14, 12, 0, 0)
                em_zona = self.layout_atual is not None and zona_do_painel(self.layout_atual, n) is not None
                cor = QColor(c["branco"] if em_zona else c["texto_suave"])
                cor.setAlpha(190 if em_zona else 255)
                p.setPen(cor)
                caixa = p.boundingRect(ret, Qt.AlignmentFlag.AlignLeft | Qt.AlignmentFlag.AlignTop, str(n))
                if any(caixa.adjusted(-4, -4, 4, 4).intersects(t) for t in textos):
                    continue  # num mosaico o canto de um painel pode cair bem no nome da zona
                p.drawText(ret, Qt.AlignmentFlag.AlignLeft | Qt.AlignmentFlag.AlignTop, str(n))
        if self.selecao:
            try:
                ret = self._para_tela(retangulo_da_zona(self.parede, self.selecao)).adjusted(2, 2, -2, -2)
                azul = QColor(c["primaria"])
                p.setPen(QPen(azul, 3))
                azul.setAlpha(50)
                p.setBrush(azul)
                p.drawRoundedRect(ret, 8, 8)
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
