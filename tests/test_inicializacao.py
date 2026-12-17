import winreg

import pytest

from telatorre import inicializacao

CHAVE_TESTE = r"Software\TelaTorreTeste\Run"


@pytest.fixture
def chave():
    yield CHAVE_TESTE
    try:
        winreg.DeleteKey(winreg.HKEY_CURRENT_USER, CHAVE_TESTE)
        winreg.DeleteKey(winreg.HKEY_CURRENT_USER, r"Software\TelaTorreTeste")
    except OSError:
        pass


def test_instalar_e_desinstalar(chave):
    assert not inicializacao.instalado(chave)
    inicializacao.instalar(chave)
    assert inicializacao.instalado(chave)
    with winreg.OpenKey(winreg.HKEY_CURRENT_USER, chave) as k:
        valor, _ = winreg.QueryValueEx(k, "TelaTorre")
    assert valor == inicializacao.comando_inicio()
    inicializacao.desinstalar(chave)
    assert not inicializacao.instalado(chave)
    inicializacao.desinstalar(chave)  # de novo não dá erro


def test_comando_inicio_em_desenvolvimento():
    comando = inicializacao.comando_inicio()
    assert "pythonw" in comando.lower() and comando.endswith("-m telatorre.app")
