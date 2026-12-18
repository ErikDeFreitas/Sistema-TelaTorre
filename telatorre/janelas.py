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


# Janelas do Edge/Chrome desenham a própria barra de título (ícone, nome, minimizar, fechar) dentro da
# janela: tirar a moldura do Windows não a tira. Nas zonas "sem bordas", o TelaTorre encaixa a área da
# página (esta janela filha) na zona e recorta o resto da janela com SetWindowRgn.
_CLASSE_PAGINA = "Chrome_RenderWidgetHostHWND"


def _ret_pagina(hwnd: int) -> wintypes.RECT | None:
    pagina = w.FindWindowExW(hwnd, None, _CLASSE_PAGINA, None)
    return _ret_janela(pagina) if pagina else None


def _sem_moldura(hwnd: int) -> bool:
    return not w.GetWindowLongPtrW(hwnd, w.GWL_STYLE) & w.WS_CAPTION


def _recorte_atual(hwnd: int) -> tuple[int, int, int, int] | None:
    rgn = w.CreateRectRgn(0, 0, 0, 0)
    try:
        if w.GetWindowRgn(hwnd, rgn) == w.REGION_ERROR:
            return None
        caixa = wintypes.RECT()
        w.GetRgnBox(rgn, ctypes.byref(caixa))
        return caixa.left, caixa.top, caixa.right, caixa.bottom
    finally:
        w.DeleteObject(rgn)


def _definir_recorte(hwnd: int, caixa: tuple[int, int, int, int] | None) -> None:
    """Caixa em coordenadas da janela; None tira o recorte. O Windows passa a ser dono da região."""
    w.SetWindowRgn(hwnd, w.CreateRectRgn(*caixa) if caixa else None, True)


def _ret_visivel(hwnd: int) -> wintypes.RECT:
    """A parte da janela que aparece na tela: para o Edge sem moldura, só a página."""
    if _sem_moldura(hwnd):
        pagina = _ret_pagina(hwnd)
        if pagina is not None:
            return pagina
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


_TENTATIVAS_ENCAIXE = 3


def _aplicar(hwnd: int, x: int, y: int, largura: int, altura: int, no_topo: bool, sem_limite: bool = False) -> None:
    depois_de = w.HWND_TOPMOST if no_topo else w.HWND_NOTOPMOST
    flags = w.SWP_NOACTIVATE | w.SWP_FRAMECHANGED | w.SWP_SHOWWINDOW
    if sem_limite:
        # O Windows não deixa a janela passar da altura das telas (+22 px). O Edge sem barra precisa
        # passar: a barra dele fica escondida acima da zona. Sem isso, numa zona da altura das telas
        # a página fica cortada, o vigia acha que saiu do lugar e reposiciona a cada volta (pisca).
        flags |= w.SWP_NOSENDCHANGING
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
    edge_sem_barra = sem_bordas and _ret_pagina(hwnd) is not None
    # Reaplica até a parte visível encaixar exato. Dois motivos para a 1ª vez não bastar:
    # - as bordas invisíveis do Windows 10/11 ficam fora da parte visível;
    # - ao chegar num monitor com outra escala, o programa se redimensiona sozinho pela
    #   proporção dos DPIs (WM_DPICHANGED), ex.: 800 px viram 1000 px indo de 100% para 125%.
    for _ in range(_TENTATIVAS_ENCAIXE):
        jan, vis = _ret_janela(hwnd), _ret_visivel(hwnd)
        if (vis.left, vis.top, vis.right, vis.bottom) == (
            destino.x, destino.y, destino.x + destino.largura, destino.y + destino.altura
        ):
            break
        esq, topo = vis.left - jan.left, vis.top - jan.top
        dir_, baixo = jan.right - vis.right, jan.bottom - vis.bottom
        _aplicar(
            hwnd,
            destino.x - esq,
            destino.y - topo,
            destino.largura + esq + dir_,
            destino.altura + topo + baixo,
            no_topo,
            edge_sem_barra,
        )
    _ajustar_recorte(hwnd, destino, sem_bordas)
    return True


def _ajustar_recorte(hwnd: int, destino: Retangulo, sem_bordas: bool) -> None:
    # recorta pela zona (não pela página): o Edge arredonda o tamanho da página e pode deixá-la 1 px
    # menor; assim sobra 1 px da borda dele, e não uma fresta do que está atrás
    caixa = None
    if sem_bordas and _ret_pagina(hwnd) is not None:
        jan = _ret_janela(hwnd)
        x, y = destino.x - jan.left, destino.y - jan.top
        caixa = (x, y, x + destino.largura, y + destino.altura)
    if caixa != _recorte_atual(hwnd):
        _definir_recorte(hwnd, caixa)


def definir_topo(hwnd: int, no_topo: bool) -> None:
    """Liga ou desliga o "sempre no topo" sem mover, redimensionar nem ativar a janela."""
    depois_de = w.HWND_TOPMOST if no_topo else w.HWND_NOTOPMOST
    w.SetWindowPos(hwnd, depois_de, 0, 0, 0, 0, w.SWP_NOMOVE | w.SWP_NOSIZE | w.SWP_NOACTIVATE)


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
