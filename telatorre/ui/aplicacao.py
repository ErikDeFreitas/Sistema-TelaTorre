"""Sobe a interface: instância única, bandeja, vigia no QTimer e janela de configuração."""

from __future__ import annotations

import copy
import logging
import sys
import time
from collections.abc import Callable
from datetime import datetime, timedelta

from PySide6.QtCore import QTimer
from PySide6.QtNetwork import QLocalServer, QLocalSocket
from PySide6.QtWidgets import QApplication, QMessageBox

from telatorre import VERSAO, caminhos, dpi, monitores
from telatorre.estado import carregar_estado, salvar_estado
from telatorre.janelas import ObservadorMovimento
from telatorre.modelo import Config, carregar_config, salvar_config
from telatorre.parede import layout_inicial, parede_padrao
from telatorre.registro import configurar_log
from telatorre.sistema_windows import SistemaWindows
from telatorre.ui.atualizacao import Atualizacao
from telatorre.ui.bandeja import Bandeja
from telatorre.ui.dialogo_senha import pedir_senha
from telatorre.vigia import StatusVigia, Vigia

log = logging.getLogger("telatorre.app")

NOME_INSTANCIA = "TelaTorre-instancia"

TEXTOS_STATUS = {
    StatusVigia.ATIVO: "TelaTorre – ativo",
    StatusVigia.CONFIG_ABERTA: "TelaTorre – pausado enquanto a configuração está aberta",
    StatusVigia.SEM_LAYOUT: "TelaTorre – nenhum layout ativo",
    StatusVigia.PAREDE_NAO_CONFERE: "TelaTorre – as telas não batem com a configuração",
}


def sincronizar_senha(config: Config, caminho) -> None:
    """Usa a senha gravada no disco (redefinir-senha pode tê-la apagado com o TelaTorre aberto)."""
    disco = carregar_config(caminho)
    if disco is not None:
        config.senha_hash = disco.senha_hash


def config_inicial() -> Config:
    parede = parede_padrao(monitores.listar())
    layout = layout_inicial(parede)
    return Config(parede=parede, layouts=[layout], layout_ativo=layout.nome)


class Controlador:
    def __init__(self, app: QApplication, config: Config):
        self.app = app
        self.janela = None
        estado = carregar_estado(caminhos.caminho_estado())
        self.vigia = Vigia(
            SistemaWindows(lambda: self.vigia.config),
            config,
            estado,
            time.monotonic,
            ao_mudar_estado=lambda e: salvar_estado(e, caminhos.caminho_estado()),
        )
        self.bandeja = Bandeja(self)
        self.bandeja.show()
        self.timer = QTimer()
        self.timer.timeout.connect(self.tick)
        self._ajustar_timer()
        self.observador = ObservadorMovimento(self.vigia.registrar_movimento_manual)
        self.observador.iniciar()
        QTimer.singleShot(0, self.tick)
        self.atualizacao = Atualizacao(self)
        self.atualizacao.iniciar()
        self.timer_atualizacao = QTimer()
        self.timer_atualizacao.timeout.connect(self.atualizacao.verificar_se_hora)
        self.timer_atualizacao.start(60 * 1000)  # confere a cada minuto se já é hora de procurar
        QTimer.singleShot(30 * 1000, self.atualizacao.verificar_se_hora)  # primeira busca logo após abrir

    def _ajustar_timer(self) -> None:
        self.timer.start(max(1, self.vigia.config.ajustes.intervalo_vigia_s) * 1000)

    def _salvar(self, config: Config) -> None:
        salvar_config(config, caminhos.caminho_config())

    def _autorizado(self) -> bool:
        sincronizar_senha(self.vigia.config, caminhos.caminho_config())
        return pedir_senha(self.vigia.config, self._salvar)

    def _texto_status(self, status: StatusVigia) -> str:
        if status == StatusVigia.MANUTENCAO and self.vigia.manutencao_ate is not None:
            fim = datetime.now() + timedelta(seconds=self.vigia.manutencao_ate - time.monotonic())
            return f"TelaTorre – em manutenção até {fim:%H:%M}"
        return TEXTOS_STATUS.get(status, "TelaTorre")

    def tick(self) -> None:
        status = self.vigia.tick()
        self.bandeja.atualizar(status, self._texto_status(status))

    # ---------- ações do menu ----------

    def arrumar(self) -> None:
        status = self.vigia.arrumar_tudo()
        self.bandeja.atualizar(status, self._texto_status(status))

    def alternar_manutencao(self, pedir: bool = True) -> None:
        if pedir and not self._autorizado():
            return
        if self.vigia.manutencao_ate is None:
            self.vigia.entrar_manutencao()
        else:
            self.vigia.sair_manutencao()
        self.tick()

    def trocar_layout(self, nome: str) -> None:
        if nome == self.vigia.config.layout_ativo or not self._autorizado():
            return
        self.vigia.ativar_layout(nome)
        self._salvar(self.vigia.config)
        self.tick()

    def abrir_configuracao(self) -> None:
        if self.janela is not None:
            self.janela.raise_()
            self.janela.activateWindow()
            return
        if not self._autorizado():
            return
        from telatorre.ui.janela_config import JanelaConfig

        self.vigia.config_aberta = True
        self.tick()
        self.janela = JanelaConfig(self)
        self.janela.finished.connect(self._configuracao_fechada)
        self.janela.show()
        self.janela.raise_()
        self.janela.activateWindow()

    def _configuracao_fechada(self, *_):
        self.janela = None
        self.vigia.config_aberta = False
        self.tick()

    def aplicar_config(self, nova: Config) -> None:
        nova = copy.deepcopy(nova)
        self._salvar(nova)
        ativo_mudou = nova.layout_ativo != self.vigia.config.layout_ativo
        self.vigia.trocar_config(nova)
        self._ajustar_timer()
        log.info("Configuração salva%s", f"; layout ativo: {nova.layout_ativo}" if ativo_mudou else "")

    def procurar_atualizacao(self) -> None:
        if self._autorizado():
            self.atualizacao.procurar_agora()

    def preparar_saida(self) -> None:
        """Antes de trocar o exe: grava onde estão as janelas para a versão nova retomá-las."""
        salvar_estado(self.vigia.estado, caminhos.caminho_estado())

    def sair(self) -> None:
        if not self._autorizado():
            return
        log.info("TelaTorre encerrado pelo menu")
        self.timer.stop()
        self.vigia.fechar_tudo()
        self.observador.parar()
        self.bandeja.hide()
        self.app.quit()


def _avisar_instancia_existente() -> bool:
    socket = QLocalSocket()
    socket.connectToServer(NOME_INSTANCIA)
    if not socket.waitForConnected(500):
        return False
    socket.write(b"mostrar")
    socket.flush()
    socket.waitForBytesWritten(1000)
    socket.disconnectFromServer()
    return True


def aguardar_instancia_sair(existe: Callable[[], bool], esperar: Callable[[float], None],
                            relogio: Callable[[], float], limite_s: float = 15) -> bool:
    """Depois de uma atualização: espera a versão antiga liberar a instância única. True se liberou."""
    fim = relogio() + limite_s
    while existe():
        if relogio() >= fim:
            return False
        esperar(0.25)
    return True


def _instancia_existe() -> bool:
    socket = QLocalSocket()
    socket.connectToServer(NOME_INSTANCIA)
    ligado = socket.waitForConnected(200)
    socket.abort()
    return ligado


def executar(apos_atualizar: bool = False) -> int:
    dpi.garantir_dpi_por_monitor()
    if getattr(sys, "frozen", False):
        import ctypes

        ctypes.windll.kernel32.SetDllDirectoryW(None)  # programas abertos não herdam a pasta do exe
    app = QApplication(sys.argv)
    app.setApplicationName("TelaTorre")
    app.setQuitOnLastWindowClosed(False)
    from telatorre.ui.estilo import aplicar_tema

    aplicar_tema(app)
    if apos_atualizar and not aguardar_instancia_sair(_instancia_existe, time.sleep, time.monotonic):
        return 0  # a versão antiga não saiu; ela continua rodando
    if _avisar_instancia_existente():
        return 0
    QLocalServer.removeServer(NOME_INSTANCIA)
    servidor = QLocalServer()
    servidor.listen(NOME_INSTANCIA)

    configurar_log(caminhos.pasta_logs())
    log.info("TelaTorre %s iniciando", VERSAO)
    config = carregar_config(caminhos.caminho_config())
    if config is None:
        config = config_inicial()
        salvar_config(config, caminhos.caminho_config())
        log.info("Configuração inicial criada")
    if not QApplication.instance() or not Bandeja.isSystemTrayAvailable():
        QMessageBox.critical(None, "TelaTorre", "A área de notificação do Windows não está disponível.")
        return 1
    controlador = Controlador(app, config)

    def nova_conexao():
        conexao = servidor.nextPendingConnection()
        conexao.waitForReadyRead(500)
        pedido = bytes(conexao.readAll())
        conexao.disconnectFromServer()
        if pedido == b"mostrar":  # a versão nova só sonda; não abre a configuração
            controlador.abrir_configuracao()

    servidor.newConnection.connect(nova_conexao)
    return app.exec()
