"""Faz o processo enxergar pixels reais em cada monitor (Per-Monitor V2)."""

import ctypes

from telatorre import _win32 as w

POR_MONITOR_V2 = -4
CIENTE_POR_MONITOR = 2


def garantir_dpi_por_monitor() -> bool:
    w.SetProcessDpiAwarenessContext(ctypes.c_void_p(POR_MONITOR_V2))
    contexto = w.GetThreadDpiAwarenessContext()
    return w.GetAwarenessFromDpiAwarenessContext(contexto) == CIENTE_POR_MONITOR
