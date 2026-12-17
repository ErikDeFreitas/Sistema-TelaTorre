from telatorre.modelo import Config
from telatorre.ui.dialogo_senha import decidir_modo


def test_decidir_modo():
    assert decidir_modo(Config([], [], None)) == "criar"
    assert decidir_modo(Config([], [], None, senha_hash="pbkdf2_sha256$1$aa$bb")) == "pedir"


def test_dialogo_de_senha_fica_por_cima(monkeypatch):
    monkeypatch.setenv("QT_QPA_PLATFORM", "offscreen")
    from PySide6.QtCore import Qt
    from PySide6.QtWidgets import QApplication

    from telatorre.ui.dialogo_senha import criar_dialogo

    app = QApplication.instance() or QApplication([])
    dialogo = criar_dialogo(None, "Senha:")
    assert dialogo.windowFlags() & Qt.WindowType.WindowStaysOnTopHint
