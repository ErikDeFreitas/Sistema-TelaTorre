"""Criar, pedir e trocar a senha de alteração."""

from __future__ import annotations

from typing import Callable, Literal

from PySide6.QtCore import Qt
from PySide6.QtWidgets import QInputDialog, QLineEdit, QMessageBox, QWidget

from telatorre.modelo import Config
from telatorre.senha import gerar_hash, senha_valida, verificar

TITULO = "TelaTorre"


def decidir_modo(config: Config) -> Literal["criar", "pedir"]:
    return "pedir" if config.senha_hash else "criar"


def criar_dialogo(pai: QWidget | None, texto: str) -> QInputDialog:
    dialogo = QInputDialog(pai)
    dialogo.setWindowTitle(TITULO)
    dialogo.setLabelText(texto)
    dialogo.setTextEchoMode(QLineEdit.EchoMode.Password)
    # a torre não tem outra tela: o pedido de senha não pode ficar escondido atrás de um painel
    dialogo.setWindowFlag(Qt.WindowType.WindowStaysOnTopHint, True)
    return dialogo


def _ler(pai: QWidget | None, texto: str) -> str | None:
    dialogo = criar_dialogo(pai, texto)
    dialogo.raise_()
    dialogo.activateWindow()
    return dialogo.textValue() if dialogo.exec() else None


def _aviso(pai: QWidget | None, texto: str) -> None:
    caixa = QMessageBox(QMessageBox.Icon.Warning, TITULO, texto, QMessageBox.StandardButton.Ok, pai)
    caixa.setWindowFlag(Qt.WindowType.WindowStaysOnTopHint, True)
    caixa.exec()


def criar_senha(config: Config, salvar: Callable[[Config], None], pai: QWidget | None = None,
                texto: str = "Crie a senha que protege as alterações:") -> bool:
    while True:
        nova = _ler(pai, texto)
        if nova is None:
            return False
        erro = senha_valida(nova)
        if erro:
            _aviso(pai, erro)
            continue
        if _ler(pai, "Digite a senha de novo:") != nova:
            _aviso(pai, "As senhas não são iguais. Tente de novo.")
            continue
        config.senha_hash = gerar_hash(nova)
        salvar(config)
        return True


def pedir_senha(config: Config, salvar: Callable[[Config], None], pai: QWidget | None = None) -> bool:
    if decidir_modo(config) == "criar":
        return criar_senha(config, salvar, pai)
    while True:
        digitada = _ler(pai, "Senha:")
        if digitada is None:
            return False
        if verificar(digitada, config.senha_hash):
            return True
        _aviso(pai, "Senha errada.")
