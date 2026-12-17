import subprocess
import time

import pytest

from telatorre import dpi, janelas, monitores
from telatorre.modelo import Retangulo

pytestmark = pytest.mark.windows


def _esperar(funcao, segundos=10):
    fim = time.time() + segundos
    while time.time() < fim:
        valor = funcao()
        if valor:
            return valor
        time.sleep(0.2)
    return None


@pytest.fixture
def bloco_de_notas():
    dpi.garantir_dpi_por_monitor()
    processo = subprocess.Popen(["notepad.exe"])
    try:
        lista = _esperar(lambda: janelas.listar({processo.pid}))
        assert lista, "o Bloco de Notas não abriu"
        yield lista[0].hwnd
    finally:
        processo.kill()


def _perto(a: Retangulo, b: Retangulo) -> bool:
    return all(abs(x - y) <= 2 for x, y in ((a.x, b.x), (a.y, b.y), (a.largura, b.largura), (a.altura, b.altura)))


def test_dpi_por_monitor():
    assert dpi.garantir_dpi_por_monitor() is True


def test_monitores_lista_algum():
    lista = monitores.listar()
    assert lista and all(m.largura > 0 and m.altura > 0 for m in lista)


def test_listar_por_pid_acha_notepad(bloco_de_notas):
    info = janelas.info(bloco_de_notas)
    assert info is not None
    assert janelas.pid_de(bloco_de_notas) == info.pid


@pytest.mark.parametrize("sem_bordas", [False, True])
def test_posicionar_encaixa_exato(bloco_de_notas, sem_bordas):
    destino = Retangulo(100, 100, 800, 600)
    janelas.posicionar(bloco_de_notas, destino, sem_bordas=sem_bordas, no_topo=False)
    assert _perto(janelas.info(bloco_de_notas).retangulo, destino)


def test_posicionar_restaura_minimizada(bloco_de_notas):
    janelas.minimizar(bloco_de_notas)
    assert _esperar(lambda: janelas.info(bloco_de_notas).minimizada, 3)
    destino = Retangulo(50, 60, 700, 500)
    janelas.posicionar(bloco_de_notas, destino, sem_bordas=False, no_topo=False)
    info = janelas.info(bloco_de_notas)
    assert not info.minimizada
    assert _perto(info.retangulo, destino)


def test_info_de_janela_inexistente():
    assert janelas.info(0x7FFFFFF0) is None
