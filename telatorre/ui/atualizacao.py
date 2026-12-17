"""Procura versão nova de tempos em tempos; achou, mostra a barra de progresso, troca o exe e reinicia."""

from __future__ import annotations

import logging
import os
import sys
import threading
import time
from collections.abc import Callable
from pathlib import Path

from PySide6.QtCore import QObject, Qt, Signal
from PySide6.QtGui import QGuiApplication
from PySide6.QtWidgets import QDialog, QLabel, QMessageBox, QProgressBar, QVBoxLayout

from telatorre import NOME_EXE, REPOSITORIO, VERSAO, atualizador

log = logging.getLogger("telatorre.atualizacao")


def _mb(n: int) -> str:
    return f"{n / (1024 * 1024):.1f}".replace(".", ",")


class DialogoAtualizacao(QDialog):
    """Por cima de tudo, no monitor mais à esquerda. Sem cancelar: só `encerrar()` fecha."""

    def __init__(self, versao: str):
        super().__init__(None, Qt.WindowType.Dialog | Qt.WindowType.CustomizeWindowHint
                         | Qt.WindowType.WindowTitleHint | Qt.WindowType.WindowStaysOnTopHint)
        self.setWindowTitle("TelaTorre – atualização")
        self._liberado = False
        self.texto = QLabel(f"Atualizando o TelaTorre para a versão {versao}.\n"
                            "As janelas da parede continuam abertas; o TelaTorre reinicia ao terminar.")
        self.barra = QProgressBar()
        self.barra.setRange(0, 0)  # indeterminada até saber o total
        self.barra.setMinimumWidth(420)
        self.texto_mb = QLabel("")
        caixa = QVBoxLayout(self)
        for w in (self.texto, self.barra, self.texto_mb):
            caixa.addWidget(w)

    def mostrar(self) -> None:
        self.adjustSize()
        telas = sorted(QGuiApplication.screens(), key=lambda t: (t.geometry().x(), t.geometry().y()))
        if telas:
            self.move(telas[0].availableGeometry().center() - self.rect().center())
        self.show()
        self.raise_()

    def definir_progresso(self, lidos: int, total: int) -> None:
        if total > 0:
            self.barra.setRange(0, 100)
            self.barra.setValue(min(100, lidos * 100 // total))
            self.texto_mb.setText(f"{_mb(lidos)} de {_mb(total)} MB")
        else:
            self.barra.setRange(0, 0)
            self.texto_mb.setText(f"{_mb(lidos)} MB")

    def encerrar(self) -> None:
        self._liberado = True
        self.close()

    def reject(self) -> None:  # Esc
        if self._liberado:
            super().reject()

    def closeEvent(self, evento) -> None:
        if self._liberado:
            super().closeEvent(evento)
        else:
            evento.ignore()


def _em_thread(funcao, *args) -> None:
    threading.Thread(target=funcao, args=args, daemon=True).start()


def _encerrar_processo() -> None:
    os._exit(0)


def _caixa(texto: str) -> None:
    QMessageBox.information(None, "TelaTorre – atualização", texto)


class Atualizacao(QObject):
    encontrada = Signal(object, bool)   # info, manual
    em_dia = Signal(bool)               # manual
    progresso = Signal(int, int)        # lidos, total
    pronto = Signal(str, str, bool)     # versão, caminho do .novo, manual
    falhou = Signal(str, bool)          # mensagem segura, manual

    def __init__(self, controlador, *, buscar=atualizador.buscar_atualizacao,
                 baixar=atualizador.baixar_e_verificar, aplicar=atualizador.aplicar_e_reiniciar,
                 encerrar: Callable[[], None] = _encerrar_processo, congelado: bool | None = None,
                 relogio: Callable[[], float] = time.monotonic,
                 em_segundo_plano: Callable = _em_thread, avisar: Callable[[str], None] = _caixa):
        super().__init__()
        self.controlador = controlador
        self.buscar, self.baixar, self.aplicar, self.encerrar = buscar, baixar, aplicar, encerrar
        self.congelado = getattr(sys, "frozen", False) if congelado is None else congelado
        self.relogio, self.em_segundo_plano, self.avisar = relogio, em_segundo_plano, avisar
        self.ultima: float | None = None
        self.ocupado = False
        self.dialogo: DialogoAtualizacao | None = None
        self.encontrada.connect(self._ao_encontrada)
        self.em_dia.connect(self._ao_em_dia)
        self.progresso.connect(self._ao_progresso)
        self.pronto.connect(self._ao_pronto)
        self.falhou.connect(self._ao_falhou)

    # ---------- quando procurar ----------

    def _pausado(self) -> bool:
        v = self.controlador.vigia
        return v.manutencao_ate is not None or bool(v.config_aberta)

    def iniciar(self) -> None:
        if self.congelado:
            atualizador.limpar_temporarios()

    def verificar_se_hora(self) -> None:
        ajustes = self.controlador.vigia.config.ajustes
        if not self.congelado or not ajustes.atualizar_automatico or self.ocupado or self._pausado():
            return
        if not atualizador.hora_de_verificar(self.relogio(), self.ultima, ajustes.intervalo_atualizacao_h):
            return
        self._procurar(manual=False)

    def procurar_agora(self) -> None:
        if not self.congelado:
            self.avisar("Só o TelaTorre.exe se atualiza; rodando pelo Python não há o que trocar.")
            return
        if not self.ocupado:
            self._procurar(manual=True)

    def _procurar(self, manual: bool) -> None:
        self.ocupado = True
        self.ultima = self.relogio()
        self.em_segundo_plano(self._buscar, manual)

    def _buscar(self, manual: bool) -> None:  # thread
        try:
            info = self.buscar(REPOSITORIO, NOME_EXE, VERSAO)
        except atualizador.ErroAtualizacao as e:
            self.falhou.emit(f"Não foi possível procurar atualização: {e}.", manual)
            return
        except Exception as e:  # noqa: BLE001 - nunca derruba o TelaTorre
            log.warning("Busca de atualização falhou (%s)", type(e).__name__, exc_info=True)
            self.falhou.emit("Não foi possível procurar atualização.", manual)
            return
        if info:
            self.encontrada.emit(info, manual)
        else:
            self.em_dia.emit(manual)

    # ---------- respostas, na thread da interface ----------

    def _ao_em_dia(self, manual: bool) -> None:
        self.ocupado = False
        log.info("Atualização: já está na versão mais nova (%s)", VERSAO)
        if manual:
            self.avisar(f"O TelaTorre já está na versão mais nova ({VERSAO}).")

    def _ao_encontrada(self, info: dict, manual: bool) -> None:
        if not manual and self._pausado():
            log.info("Atualização %s adiada: manutenção ou configuração aberta", info["versao"])
            self.ocupado = False
            self.ultima = None  # tenta assim que liberar
            return
        log.info("Nova versão %s encontrada. Baixando...", info["versao"])
        self.dialogo = DialogoAtualizacao(info["versao"])
        self.dialogo.mostrar()
        self.em_segundo_plano(self._baixar, info, manual)

    def _baixar(self, info: dict, manual: bool) -> None:  # thread
        novo = Path(sys.executable).with_name(NOME_EXE + ".novo") if self.congelado else Path(NOME_EXE + ".novo")
        try:
            self.baixar(info, novo, self.progresso.emit)
        except atualizador.ErroAtualizacao as e:
            self.falhou.emit(f"Atualização não realizada: {e}", manual)
            return
        except Exception as e:  # noqa: BLE001
            log.warning("Download da atualização falhou (%s)", type(e).__name__, exc_info=True)
            self.falhou.emit("Atualização não realizada: não foi possível baixar.", manual)
            return
        self.pronto.emit(info["versao"], str(novo), manual)

    def _ao_progresso(self, lidos: int, total: int) -> None:
        if self.dialogo:
            self.dialogo.definir_progresso(lidos, total)

    def _fechar_dialogo(self) -> None:
        if self.dialogo:
            self.dialogo.encerrar()
            self.dialogo.deleteLater()
            self.dialogo = None

    def _ao_falhou(self, mensagem: str, manual: bool) -> None:
        self._fechar_dialogo()
        self.ocupado = False
        log.warning("%s", mensagem)
        if manual:
            self.avisar(f"{mensagem}\nO TelaTorre continua na versão {VERSAO}.")

    def _ao_pronto(self, versao: str, caminho: str, manual: bool) -> None:
        novo = Path(caminho)
        self._fechar_dialogo()
        self.controlador.preparar_saida()
        try:
            self.aplicar(novo)
        except atualizador.ErroAtualizacao as e:
            novo.unlink(missing_ok=True)
            self._ao_falhou(f"Atualização não realizada: {e}", manual)
            return
        except OSError:
            # o exe já foi trocado: a versão nova vale na próxima abertura; esta segue vigiando a parede
            log.exception("Versão %s instalada, mas o reinício falhou; continua na versão atual", versao)
            return
        log.info("Atualizado para a versão %s; reiniciando", versao)
        self.encerrar()
