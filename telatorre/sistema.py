"""Interface entre o vigia e o Windows (a real fica em sistema_windows.py)."""

from __future__ import annotations

from dataclasses import dataclass
from typing import Protocol

from telatorre.modelo import Programa, Retangulo, Site


@dataclass
class JanelaInfo:
    hwnd: int
    pid: int
    titulo: str
    retangulo: Retangulo  # borda visível, sem as bordas invisíveis do Windows
    minimizada: bool
    classe: str = ""


class Sistema(Protocol):
    def monitores(self) -> list[Retangulo]: ...

    def info_janela(self, hwnd: int) -> JanelaInfo | None: ...

    def encontrar_janela(self, conteudo: Site | Programa, ignorar: set[int]) -> int | None: ...

    def pertence(self, hwnd: int, conteudo: Site | Programa) -> bool:
        """A janela existe e é mesmo deste conteúdo (hwnd salvo pode ter sido reutilizado)."""
        ...

    def janelas_do_grupo(self, conteudo: Site | Programa) -> set[int]:
        """Janelas que hoje existem no mesmo perfil/processo deste conteúdo."""
        ...

    def abrir(self, conteudo: Site | Programa, destino: Retangulo) -> int | None:
        """Abre e devolve o pid do processo iniciado."""
        ...

    def processo_vivo(self, pid: int | None) -> bool: ...

    def posicionar(self, hwnd: int, destino: Retangulo, sem_bordas: bool, no_topo: bool) -> None: ...

    def definir_topo(self, hwnd: int, no_topo: bool) -> None: ...

    def travada(self, hwnd: int) -> bool: ...

    def fechar(self, hwnd: int, conteudo: Site | Programa, forcar: bool) -> None: ...
