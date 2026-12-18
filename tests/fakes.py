"""Sistema falso para testar o vigia sem abrir janelas de verdade."""

from __future__ import annotations

from dataclasses import dataclass

from telatorre.modelo import Retangulo, chave_conteudo, grupo_janelas
from telatorre.sistema import JanelaInfo

MON1 = Retangulo(0, 0, 3840, 2160)
MON2 = Retangulo(3840, 0, 3840, 2160)


class Relogio:
    def __init__(self, agora: float = 0.0):
        self.agora = agora

    def __call__(self) -> float:
        return self.agora


@dataclass
class JanelaFalsa:
    chave: tuple
    grupo: tuple
    retangulo: Retangulo
    aparece_em: float
    minimizada: bool = False
    travada: bool = False
    morre_em: float | None = None


class SistemaFalso:
    def __init__(self, relogio: Relogio):
        self.relogio = relogio
        self.lista_monitores = [MON1, MON2]
        self.janelas: dict[int, JanelaFalsa] = {}
        self.proximo_hwnd = 100
        self.atraso_janela = 0.0
        self.topo: list[tuple[int, bool]] = []
        self.vida_janela: float | None = None
        self.erro_abrir: str | None = None
        self.abertos: list[tuple[float, tuple]] = []
        self.posicionados: list[tuple[int, Retangulo]] = []
        self.fechados: list[tuple[int, bool]] = []
        self.processo_sai = False  # o processo aberto termina sem mostrar janela
        self.travar_ao_abrir = False
        self.vivos: set[int] = set()
        self.proximo_pid = 5000

    # utilidades dos testes
    def criar_janela(self, conteudo, retangulo=Retangulo(0, 0, 100, 100)) -> int:
        hwnd = self.proximo_hwnd
        self.proximo_hwnd += 1
        self.janelas[hwnd] = JanelaFalsa(chave_conteudo(conteudo), grupo_janelas(conteudo), retangulo, self.relogio.agora)
        return hwnd

    def sumir(self, hwnd: int) -> None:
        self.janelas.pop(hwnd, None)

    def _viva(self, hwnd: int) -> JanelaFalsa | None:
        j = self.janelas.get(hwnd)
        agora = self.relogio.agora
        if j is None or j.aparece_em > agora:
            return None
        if j.morre_em is not None and agora >= j.morre_em:
            self.janelas.pop(hwnd)
            return None
        return j

    # Sistema
    def monitores(self):
        return list(self.lista_monitores)

    def info_janela(self, hwnd):
        j = self._viva(hwnd)
        if j is None:
            return None
        return JanelaInfo(hwnd, 1, "falsa", j.retangulo, j.minimizada)

    def encontrar_janela(self, conteudo, ignorar):
        for hwnd in sorted(self.janelas, reverse=True):  # como o z-order: a mais nova primeiro
            if hwnd in ignorar:
                continue
            j = self._viva(hwnd)
            # como no Edge: janelas do mesmo perfil são indistinguíveis por processo
            if j is not None and j.grupo == grupo_janelas(conteudo):
                return hwnd
        return None

    def janelas_do_grupo(self, conteudo):
        return {h for h in list(self.janelas) if self._viva(h) and self.janelas[h].grupo == grupo_janelas(conteudo)}

    def pertence(self, hwnd, conteudo):
        j = self._viva(hwnd)
        return j is not None and j.grupo == grupo_janelas(conteudo)

    def processo_vivo(self, pid):
        return pid in self.vivos

    def abrir(self, conteudo, destino):
        if self.erro_abrir:
            raise OSError(self.erro_abrir)
        agora = self.relogio.agora
        self.abertos.append((agora, chave_conteudo(conteudo)))
        hwnd = self.criar_janela(conteudo)
        janela = self.janelas[hwnd]
        janela.aparece_em = agora + self.atraso_janela
        if self.vida_janela is not None:
            janela.morre_em = janela.aparece_em + self.vida_janela
        janela.travada = self.travar_ao_abrir
        pid = self.proximo_pid
        self.proximo_pid += 1
        if self.processo_sai:
            self.janelas.pop(hwnd)
        else:
            self.vivos.add(pid)
        return pid

    def posicionar(self, hwnd, destino, sem_bordas, no_topo):
        self.posicionados.append((hwnd, destino))
        j = self.janelas[hwnd]
        j.retangulo = destino
        j.minimizada = False

    def definir_topo(self, hwnd, no_topo):
        self.topo.append((hwnd, no_topo))

    def travada(self, hwnd):
        return self.janelas[hwnd].travada

    def fechar(self, hwnd, conteudo, forcar):
        self.fechados.append((hwnd, forcar))
        self.janelas.pop(hwnd, None)
