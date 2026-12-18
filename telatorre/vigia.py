"""Vigia: mantém cada zona do layout ativo com sua janela aberta, no lugar e respondendo."""

from __future__ import annotations

import logging
import math
from enum import Enum
from typing import Callable

from telatorre.estado import EstadoZona
from telatorre.modelo import Config, Retangulo, Zona, chave_conteudo, grupo_janelas
from telatorre.parede import parede_confere, retangulo_da_zona
from telatorre.sistema import Sistema

log = logging.getLogger("telatorre.vigia")

TOLERANCIA_PX = 2
VIDA_CURTA_S = 120
ESPERA_MAXIMA_S = 300


class StatusVigia(Enum):
    ATIVO = "ativo"
    MANUTENCAO = "manutencao"
    CONFIG_ABERTA = "config_aberta"
    PAREDE_NAO_CONFERE = "parede_nao_confere"
    SEM_LAYOUT = "sem_layout"


def _fora_do_lugar(atual: Retangulo, destino: Retangulo) -> bool:
    return any(
        abs(a - b) > TOLERANCIA_PX
        for a, b in (
            (atual.x, destino.x),
            (atual.y, destino.y),
            (atual.largura, destino.largura),
            (atual.altura, destino.altura),
        )
    )


def _espera(falhas: int) -> float:
    return min(5 * 2 ** min(falhas, 10), ESPERA_MAXIMA_S)


class Vigia:
    def __init__(
        self,
        sistema: Sistema,
        config: Config,
        estado: dict[str, EstadoZona],
        relogio: Callable[[], float],
        ao_mudar_estado: Callable[[dict[str, EstadoZona]], None] = lambda e: None,
    ):
        self.sistema = sistema
        self.config = config
        self.estado = estado
        self.relogio = relogio
        self.ao_mudar_estado = ao_mudar_estado
        self.manutencao_ate: float | None = None
        self.config_aberta = False
        self.status: StatusVigia | None = None
        self._topo_solto = False
        self._validar_estado_carregado()

    # ---------- consultas ----------

    def _zonas_ativas(self) -> list[Zona]:
        layout = self.config.layout(self.config.layout_ativo)
        return layout.zonas if layout else []

    def _validar_estado_carregado(self) -> None:
        zonas = {z.id: z for z in self._zonas_ativas()}
        for zona_id in list(self.estado):
            e = self.estado[zona_id]
            zona = zonas.get(zona_id)
            if zona is None or zona.conteudo is None or not e.hwnd:
                del self.estado[zona_id]
            elif not self.sistema.pertence(e.hwnd, zona.conteudo):
                log.info("Janela salva da zona %s não é mais dela; ignorando", zona.nome)
                del self.estado[zona_id]
            else:
                e.visto_em = self.relogio()

    def _motivo_pausa(self) -> StatusVigia | None:
        if self.config.layout(self.config.layout_ativo) is None:
            return StatusVigia.SEM_LAYOUT
        if self.config_aberta:
            return StatusVigia.CONFIG_ABERTA
        if self.manutencao_ate is not None:
            if self.relogio() < self.manutencao_ate:
                return StatusVigia.MANUTENCAO
            self.manutencao_ate = None
            log.info("Modo manutenção terminou")
        if not parede_confere(self.config.parede, self.sistema.monitores()):
            return StatusVigia.PAREDE_NAO_CONFERE
        return None

    # ---------- laço ----------

    def tick(self) -> StatusVigia:
        status = self._motivo_pausa() or StatusVigia.ATIVO
        if status != self.status:
            log.info("Status do vigia: %s", status.value)
            self.status = status
        # configurando ou em manutenção, as janelas "sempre no topo" deixam de ficar por cima, senão a
        # configuração e o que a pessoa abrir para conferir (bloco de notas, explorador...) ficam por baixo
        soltar = status in (StatusVigia.CONFIG_ABERTA, StatusVigia.MANUTENCAO)
        if soltar != self._topo_solto:
            self._topo_solto = soltar
            self._aplicar_topo(not soltar)
        if status != StatusVigia.ATIVO:
            return status
        mudou = False
        for zona in self._zonas_ativas():
            if zona.conteudo is None:
                continue
            try:
                mudou |= self._cuidar(zona)
            except Exception:  # uma zona com problema não pode parar as outras
                log.exception("Erro ao cuidar da zona %s", zona.nome)
        if mudou:
            self.ao_mudar_estado(self.estado)
        return status

    def _outra_zona_abrindo(self, zona: Zona) -> bool:
        grupo = grupo_janelas(zona.conteudo)
        for outra in self._zonas_ativas():
            if outra.id == zona.id or outra.conteudo is None:
                continue
            e = self.estado.get(outra.id)
            if e and e.abriu_em is not None and grupo_janelas(outra.conteudo) == grupo:
                return True
        return False

    def _hwnds_de_outras(self, zona_id: str) -> set[int]:
        return {e.hwnd for z, e in self.estado.items() if z != zona_id and e.hwnd}

    def _cuidar(self, zona: Zona) -> bool:
        agora = self.relogio()
        e = self.estado.setdefault(zona.id, EstadoZona())
        destino = retangulo_da_zona(self.config.parede, zona.paineis)
        info = self.sistema.info_janela(e.hwnd) if e.hwnd else None

        if info is None:
            mudou = False
            if e.hwnd is not None:
                viveu = agora - e.visto_em if e.visto_em is not None else math.inf
                e.falhas = e.falhas + 1 if viveu < VIDA_CURTA_S else 0
                log.warning("Janela da zona %s sumiu (falhas seguidas: %d)", zona.nome, e.falhas)
                e.hwnd = None
                e.travada_desde = None
                e.proxima_tentativa = max(e.proxima_tentativa, agora + _espera(e.falhas - 1)) if e.falhas else 0.0
                mudou = True
            if self._outra_zona_abrindo(zona):
                return mudou  # só uma abertura por perfil/processo de cada vez, para não trocar janelas
            ignorar = self._hwnds_de_outras(zona.id)
            if e.abriu_em is not None:
                ignorar |= e.antes
            achado = self.sistema.encontrar_janela(zona.conteudo, ignorar)
            if achado:
                e.hwnd = achado
                e.visto_em = agora
                e.abriu_em = None
                e.pid_aberto = None
                e.antes = set()
                e.erro = None
                log.info("Zona %s: janela encontrada", zona.nome)
                self.sistema.posicionar(achado, destino, zona.sem_bordas, zona.no_topo)
                return True
            if e.abriu_em is not None:
                if agora - e.abriu_em < self.config.ajustes.timeout_abertura_s:
                    return mudou
                if e.pid_aberto is not None and self.sistema.processo_vivo(e.pid_aberto):
                    if not e.erro:
                        e.erro = ("O programa abriu, mas a janela dele não foi reconhecida. Confira o nome do "
                                  "processo e o trecho do título.")
                        log.warning("Zona %s: %s", zona.nome, e.erro)
                    return mudou  # não abre outra cópia enquanto a anterior está rodando
                e.falhas += 1
                e.abriu_em = None
                e.pid_aberto = None
                e.antes = set()
                e.proxima_tentativa = agora + _espera(e.falhas)
                log.warning("Zona %s: abriu e fechou sem mostrar janela (falhas seguidas: %d)", zona.nome, e.falhas)
                return mudou
            if agora >= e.proxima_tentativa:
                e.antes = self.sistema.janelas_do_grupo(zona.conteudo)
                try:
                    e.pid_aberto = self.sistema.abrir(zona.conteudo, destino)
                except Exception as erro:  # caminho errado, argumento inválido...
                    e.erro = str(erro)
                    e.abriu_em = None
                    e.pid_aberto = None
                    e.proxima_tentativa = agora + _espera(e.falhas)
                    e.falhas += 1
                    log.error("Zona %s: não consegui abrir: %s", zona.nome, erro)
                else:
                    e.erro = None
                    e.abriu_em = agora
                    e.proxima_tentativa = agora + _espera(e.falhas)
                    log.info("Zona %s: abrindo", zona.nome)
            return mudou

        if self.sistema.travada(e.hwnd):
            if e.travada_desde is None:
                e.travada_desde = agora
                log.warning("Zona %s: janela não responde", zona.nome)
            elif agora - e.travada_desde >= self.config.ajustes.tempo_travada_s:
                log.error("Zona %s: travada há %ds, fechando para reabrir", zona.nome, agora - e.travada_desde)
                self.sistema.fechar(e.hwnd, zona.conteudo, forcar=True)
                if e.visto_em is not None and agora - e.visto_em >= VIDA_CURTA_S + self.config.ajustes.tempo_travada_s:
                    e.falhas = 0
                e.proxima_tentativa = agora + _espera(e.falhas)
                e.falhas += 1
                e.hwnd = None
                e.travada_desde = None
                return True
            return False

        e.travada_desde = None
        if (info.minimizada or _fora_do_lugar(info.retangulo, destino)) and agora >= e.recuo_ate:
            self.sistema.posicionar(e.hwnd, destino, zona.sem_bordas, zona.no_topo)
            log.info("Zona %s: janela devolvida ao lugar", zona.nome)
        return False

    def _aplicar_topo(self, no_topo: bool) -> None:
        for zona in self._zonas_ativas():
            e = self.estado.get(zona.id)
            if zona.no_topo and e and e.hwnd:
                try:
                    self.sistema.definir_topo(e.hwnd, no_topo)
                except Exception:
                    log.exception("Não consegui mudar o 'sempre no topo' da zona %s", zona.nome)

    # ---------- comandos ----------

    def fechar_tudo(self) -> None:
        """Ao sair do TelaTorre: pede para fechar as janelas das zonas (só as que ele cuida)."""
        for zona in self._zonas_ativas():
            e = self.estado.get(zona.id)
            if zona.conteudo is not None and e and e.hwnd and self.sistema.info_janela(e.hwnd) is not None:
                self.sistema.fechar(e.hwnd, zona.conteudo, forcar=False)
                log.info("Zona %s: janela fechada ao sair", zona.nome)
        self.estado.clear()
        self.ao_mudar_estado(self.estado)

    def arrumar_tudo(self) -> StatusVigia:
        self.manutencao_ate = None
        for e in self.estado.values():
            e.recuo_ate = 0.0
            e.proxima_tentativa = 0.0
            e.falhas = 0
        log.info("Arrumar tudo agora")
        return self.tick()

    def entrar_manutencao(self) -> None:
        self.manutencao_ate = self.relogio() + self.config.ajustes.manutencao_min * 60
        log.info("Modo manutenção ligado")

    def sair_manutencao(self) -> None:
        self.manutencao_ate = None
        log.info("Modo manutenção desligado")

    def registrar_movimento_manual(self, hwnd: int) -> None:
        for e in self.estado.values():
            if e.hwnd == hwnd:
                e.recuo_ate = self.relogio() + self.config.ajustes.recuo_s

    def ativar_layout(self, nome: str) -> None:
        if self.config.layout(nome) is None:
            raise ValueError(f"Layout {nome!r} não existe.")
        antigas = self._zonas_ativas()
        self.config.layout_ativo = nome
        self._reconciliar(antigas, self._zonas_ativas())
        log.info("Layout ativo: %s", nome)

    def trocar_config(self, config: Config) -> None:
        antigas = self._zonas_ativas()
        self.config = config
        self._reconciliar(antigas, self._zonas_ativas())

    def _reconciliar(self, antigas: list[Zona], novas: list[Zona]) -> None:
        novas_por_id = {z.id: z for z in novas}
        livres = {z.id: z for z in novas if z.conteudo is not None}
        sobras: list[tuple[Zona, int]] = []
        for zona in antigas:
            nova = novas_por_id.get(zona.id)
            if nova is not None and nova.conteudo is not None and chave_conteudo(nova.conteudo) == chave_conteudo(zona.conteudo):
                livres.pop(zona.id, None)
                continue
            e = self.estado.pop(zona.id, None)
            if e and e.hwnd:
                sobras.append((zona, e.hwnd))
        agora = self.relogio()
        for zona, hwnd in sobras:
            alvo = next(
                (z for z in livres.values() if chave_conteudo(z.conteudo) == chave_conteudo(zona.conteudo)),
                None,
            )
            if alvo is not None:
                self.estado[alvo.id] = EstadoZona(hwnd=hwnd, visto_em=agora)
                del livres[alvo.id]
            elif self.sistema.info_janela(hwnd) is not None:
                self.sistema.fechar(hwnd, zona.conteudo, forcar=False)
                log.info("Zona %s saiu do layout; janela fechada", zona.nome)
        for zona_id in list(self.estado):
            if zona_id not in novas_por_id:
                del self.estado[zona_id]
        self.ao_mudar_estado(self.estado)
