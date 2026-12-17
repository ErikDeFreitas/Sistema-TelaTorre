"""Operações em janelas do Windows: listar, posicionar, ver se travou, fechar e observar movimentos."""

from __future__ import annotations

import ctypes
import logging
from ctypes import wintypes
from typing import Callable

from telatorre import _win32 as w
from telatorre.modelo import Retangulo
from telatorre.sistema import JanelaInfo

log = logging.getLogger("telatorre.janelas")


def pid_de(hwnd: int) -> int:
    pid = wintypes.DWORD()
    w.GetWindowThreadProcessId(hwnd, ctypes.byref(pid))
    return pid.value


def _titulo(hwnd: int) -> str:
    tamanho = w.GetWindowTextLengthW(hwnd)
    buffer = ctypes.create_unicode_buffer(tamanho + 1)
    w.GetWindowTextW(hwnd, buffer, tamanho + 1)
    return buffer.value


def _classe(hwnd: int) -> str:
    buffer = ctypes.create_unicode_buffer(256)
    w.GetClassNameW(hwnd, buffer, 256)
    return buffer.value


def responde(hwnd: int, espera_ms: int = 200) -> bool:
    """Pergunta à janela se ela está processando mensagens, sem ficar preso se ela travou."""
    resultado = ctypes.c_size_t()
    return bool(w.SendMessageTimeoutW(hwnd, w.WM_NULL, 0, 0, w.SMTO_ABORTIFHUNG, espera_ms, ctypes.byref(resultado)))


def _ret_janela(hwnd: int) -> wintypes.RECT:
    r = wintypes.RECT()
    w.GetWindowRect(hwnd, ctypes.byref(r))
    return r


def _ret_visivel(hwnd: int) -> wintypes.RECT:
    r = wintypes.RECT()
    if w.DwmGetWindowAttribute(hwnd, w.DWMWA_EXTENDED_FRAME_BOUNDS, ctypes.byref(r), ctypes.sizeof(r)) != 0:
        return _ret_janela(hwnd)
    return r


def _escondida_pelo_dwm(hwnd: int) -> bool:
    valor = wintypes.DWORD()
    w.DwmGetWindowAttribute(hwnd, w.DWMWA_CLOAKED, ctypes.byref(valor), ctypes.sizeof(valor))
    return valor.value != 0


def info(hwnd: int) -> JanelaInfo | None:
    if not hwnd or not w.IsWindow(hwnd):
        return None
    r = _ret_visivel(hwnd)
    return JanelaInfo(
        hwnd=hwnd,
        pid=pid_de(hwnd),
        titulo=_titulo(hwnd),
        retangulo=Retangulo(r.left, r.top, r.right - r.left, r.bottom - r.top),
        minimizada=bool(w.IsIconic(hwnd)),
        classe=_classe(hwnd),
    )


def _janela_principal(hwnd: int) -> bool:
    if not w.IsWindowVisible(hwnd) or w.GetWindow(hwnd, w.GW_OWNER):
        return False
    if w.GetWindowLongPtrW(hwnd, w.GWL_EXSTYLE) & w.WS_EX_TOOLWINDOW:
        return False
    return w.GetWindowTextLengthW(hwnd) > 0 and not _escondida_pelo_dwm(hwnd)


def listar(pids: set[int] | None = None) -> list[JanelaInfo]:
    encontradas: list[JanelaInfo] = []

    def coletar(hwnd, _dados):
        if _janela_principal(hwnd) and (pids is None or pid_de(hwnd) in pids):
            dados = info(hwnd)
            if dados:
                encontradas.append(dados)
        return True

    w.EnumWindows(w.WNDENUMPROC(coletar), 0)
    return encontradas


def _aplicar(hwnd: int, x: int, y: int, largura: int, altura: int, no_topo: bool) -> None:
    depois_de = w.HWND_TOPMOST if no_topo else w.HWND_NOTOPMOST
    flags = w.SWP_NOACTIVATE | w.SWP_FRAMECHANGED | w.SWP_SHOWWINDOW
    w.SetWindowPos(hwnd, depois_de, x, y, largura, altura, flags)


def posicionar(hwnd: int, destino: Retangulo, sem_bordas: bool, no_topo: bool) -> bool:
    """Coloca a janela no destino. Devolve False (sem mexer) se a janela não está respondendo,
    para o TelaTorre não ficar preso esperando um programa travado."""
    if not responde(hwnd):
        log.info("Janela %s não respondeu; fica para a próxima volta", hwnd)
        return False
    if w.IsIconic(hwnd) or w.IsZoomed(hwnd):
        w.ShowWindow(hwnd, w.SW_RESTORE)
    if sem_bordas:
        estilo = w.GetWindowLongPtrW(hwnd, w.GWL_STYLE)
        novo = estilo & ~(w.WS_CAPTION | w.WS_THICKFRAME)
        if novo != estilo:
            w.SetWindowLongPtrW(hwnd, w.GWL_STYLE, novo)
    _aplicar(hwnd, destino.x, destino.y, destino.largura, destino.altura, no_topo)
    # compensa as bordas invisíveis (Windows 10/11) para a parte visível encaixar exato
    jan, vis = _ret_janela(hwnd), _ret_visivel(hwnd)
    esq, topo = vis.left - jan.left, vis.top - jan.top
    dir_, baixo = jan.right - vis.right, jan.bottom - vis.bottom
    if esq or topo or dir_ or baixo:
        _aplicar(
            hwnd,
            destino.x - esq,
            destino.y - topo,
            destino.largura + esq + dir_,
            destino.altura + topo + baixo,
            no_topo,
        )
    return True


def minimizar(hwnd: int) -> None:
    w.ShowWindow(hwnd, w.SW_MINIMIZE)


def travada(hwnd: int) -> bool:
    return bool(w.IsHungAppWindow(hwnd))


def pedir_fechar(hwnd: int) -> None:
    w.PostMessageW(hwnd, w.WM_CLOSE, 0, 0)


class ObservadorMovimento:
    """Avisa quando alguém termina de arrastar/redimensionar uma janela com o mouse."""

    def __init__(self, callback: Callable[[int], None]):
        self._callback = callback
        self._gancho = None
        self._proc = w.WINEVENTPROC(self._evento)  # manter a referência viva

    def _evento(self, _gancho, _evento, hwnd, _obj, _filho, _thread, _tempo):
        try:
            if hwnd:
                self._callback(hwnd)
        except Exception:
            log.exception("Erro ao tratar movimento manual")

    def iniciar(self) -> None:
        if self._gancho is None:
            self._gancho = w.SetWinEventHook(
                w.EVENT_SYSTEM_MOVESIZEEND,
                w.EVENT_SYSTEM_MOVESIZEEND,
                None,
                self._proc,
                0,
                0,
                w.WINEVENT_OUTOFCONTEXT | w.WINEVENT_SKIPOWNPROCESS,
            )

    def parar(self) -> None:
        if self._gancho:
            w.UnhookWinEvent(self._gancho)
            self._gancho = None
