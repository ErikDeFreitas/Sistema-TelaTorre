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


def test_tema_coloca_o_icone_do_telatorre_nas_janelas(app, monkeypatch):
    from telatorre.ui import estilo

    monkeypatch.setattr(estilo, "ORGANIZACAO", "TCM-teste-telatorre")
    estilo.aplicar_tema(app)
    assert estilo.ICONE.is_file()
    assert not app.windowIcon().isNull()
    assert 256 in [s.width() for s in app.windowIcon().availableSizes()]


def test_formulario_de_imagem_e_video(app):
    from telatorre.modelo import Midia, Zona
    from telatorre.ui.janela_config import FormZona

    form = FormZona(lambda: None)
    zona = Zona("z", "V", [1], Midia("video", r"C:\v\a.mp4", som=True))
    form.mostrar(zona)
    assert form.tipo.currentText() == "Vídeo"
    for campo in (form.linha_arquivo, form.ajuste, form.repetir, form.controles, form.som):
        assert form.caixa.isRowVisible(campo)
    assert not form.caixa.isRowVisible(form.url)
    assert form.som.isChecked() and form.repetir.isChecked()

    form.repetir.setChecked(False)
    form.ajuste.setCurrentIndex(1)
    assert zona.conteudo == Midia("video", r"C:\v\a.mp4", "preencher", False, True, True)

    form.tipo.setCurrentText("Imagem")
    assert form.caixa.isRowVisible(form.linha_arquivo) and form.caixa.isRowVisible(form.ajuste)
    assert not form.caixa.isRowVisible(form.repetir) and not form.caixa.isRowVisible(form.som)
    assert zona.conteudo.tipo == "imagem" and zona.conteudo.arquivo == r"C:\v\a.mp4"
