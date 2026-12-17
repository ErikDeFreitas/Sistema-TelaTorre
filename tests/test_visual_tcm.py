"""Visual TCM: tema aplicado, formulário de zona e diálogos padrão."""

import pytest


@pytest.fixture
def app(monkeypatch):
    monkeypatch.setenv("QT_QPA_PLATFORM", "offscreen")
    from PySide6.QtWidgets import QApplication

    return QApplication.instance() or QApplication([])


def test_formulario_mostra_so_os_campos_do_tipo(app):
    from telatorre.modelo import Programa, Site, Zona
    from telatorre.ui.janela_config import FormZona

    form = FormZona(lambda: None)
    form.mostrar(Zona("z", "A", [1], Site("https://a.com", "a")))
    assert form.caixa.isRowVisible(form.url)
    assert not form.caixa.isRowVisible(form.processo)

    form.mostrar(Zona("z", "B", [2], Programa(r"C:\p\p.exe", [], "", "p.exe", "")))
    assert form.caixa.isRowVisible(form.processo)
    assert not form.caixa.isRowVisible(form.url)

    form.tipo.setCurrentIndex(0)  # trocar para "Nada" esconde os dois grupos
    assert not form.caixa.isRowVisible(form.url)
    assert not form.caixa.isRowVisible(form.processo)
    assert form.zona.conteudo is None


def test_tema_tcm_inclui_estilo_das_abas(app, monkeypatch):
    from telatorre.ui import estilo

    monkeypatch.setattr(estilo, "ORGANIZACAO", "TCM-teste-telatorre")
    estilo.aplicar_tema(app)
    qss = app.styleSheet()
    assert "QTabBar::tab:selected" in qss
    assert "#2563EB" in qss.upper()


def test_dialogo_de_texto_devolve_o_digitado(app):
    from PySide6.QtCore import QTimer

    from telatorre.ui.estilo import DialogoTexto

    dialogo = DialogoTexto(None, "Layout", "Nome", inicial="Noite")
    QTimer.singleShot(0, dialogo.accept)
    assert dialogo.ler() == "Noite"
