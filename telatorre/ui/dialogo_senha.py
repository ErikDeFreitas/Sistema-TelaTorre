"""Criar, pedir e trocar a senha de alteração."""

from __future__ import annotations

from typing import Callable, Literal

from PySide6.QtWidgets import QWidget

from telatorre.modelo import Config
from telatorre.senha import gerar_hash, senha_valida, verificar
from telatorre.ui.estilo import DialogoTexto, avisar

TITULO = "Senha do TelaTorre"


def decidir_modo(config: Config) -> Literal["criar", "pedir"]:
    return "pedir" if config.senha_hash else "criar"


def criar_dialogo(pai: QWidget | None, texto: str, descricao: str = "") -> DialogoTexto:
    return DialogoTexto(pai, TITULO, texto, senha=True, descricao=descricao)


def _ler(pai: QWidget | None, texto: str, descricao: str = "") -> str | None:
    return criar_dialogo(pai, texto, descricao).ler()


def _aviso(pai: QWidget | None, texto: str) -> None:
    avisar(pai, TITULO, texto, "perigo")


def criar_senha(config: Config, salvar: Callable[[Config], None], pai: QWidget | None = None,
                texto: str = "Nova senha") -> bool:
    while True:
        nova = _ler(pai, texto, "Ela protege a configuração, a troca de layout, o modo manutenção e a saída.")
        if nova is None:
            return False
        erro = senha_valida(nova)
        if erro:
            _aviso(pai, erro)
            continue
        if _ler(pai, "Repita a senha") != nova:
            _aviso(pai, "As senhas não são iguais. Tente de novo.")
            continue
        config.senha_hash = gerar_hash(nova)
        salvar(config)
        return True


def pedir_senha(config: Config, salvar: Callable[[Config], None], pai: QWidget | None = None) -> bool:
    if decidir_modo(config) == "criar":
        return criar_senha(config, salvar, pai)
    while True:
        digitada = _ler(pai, "Senha")
        if digitada is None:
            return False
        if verificar(digitada, config.senha_hash):
            return True
        _aviso(pai, "Senha errada.")
