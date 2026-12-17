"""Monitores que o Windows enxerga agora, em pixels reais."""

import ctypes

from telatorre import _win32 as w
from telatorre.modelo import Retangulo


def listar() -> list[Retangulo]:
    resultado: list[Retangulo] = []

    def coletar(hmonitor, _hdc, _rect, _dados):
        info = w.MONITORINFO()
        info.cbSize = ctypes.sizeof(w.MONITORINFO)
        if w.GetMonitorInfoW(hmonitor, ctypes.byref(info)):
            r = info.rcMonitor
            resultado.append(Retangulo(r.left, r.top, r.right - r.left, r.bottom - r.top))
        return True

    w.EnumDisplayMonitors(None, None, w.MONITORENUMPROC(coletar), 0)
    return resultado
