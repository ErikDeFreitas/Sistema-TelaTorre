"""Subir com o Windows: valor TelaTorre na chave Run do usuário."""

import sys
import winreg
from pathlib import Path

CHAVE_RUN = r"Software\Microsoft\Windows\CurrentVersion\Run"
NOME = "TelaTorre"


def comando_inicio() -> str:
    if getattr(sys, "frozen", False):
        return f'"{sys.executable}"'
    pythonw = Path(sys.executable).with_name("pythonw.exe")
    return f'"{pythonw}" -m telatorre.app'


def instalar(chave_base: str = CHAVE_RUN) -> None:
    with winreg.CreateKey(winreg.HKEY_CURRENT_USER, chave_base) as chave:
        winreg.SetValueEx(chave, NOME, 0, winreg.REG_SZ, comando_inicio())


def desinstalar(chave_base: str = CHAVE_RUN) -> None:
    try:
        with winreg.OpenKey(winreg.HKEY_CURRENT_USER, chave_base, 0, winreg.KEY_SET_VALUE) as chave:
            winreg.DeleteValue(chave, NOME)
    except FileNotFoundError:
        pass


def instalado(chave_base: str = CHAVE_RUN) -> bool:
    try:
        with winreg.OpenKey(winreg.HKEY_CURRENT_USER, chave_base) as chave:
            winreg.QueryValueEx(chave, NOME)
            return True
    except FileNotFoundError:
        return False
