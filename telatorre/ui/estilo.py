"""Visual da TCM (pacote tcm-ui) no TelaTorre: tema claro/escuro e diálogos padrão sempre por cima."""

from __future__ import annotations

from pathlib import Path

from PySide6.QtCore import Qt
from PySide6.QtGui import QIcon
from PySide6.QtWidgets import QApplication, QWidget
from tcm_ui.components import Botao, Campo, CampoSenha, CampoTexto, Modal
from tcm_ui.themes import TAMANHOS, tema

ORGANIZACAO = "TCM"
APLICACAO = "TelaTorre"
ICONE = Path(__file__).resolve().parent.parent / "recursos" / "telatorre.ico"  # gerado por scripts/gerar_icone.py

# O tcm-ui não estiliza abas, listas e caixas de grupo, que a configuração usa; mesmos tokens do pacote.
_EXTRA = """
QTabWidget::pane {{ border: none; border-top: 1px solid {borda}; background: transparent; top: -1px; }}
QTabBar::tab {{ background: transparent; color: {texto_suave}; padding: 10px 18px; margin-right: 4px;
    border: none; border-bottom: 2px solid transparent; font-weight: 600; }}
QTabBar::tab:hover {{ color: {texto}; }}
QTabBar::tab:selected {{ color: {primaria}; border-bottom: 2px solid {primaria}; }}
QListWidget {{ background: {campo_fundo}; border: 1px solid {borda}; border-radius: {raio}px; padding: 4px;
    outline: none; }}
QListWidget::item {{ padding: 8px 10px; border-radius: 6px; color: {texto}; }}
QListWidget::item:hover {{ background: {hover}; }}
QListWidget::item:selected {{ background: {selecao}; color: {texto}; }}
QSpinBox {{ min-height: {campo}px; max-height: {campo}px; }}
QSpinBox::up-button, QSpinBox::down-button {{ width: 18px; border: none; background: transparent; }}
"""


def _extra(cores: dict) -> str:
    valores = {**cores, "raio": TAMANHOS["raio"], "raio_cartao": TAMANHOS["raio_cartao"],
               "campo": TAMANHOS["campo"] - 2}
    return _EXTRA.format(**valores)


def _aplicar(app: QApplication) -> None:
    tema.aplicar(app)
    app.setStyleSheet(app.styleSheet() + _extra(tema.tokens()))


def aplicar_tema(app: QApplication) -> None:
    """Chamado uma vez, ao abrir: lê o tema salvo e reaplica sozinho quando o usuário troca."""
    tema.configurar(ORGANIZACAO, APLICACAO)
    app.setWindowIcon(QIcon(str(ICONE)))
    _aplicar(app)
    tema.mudou.connect(lambda *_: _aplicar(app))


# ---------------------------------------------------------------- diálogos

def _por_cima(dialogo: Modal) -> Modal:
    # a torre não tem outra tela: nenhum pedido pode ficar escondido atrás de um painel
    dialogo.setWindowFlag(Qt.WindowType.WindowStaysOnTopHint, True)
    return dialogo


def _escolher(pai: QWidget | None, titulo: str, descricao: str, opcoes: list, tom: str | None):
    """Botões (rótulo, variante, valor); o último é o padrão. Devolve o valor clicado ou None."""
    dialogo = _por_cima(Modal(titulo, descricao, pai, tom))
    escolha: dict = {}
    for rotulo, variante, valor in opcoes:
        botao = dialogo.adicionar_botao(Botao(rotulo, variante))
        botao.clicked.connect(lambda _=False, v=valor: (escolha.update(valor=v), dialogo.accept()))
    botao.setDefault(True)
    botao.setFocus()
    dialogo.exec()
    return escolha.get("valor")


def avisar(pai: QWidget | None, titulo: str, texto: str, tom: str = "info") -> None:
    _escolher(pai, titulo, texto, [("OK", "primario", True)], tom)


def confirmar(pai: QWidget | None, titulo: str, texto: str, texto_ok: str = "Confirmar",
              destrutivo: bool = False) -> bool:
    return bool(_escolher(pai, titulo, texto, [("Cancelar", "secundario", False),
                                               (texto_ok, "perigo" if destrutivo else "primario", True)],
                          "aviso" if destrutivo else None))


class DialogoTexto(Modal):
    """Um campo (texto ou senha) com Cancelar/OK; Enter confirma."""

    def __init__(self, pai: QWidget | None, titulo: str, rotulo: str, inicial: str = "",
                 senha: bool = False, descricao: str = ""):
        super().__init__(titulo, descricao, pai)
        _por_cima(self)
        self.campo = CampoSenha() if senha else CampoTexto()
        self.campo.setText(inicial)
        self.corpo.addWidget(Campo(rotulo, self.campo))
        cancelar = self.adicionar_botao(Botao("Cancelar", "secundario"))
        ok = self.adicionar_botao(Botao("OK", "primario"))
        cancelar.clicked.connect(self.reject)
        ok.clicked.connect(self.accept)
        ok.setDefault(True)
        self.campo.returnPressed.connect(self.accept)
        self.campo.setFocus()

    def ler(self) -> str | None:
        self.raise_()
        self.activateWindow()
        return self.campo.text() if self.exec() else None


def pedir_texto(pai: QWidget | None, titulo: str, rotulo: str, inicial: str = "",
                senha: bool = False, descricao: str = "") -> str | None:
    return DialogoTexto(pai, titulo, rotulo, inicial, senha, descricao).ler()
