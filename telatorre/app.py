"""Ponto de entrada do TelaTorre."""

from __future__ import annotations

import sys

from telatorre import caminhos, inicializacao
from telatorre.atualizador import ARG_APOS_ATUALIZAR
from telatorre.modelo import carregar_config, salvar_config

USO = """Uso: TelaTorre.exe [comando]
  (sem comando)     abre o TelaTorre (ícone perto do relógio)
  instalar          sobe junto com o Windows
  desinstalar       não sobe mais com o Windows
  redefinir-senha   apaga a senha; a próxima abertura da configuração pede uma nova
"""


def avisar(texto: str) -> None:
    """Mostra a mensagem no terminal; no exe (sem console) mostra uma caixa de mensagem."""
    if sys.stdout is not None:
        print(texto)
    else:
        import ctypes

        ctypes.windll.user32.MessageBoxW(None, texto, "TelaTorre", 0x40)


def _redefinir_senha() -> int:
    caminho = caminhos.caminho_config()
    config = carregar_config(caminho)
    if config is not None:
        config.senha_hash = None
        salvar_config(config, caminho)
    avisar("Senha apagada. A próxima abertura da configuração pede uma nova.")
    return 0


def main(argv: list[str]) -> int:
    if not argv or argv[0] == ARG_APOS_ATUALIZAR:
        from telatorre.ui import aplicacao

        return aplicacao.executar(apos_atualizar=bool(argv))
    comando = argv[0].lower()
    if comando == "instalar":
        inicializacao.instalar()
        avisar("TelaTorre vai subir junto com o Windows.")
        return 0
    if comando == "desinstalar":
        inicializacao.desinstalar()
        avisar("TelaTorre não sobe mais com o Windows.")
        return 0
    if comando == "redefinir-senha":
        return _redefinir_senha()
    avisar(USO)
    return 2


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
