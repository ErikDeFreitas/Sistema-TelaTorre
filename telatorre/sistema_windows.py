"""Sistema real: o vigia conversando com o Windows."""

from __future__ import annotations

import logging
from typing import Callable

from telatorre import caminhos, janelas, midia, monitores, processos
from telatorre.modelo import Config, Midia, Programa, Retangulo, Site
from telatorre.sistema import JanelaInfo

log = logging.getLogger("telatorre.sistema")

CLASSES_CONSOLE = {"ConsoleWindowClass", "CASCADIA_HOSTING_WINDOW_CLASS"}


class SistemaWindows:
    def __init__(self, config_getter: Callable[[], Config]):
        self._config = config_getter

    def _pids(self, conteudo: Site | Programa | Midia) -> set[int]:
        if isinstance(conteudo, Midia):
            return processos.pids_do_perfil(caminhos.pasta_perfis() / midia.perfil_midia(conteudo))
        if isinstance(conteudo, Site):
            return processos.pids_do_perfil(caminhos.pasta_perfis() / conteudo.perfil)
        return processos.pids_do_programa(conteudo)

    @staticmethod
    def _titulo_bate(conteudo: Site | Programa | Midia, titulo: str) -> bool:
        if isinstance(conteudo, Programa) and conteudo.titulo_contem:
            return conteudo.titulo_contem.lower() in titulo.lower()
        return True

    def monitores(self) -> list[Retangulo]:
        return monitores.listar()

    def info_janela(self, hwnd: int) -> JanelaInfo | None:
        return janelas.info(hwnd)

    def encontrar_janela(self, conteudo: Site | Programa | Midia, ignorar: set[int]) -> int | None:
        pids = self._pids(conteudo)
        if not pids:
            return None
        candidatas = [
            j for j in janelas.listar(pids) if j.hwnd not in ignorar and self._titulo_bate(conteudo, j.titulo)
        ]
        # um programa Python aberto com python.exe tem também a janela preta do console: ela fica por último
        candidatas.sort(key=lambda j: j.classe in CLASSES_CONSOLE)
        return candidatas[0].hwnd if candidatas else None

    def janelas_do_grupo(self, conteudo: Site | Programa | Midia) -> set[int]:
        pids = self._pids(conteudo)
        return {j.hwnd for j in janelas.listar(pids)} if pids else set()

    def processo_vivo(self, pid: int | None) -> bool:
        return processos.processo_vivo(pid)

    def pertence(self, hwnd: int, conteudo: Site | Programa | Midia) -> bool:
        info = janelas.info(hwnd)
        return info is not None and info.pid in self._pids(conteudo) and self._titulo_bate(conteudo, info.titulo)

    def abrir(self, conteudo: Site | Programa | Midia, destino: Retangulo) -> int:
        if isinstance(conteudo, Midia):
            return processos.abrir_site(
                midia.site_da_midia(conteudo, caminhos.pasta_midia()),
                self._config().ajustes.caminho_navegador, caminhos.pasta_perfis(), destino, midia.ARGUMENTOS_EDGE,
            )
        if isinstance(conteudo, Site):
            return processos.abrir_site(
                conteudo, self._config().ajustes.caminho_navegador, caminhos.pasta_perfis(), destino
            )
        return processos.abrir_programa(conteudo)

    def posicionar(self, hwnd: int, destino: Retangulo, sem_bordas: bool, no_topo: bool) -> None:
        janelas.posicionar(hwnd, destino, sem_bordas, no_topo)

    def definir_topo(self, hwnd: int, no_topo: bool) -> None:
        janelas.definir_topo(hwnd, no_topo)

    def travada(self, hwnd: int) -> bool:
        return janelas.travada(hwnd)

    def fechar(self, hwnd: int, conteudo: Site | Programa | Midia, forcar: bool) -> None:
        if not forcar:
            janelas.pedir_fechar(hwnd)
            return
        pid = janelas.pid_de(hwnd)
        if pid:
            if isinstance(conteudo, (Site, Midia)):
                # o navegador travado é um processo só por perfil: todas as janelas desse perfil fecham juntas
                perfil = midia.perfil_midia(conteudo) if isinstance(conteudo, Midia) else conteudo.perfil
                log.warning("Encerrando o navegador do perfil %s (todas as janelas desse perfil)", perfil)
            processos.encerrar_arvore(pid)
