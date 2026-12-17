"""Ícone perto do relógio, com o menu do TelaTorre."""

from __future__ import annotations

from typing import TYPE_CHECKING

from PySide6.QtCore import Qt
from PySide6.QtGui import QAction, QColor, QIcon, QPainter, QPixmap
from PySide6.QtWidgets import QMenu, QSystemTrayIcon

from telatorre.vigia import StatusVigia

if TYPE_CHECKING:
    from telatorre.ui.aplicacao import Controlador

CORES_STATUS = {
    StatusVigia.ATIVO: "#16A34A",
    StatusVigia.MANUTENCAO: "#D97706",
    StatusVigia.CONFIG_ABERTA: "#D97706",
    StatusVigia.SEM_LAYOUT: "#6B7280",
    StatusVigia.PAREDE_NAO_CONFERE: "#DC2626",
}


def desenhar_icone(cor: str) -> QIcon:
    """Oito quadradinhos (2 filas de 4), como a parede."""
    pix = QPixmap(64, 64)
    pix.fill(Qt.GlobalColor.transparent)
    p = QPainter(pix)
    p.setRenderHint(QPainter.RenderHint.Antialiasing)
    p.setBrush(QColor("#111827"))
    p.setPen(Qt.PenStyle.NoPen)
    p.drawRoundedRect(0, 8, 64, 48, 6, 6)
    p.setBrush(QColor(cor))
    for linha in range(2):
        for coluna in range(4):
            p.drawRect(4 + coluna * 15, 12 + linha * 21, 12, 18)
    p.end()
    return QIcon(pix)


class Bandeja(QSystemTrayIcon):
    def __init__(self, controlador: "Controlador"):
        super().__init__()
        self.controlador = controlador
        self._status: StatusVigia | None = None
        self.menu = QMenu()
        self.menu.aboutToShow.connect(self._montar_menu)
        self.setContextMenu(self.menu)
        self.activated.connect(self._clicado)
        self._montar_menu()
        self.atualizar(StatusVigia.ATIVO, "TelaTorre")

    def _montar_menu(self) -> None:
        c = self.controlador
        self.menu.clear()
        self.menu.addAction("Arrumar tudo agora", c.arrumar)
        self.menu.addSeparator()
        self.menu.addAction("Configurar…", c.abrir_configuracao)
        submenu = self.menu.addMenu("Trocar layout")
        for layout in c.vigia.config.layouts:
            acao = QAction(layout.nome, submenu)
            acao.setCheckable(True)
            acao.setChecked(layout.nome == c.vigia.config.layout_ativo)
            acao.triggered.connect(lambda _=False, nome=layout.nome: c.trocar_layout(nome))
            submenu.addAction(acao)
        manutencao = QAction("Modo manutenção", self.menu)
        manutencao.setCheckable(True)
        manutencao.setChecked(c.vigia.manutencao_ate is not None)
        manutencao.triggered.connect(lambda: c.alternar_manutencao())
        self.menu.addAction(manutencao)
        self.menu.addSeparator()
        self.menu.addAction("Procurar atualização agora…", c.procurar_atualizacao)
        self.menu.addAction("Sair", c.sair)

    def _clicado(self, motivo) -> None:
        if motivo == QSystemTrayIcon.ActivationReason.DoubleClick:
            self.controlador.abrir_configuracao()

    def atualizar(self, status: StatusVigia, texto: str) -> None:
        self.setIcon(desenhar_icone(CORES_STATUS.get(status, "#6B7280")))
        self.setToolTip(texto)
        if status == StatusVigia.PAREDE_NAO_CONFERE and self._status != status:
            self.showMessage("TelaTorre", "As telas não batem com a configuração. O vigia está parado.",
                             QSystemTrayIcon.MessageIcon.Warning)
        self._status = status
