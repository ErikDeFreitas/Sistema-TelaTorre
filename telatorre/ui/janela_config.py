"""Janela de configuração: layouts e zonas, parede e ajustes."""

from __future__ import annotations

import copy
import shlex
from pathlib import Path
from typing import TYPE_CHECKING

from PySide6.QtCore import Qt
from PySide6.QtGui import QGuiApplication
from PySide6.QtWidgets import (
    QDialog,
    QFileDialog,
    QFormLayout,
    QHBoxLayout,
    QLabel,
    QListWidget,
    QListWidgetItem,
    QSizePolicy,
    QSpinBox,
    QTableWidgetItem,
    QTabWidget,
    QVBoxLayout,
    QWidget,
)
from tcm_ui.components import (
    Botao,
    BotaoTema,
    CaixaSelecao,
    CampoTexto,
    Cartao,
    Etiqueta,
    Selecao,
    Tabela,
    Texto,
)
from tcm_ui.themes import ESPACO

from telatorre import VERSAO, inicializacao, monitores
from telatorre.midia import EXTENSOES, formato_ok
from telatorre.modelo import Config, Layout, Midia, MonitorParede, Programa, Site, Zona, perfil_padrao
from telatorre.processos import e_script_python
from telatorre.parede import conflitos, novo_id, parede_confere, parede_padrao, validar_zona
from telatorre.ui.dialogo_senha import criar_senha
from telatorre.ui.editor_parede import EditorParede, proximo_nome_zona, zona_do_painel
from telatorre.ui.estilo import avisar, confirmar, pedir_texto

if TYPE_CHECKING:
    from telatorre.ui.aplicacao import Controlador

TITULO = "TelaTorre – Configuração"


def validar_config(config: Config) -> list[str]:
    erros: list[str] = []
    nomes = [l.nome.strip() for l in config.layouts]
    if any(not n for n in nomes):
        erros.append("Todo layout precisa de um nome.")
    if len(set(nomes)) != len(nomes):
        erros.append("Há dois layouts com o mesmo nome.")
    if config.layout_ativo not in nomes:
        erros.append("Escolha um layout ativo.")
    numeros = [n for m in config.parede for n in m.numeros]
    if len(set(numeros)) != len(numeros):
        erros.append("Parede: há painéis com o mesmo número.")
    for m in config.parede:
        if len(m.numeros) != m.linhas * m.colunas:
            erros.append("Parede: a numeração de cada tela precisa ter linhas × colunas números.")
    for layout in config.layouts:
        for n in conflitos(layout):
            erros.append(f"Layout {layout.nome}: o painel {n} está em mais de uma zona.")
        for zona in layout.zonas:
            erro = validar_zona(config.parede, zona.paineis)
            if erro:
                erros.append(f"Layout {layout.nome}, zona {zona.nome}: {erro}")
            if isinstance(zona.conteudo, Site) and not zona.conteudo.url.strip():
                erros.append(f"Layout {layout.nome}, zona {zona.nome}: falta o endereço do site.")
            if isinstance(zona.conteudo, Midia):
                qual = "do vídeo" if zona.conteudo.tipo == "video" else "da imagem"
                if not zona.conteudo.arquivo.strip():
                    erros.append(f"Layout {layout.nome}, zona {zona.nome}: falta o arquivo {qual}.")
                elif not formato_ok(zona.conteudo):
                    aceitos = ", ".join(sorted(e[1:].upper() for e in EXTENSOES[zona.conteudo.tipo]))
                    erros.append(f"Layout {layout.nome}, zona {zona.nome}: formato {qual} não suportado (use {aceitos}).")
            if isinstance(zona.conteudo, Programa) and not zona.conteudo.executavel.strip():
                erros.append(f"Layout {layout.nome}, zona {zona.nome}: falta o executável do programa.")
            if isinstance(zona.conteudo, Programa) and zona.conteudo.processo.lower().endswith((".bat", ".cmd")):
                erros.append(
                    f"Layout {layout.nome}, zona {zona.nome}: informe no nome do processo o programa que o "
                    f".bat abre (ex.: python.exe)."
                )
    return erros


TIPOS = ["Nada", "Site", "Programa", "Imagem", "Vídeo"]


def _indice_tipo(c) -> int:
    if isinstance(c, Site):
        return 1
    if isinstance(c, Programa):
        return 2
    if isinstance(c, Midia):
        return 4 if c.tipo == "video" else 3
    return 0


def _formulario() -> QFormLayout:
    f = QFormLayout()
    f.setHorizontalSpacing(ESPACO["lg"])
    f.setVerticalSpacing(ESPACO["md"])
    f.setLabelAlignment(Qt.AlignmentFlag.AlignLeft | Qt.AlignmentFlag.AlignVCenter)
    f.setFieldGrowthPolicy(QFormLayout.FieldGrowthPolicy.AllNonFixedFieldsGrow)
    return f


class FormZona(Cartao):
    """Edita a zona escolhida; grava direto no objeto Zona da cópia da configuração."""

    def __init__(self, ao_mudar):
        super().__init__("Zona", "Clique numa zona do desenho para editá-la.")
        self.zona: Zona | None = None
        self.ao_mudar = ao_mudar
        self._carregando = False

        self.nome = CampoTexto()
        self.tipo = Selecao(TIPOS)
        self.paineis = Texto("", "suave")

        self.url = CampoTexto("https://...")
        self.perfil = CampoTexto()
        self.perfil.setToolTip("Sites com o mesmo perfil dividem os logins salvos.")

        self.executavel = CampoTexto('ex.: "C:\\painel\\painel.exe" ou "C:\\volks\\automacao.py"')
        botao_exe = Botao("Procurar…", "secundario")
        botao_exe.clicked.connect(self._procurar_exe)
        linha_exe = QHBoxLayout()
        linha_exe.addWidget(self.executavel)
        linha_exe.addWidget(botao_exe)
        self.argumentos = CampoTexto('ex.: "C:\\painel\\painel.py"')
        self.pasta = CampoTexto()
        botao_pasta = Botao("Procurar…", "secundario")
        botao_pasta.clicked.connect(self._procurar_pasta)
        linha_pasta = QHBoxLayout()
        linha_pasta.addWidget(self.pasta)
        linha_pasta.addWidget(botao_pasta)
        self.processo = CampoTexto()
        self.processo.setToolTip("Nome do processo dono da janela (ex.: python.exe). Para um .py, deixe vazio.")
        self.titulo = CampoTexto()
        self.titulo.setToolTip("Trecho do título da janela, para distinguir de outras do mesmo processo.")

        self.arquivo = CampoTexto(r"ex.: C:\videos\abertura.mp4 ou \\servidor\pasta\foto.png")
        botao_arquivo = Botao("Procurar…", "secundario")
        botao_arquivo.clicked.connect(self._procurar_arquivo)
        self.linha_arquivo = linha_arquivo = QHBoxLayout()
        linha_arquivo.addWidget(self.arquivo)
        linha_arquivo.addWidget(botao_arquivo)
        self.ajuste = Selecao(["Encaixar (mostra inteiro, com faixas pretas)", "Preencher (ocupa tudo e corta as sobras)"])
        self.repetir = CaixaSelecao("Repetir sem parar")
        self.controles = CaixaSelecao("Mostrar controles (pausar, voltar, volume)")
        self.som = CaixaSelecao("Com som")

        self.sem_bordas = CaixaSelecao("Sem barra de título e bordas")
        self.no_topo = CaixaSelecao("Sempre no topo")

        # um formulário só: os campos de cada tipo são linhas que aparecem conforme o Conteúdo
        self.caixa = caixa = _formulario()
        self.corpo.addLayout(caixa)
        self.corpo.addStretch(1)
        caixa.addRow("Nome:", self.nome)
        caixa.addRow("Painéis:", self.paineis)
        caixa.addRow("Conteúdo:", self.tipo)
        vazia = Texto("Zona vazia: nada é aberto aqui.", "suave")
        caixa.addRow(vazia)
        caixa.addRow("Endereço:", self.url)
        caixa.addRow("Perfil (logins):", self.perfil)
        caixa.addRow("Executável:", linha_exe)
        caixa.addRow("Argumentos:", self.argumentos)
        caixa.addRow("Pasta de trabalho:", linha_pasta)
        caixa.addRow("Nome do processo:", self.processo)
        caixa.addRow("Título contém:", self.titulo)
        caixa.addRow("Arquivo:", linha_arquivo)
        caixa.addRow("Ajuste:", self.ajuste)
        caixa.addRow(self.repetir)
        caixa.addRow(self.controles)
        caixa.addRow(self.som)
        caixa.addRow(self.sem_bordas)
        caixa.addRow(self.no_topo)
        # linhas de cada tipo (índice em TIPOS)
        midia = [linha_arquivo, self.ajuste]
        self._linhas_tipo = {0: [vazia], 1: [self.url, self.perfil],
                             2: [linha_exe, self.argumentos, linha_pasta, self.processo, self.titulo],
                             3: midia, 4: [*midia, self.repetir, self.controles, self.som]}

        for campo in (self.nome, self.url, self.perfil, self.executavel, self.argumentos, self.pasta, self.processo,
                      self.titulo, self.arquivo):
            campo.editingFinished.connect(self._gravar)
        self.ajuste.currentIndexChanged.connect(self._gravar)
        for caixa_marcar in (self.repetir, self.controles, self.som):
            caixa_marcar.toggled.connect(self._gravar)
        self.url.editingFinished.connect(self._sugerir_perfil)
        self.executavel.editingFinished.connect(self._sugerir_processo)
        self.tipo.currentIndexChanged.connect(self._tipo_mudou)
        self.sem_bordas.toggled.connect(self._gravar)
        self.no_topo.toggled.connect(self._gravar)
        self._mostrar_pagina(0)
        self.mostrar(None)

    def mostrar(self, zona: Zona | None) -> None:
        self._carregando = True
        self.zona = zona
        self.setEnabled(zona is not None)
        for campo in (self.nome, self.url, self.perfil, self.executavel, self.argumentos, self.pasta, self.processo,
                      self.titulo, self.arquivo):
            campo.clear()
        padrao = Midia("video", "")
        self.ajuste.setCurrentIndex(0)
        self.repetir.setChecked(padrao.repetir)
        self.controles.setChecked(padrao.controles)
        self.som.setChecked(padrao.som)
        if zona is not None:
            self.nome.setText(zona.nome)
            self.paineis.setText(", ".join(map(str, sorted(zona.paineis))))
            c = zona.conteudo
            if isinstance(c, Site):
                self.url.setText(c.url)
                self.perfil.setText(c.perfil)
            elif isinstance(c, Programa):
                self.executavel.setText(c.executavel)
                self.argumentos.setText(shlex.join(c.argumentos) if c.argumentos else "")
                self.pasta.setText(c.pasta)
                self.processo.setText(c.processo)
                self.titulo.setText(c.titulo_contem)
            elif isinstance(c, Midia):
                self.arquivo.setText(c.arquivo)
                self.ajuste.setCurrentIndex(1 if c.ajuste == "preencher" else 0)
                self.repetir.setChecked(c.repetir)
                self.controles.setChecked(c.controles)
                self.som.setChecked(c.som)
            indice = _indice_tipo(c)
            self.tipo.setCurrentIndex(indice)
            self._mostrar_pagina(indice)
            self.sem_bordas.setChecked(zona.sem_bordas)
            self.no_topo.setChecked(zona.no_topo)
        else:
            self.paineis.clear()
        self._carregando = False

    def _mostrar_pagina(self, indice: int) -> None:
        visiveis = {id(c) for c in self._linhas_tipo.get(indice, [])}
        for campos in self._linhas_tipo.values():
            for campo in campos:
                self.caixa.setRowVisible(campo, id(campo) in visiveis)

    def _tipo_mudou(self, indice: int) -> None:
        self._mostrar_pagina(indice)
        self._gravar()

    def _sugerir_perfil(self) -> None:
        if self.url.text().strip() and not self.perfil.text().strip():
            self.perfil.setText(perfil_padrao(self.url.text().strip()))
            self._gravar()

    def _sugerir_processo(self) -> None:
        exe = self.executavel.text().strip()
        # um .py é achado pela linha de comando do Python: não precisa do nome do processo
        if exe and not e_script_python(exe) and not self.processo.text().strip():
            self.processo.setText(Path(self.executavel.text().strip()).name)
            self._gravar()

    def _procurar_exe(self) -> None:
        caminho, _ = QFileDialog.getOpenFileName(self, "Executável", "", "Programas (*.exe *.py *.pyw *.bat *.cmd);;Todos (*.*)")
        if caminho:
            self.executavel.setText(str(Path(caminho)))
            self._sugerir_processo()
            self._gravar()

    def _procurar_arquivo(self) -> None:
        tipo = "video" if self.tipo.currentIndex() == 4 else "imagem"
        filtro = " ".join(f"*{e}" for e in sorted(EXTENSOES[tipo]))
        nome = "Vídeos" if tipo == "video" else "Imagens"
        caminho, _ = QFileDialog.getOpenFileName(self, nome, "", f"{nome} ({filtro});;Todos (*.*)")
        if caminho:
            self.arquivo.setText(str(Path(caminho)))
            self._gravar()

    def _procurar_pasta(self) -> None:
        caminho = QFileDialog.getExistingDirectory(self, "Pasta de trabalho")
        if caminho:
            self.pasta.setText(str(Path(caminho)))
            self._gravar()

    def _gravar(self) -> None:
        if self._carregando or self.zona is None:
            return
        z = self.zona
        z.nome = self.nome.text().strip() or z.nome
        tipo = self.tipo.currentIndex()
        if tipo == 1:
            url = self.url.text().strip()
            z.conteudo = Site(url, self.perfil.text().strip() or perfil_padrao(url))
        elif tipo == 2:
            try:
                argumentos = shlex.split(self.argumentos.text(), posix=False)
            except ValueError:
                argumentos = self.argumentos.text().split()
            exe = self.executavel.text().strip()
            z.conteudo = Programa(
                exe,
                [a.strip('"') for a in argumentos],
                self.pasta.text().strip(),
                self.processo.text().strip() or Path(exe).name,
                self.titulo.text().strip(),
            )
        elif tipo in (3, 4):
            z.conteudo = Midia(
                "video" if tipo == 4 else "imagem",
                self.arquivo.text().strip().strip('"'),
                "preencher" if self.ajuste.currentIndex() == 1 else "encaixar",
                self.repetir.isChecked(),
                self.controles.isChecked(),
                self.som.isChecked(),
            )
        else:
            z.conteudo = None
        z.sem_bordas = self.sem_bordas.isChecked()
        z.no_topo = self.no_topo.isChecked()
        self.ao_mudar()


class JanelaConfig(QDialog):
    def __init__(self, controlador: "Controlador"):
        super().__init__()
        self.controlador = controlador
        self.config: Config = copy.deepcopy(controlador.vigia.config)
        self.setWindowTitle(TITULO)
        # sem "sempre no topo": enquanto ela está aberta, as janelas da parede saem do topo (vigia)
        # um QDialog só traz o X: os botões de minimizar e maximizar entram aqui, sem o "?" de ajuda
        self.setWindowFlags(
            Qt.WindowType.Window
            | Qt.WindowType.WindowTitleHint
            | Qt.WindowType.WindowSystemMenuHint
            | Qt.WindowType.WindowMinimizeButtonHint
            | Qt.WindowType.WindowMaximizeButtonHint
            | Qt.WindowType.WindowCloseButtonHint
        )
        self.resize(1400, 860)

        abas = QTabWidget()
        abas.tabBar().setDrawBase(False)
        abas.addTab(self._aba_layouts(), "Layouts")
        abas.addTab(self._aba_parede(), "Parede")
        abas.addTab(self._aba_ajustes(), "Ajustes")

        salvar = Botao("Salvar", "primario")
        salvar.setDefault(True)
        salvar.clicked.connect(self._salvar)
        cancelar = Botao("Cancelar", "secundario")
        cancelar.clicked.connect(self.reject)
        self.botao_manutencao = Botao("Entrar em modo manutenção", "secundario", icone="config")
        self.botao_manutencao.clicked.connect(self._alternar_manutencao)
        self._atualizar_botao_manutencao()

        rodape = QHBoxLayout()
        rodape.addWidget(self.botao_manutencao)
        rodape.addStretch()
        rodape.addWidget(cancelar)
        rodape.addWidget(salvar)

        topo = QHBoxLayout()
        textos = QVBoxLayout()
        textos.setSpacing(2)
        textos.addWidget(Texto("Configuração do TelaTorre", "titulo"))
        textos.addWidget(Texto(f"Versão {VERSAO} · o vigia fica pausado enquanto esta janela está aberta", "suave"))
        topo.addLayout(textos, 1)
        topo.addWidget(BotaoTema())

        caixa = QVBoxLayout(self)
        m = ESPACO["xl"]
        caixa.setContentsMargins(m, m, m, m)
        caixa.setSpacing(ESPACO["lg"])
        caixa.addLayout(topo)
        caixa.addWidget(abas, 1)
        caixa.addLayout(rodape)
        self._recarregar_layouts()
        self._recarregar_parede()

    # ---------- posição ----------

    def showEvent(self, evento) -> None:
        super().showEvent(evento)
        telas = sorted(QGuiApplication.screens(), key=lambda t: (t.geometry().x(), t.geometry().y()))
        if telas:
            area = telas[0].availableGeometry()
            self.move(area.center() - self.rect().center())

    # ---------- aba Layouts ----------

    def _aba_layouts(self) -> QWidget:
        self.lista = QListWidget()
        self.lista.currentRowChanged.connect(self._layout_escolhido)
        self.lista.setFixedWidth(220)
        botoes = QVBoxLayout()
        botoes.setSpacing(ESPACO["sm"])
        for texto, variante, icone, acao in (
            ("Tornar ativo", "primario", "check", self._ativar_layout),
            ("Novo", "secundario", "mais", self._novo_layout),
            ("Duplicar", "secundario", "copiar", self._duplicar_layout),
            ("Renomear", "secundario", None, self._renomear_layout),
            ("Apagar", "perigo", "lixeira", self._apagar_layout),
        ):
            b = Botao(texto, variante, "sm", icone)
            b.clicked.connect(acao)
            botoes.addWidget(b)
        esquerda = QVBoxLayout()
        esquerda.setSpacing(ESPACO["sm"])
        esquerda.addWidget(Texto("Layouts", "subtitulo"))
        esquerda.addWidget(Texto("★ = layout ativo na parede", "dica"))
        esquerda.addWidget(self.lista, 1)
        esquerda.addLayout(botoes)

        self.editor = EditorParede()
        self.editor.selecao_mudou.connect(self._selecao_mudou)
        self.editor.zona_clicada.connect(self._zona_clicada)
        self.botao_criar_zona = Botao("Criar zona com a seleção", "primario", "sm", "mais")
        self.botao_criar_zona.clicked.connect(self._criar_zona)
        self.botao_criar_zona.setEnabled(False)
        self.botao_apagar_zona = Botao("Apagar zona", "perigo", "sm", "lixeira")
        self.botao_apagar_zona.clicked.connect(self._apagar_zona)
        dica = Texto("Arraste sobre os painéis para selecionar; clique numa zona para editá-la.", "dica")
        linha = QHBoxLayout()
        linha.addWidget(dica)
        linha.addStretch()
        linha.addWidget(self.botao_criar_zona)
        linha.addWidget(self.botao_apagar_zona)
        centro = QVBoxLayout()
        centro.setSpacing(ESPACO["md"])
        centro.addWidget(self.editor, 1)
        centro.addLayout(linha)

        self.form = FormZona(self.editor.update)
        self.form.setMinimumWidth(460)

        pagina = QWidget()
        caixa = QHBoxLayout(pagina)
        m = ESPACO["lg"]
        caixa.setContentsMargins(m, m, m, m)
        caixa.setSpacing(ESPACO["lg"])
        caixa.addLayout(esquerda, 0)
        caixa.addLayout(centro, 1)
        caixa.addWidget(self.form, 0)
        return pagina

    def _layout_atual(self) -> Layout | None:
        linha = self.lista.currentRow()
        return self.config.layouts[linha] if 0 <= linha < len(self.config.layouts) else None

    def _recarregar_layouts(self, escolher: str | None = None) -> None:
        atual = escolher or (self._layout_atual().nome if self._layout_atual() else self.config.layout_ativo)
        self.lista.blockSignals(True)
        self.lista.clear()
        for layout in self.config.layouts:
            marca = "★ " if layout.nome == self.config.layout_ativo else "   "
            QListWidgetItem(marca + layout.nome, self.lista)
        self.lista.blockSignals(False)
        nomes = [l.nome for l in self.config.layouts]
        self.lista.setCurrentRow(nomes.index(atual) if atual in nomes else (0 if nomes else -1))
        self._layout_escolhido()

    def _layout_escolhido(self, *_):
        self.editor.zona_destacada = None
        self.editor.definir(self.config.parede, self._layout_atual())
        self.form.mostrar(None)

    def _pedir_nome(self, titulo: str, inicial: str = "") -> str | None:
        nome = (pedir_texto(self, "Layout", titulo, inicial) or "").strip()
        if not nome:
            return None
        if nome in [l.nome for l in self.config.layouts] and nome != inicial:
            avisar(self, "Layout", "Já existe um layout com esse nome.", "perigo")
            return None
        return nome

    def _novo_layout(self) -> None:
        nome = self._pedir_nome("Nome do novo layout")
        if nome:
            self.config.layouts.append(Layout(nome, []))
            self._recarregar_layouts(nome)

    def _duplicar_layout(self) -> None:
        base = self._layout_atual()
        if base is None:
            return
        nome = self._pedir_nome("Nome da cópia", base.nome + " (cópia)")
        if nome:
            copia = copy.deepcopy(base)
            copia.nome = nome
            for zona in copia.zonas:
                zona.id = novo_id()
            self.config.layouts.append(copia)
            self._recarregar_layouts(nome)

    def _renomear_layout(self) -> None:
        layout = self._layout_atual()
        if layout is None:
            return
        nome = self._pedir_nome("Novo nome", layout.nome)
        if nome and nome != layout.nome:
            if self.config.layout_ativo == layout.nome:
                self.config.layout_ativo = nome
            layout.nome = nome
            self._recarregar_layouts(nome)

    def _apagar_layout(self) -> None:
        layout = self._layout_atual()
        if layout is None:
            return
        if layout.nome == self.config.layout_ativo:
            avisar(self, "Apagar layout", "Não dá para apagar o layout ativo. Ative outro antes.", "aviso")
            return
        if confirmar(self, "Apagar layout", f"Apagar o layout {layout.nome}?", "Apagar", destrutivo=True):
            self.config.layouts.remove(layout)
            self._recarregar_layouts()

    def _ativar_layout(self) -> None:
        layout = self._layout_atual()
        if layout is not None:
            self.config.layout_ativo = layout.nome
            self._recarregar_layouts(layout.nome)

    def _selecao_mudou(self, paineis: list) -> None:
        self.editor.zona_destacada = None
        self.form.mostrar(None)
        self.botao_criar_zona.setEnabled(bool(paineis))

    def _zona_clicada(self, zona_id: str) -> None:
        layout = self._layout_atual()
        zona = next((z for z in layout.zonas if z.id == zona_id), None) if layout else None
        self.form.mostrar(zona)

    def _criar_zona(self) -> None:
        layout = self._layout_atual()
        paineis = list(self.editor.selecao)
        if layout is None or not paineis:
            return
        erro = validar_zona(self.config.parede, paineis)
        ocupados = [n for n in paineis if zona_do_painel(layout, n)]
        if not erro and ocupados:
            erro = f"O painel {ocupados[0]} já está em outra zona."
        if erro:
            avisar(self, "Criar zona", erro, "perigo")
            return
        zona = Zona(novo_id(), proximo_nome_zona(layout), sorted(paineis))
        layout.zonas.append(zona)
        self.editor.selecao = []
        self.editor.zona_destacada = zona.id
        self.editor.update()
        self.form.mostrar(zona)

    def _apagar_zona(self) -> None:
        layout = self._layout_atual()
        zona = self.form.zona
        if layout is None or zona is None:
            avisar(self, "Apagar zona", "Clique numa zona para escolhê-la.")
            return
        if confirmar(self, "Apagar zona", f"Apagar a zona {zona.nome}?", "Apagar", destrutivo=True):
            layout.zonas.remove(zona)
            self.form.mostrar(None)
            self.editor.update()

    # ---------- aba Parede ----------

    def _aba_parede(self) -> QWidget:
        self.parede_ok = Etiqueta("", "sucesso")
        self.aviso_parede = Texto("", "erro")
        self.aviso_parede.setWordWrap(True)
        self.tabela = Tabela(["Tela", "Posição e tamanho (pixels)", "Linhas", "Colunas", "Números dos painéis"],
                             coluna_flexivel=4)
        # linhas, colunas e números se editam aqui (duplo clique); a Tabela do tcm-ui vem só leitura
        self.tabela.setEditTriggers(Tabela.EditTrigger.DoubleClicked | Tabela.EditTrigger.EditKeyPressed
                                    | Tabela.EditTrigger.AnyKeyPressed)
        self.tabela.setSortingEnabled(False)
        self.tabela.itemChanged.connect(self._tabela_mudou)
        usar = Botao("Usar as telas detectadas agora", "secundario", icone="executar")
        usar.clicked.connect(self._usar_monitores_atuais)
        padrao = Botao("Numeração padrão", "secundario")
        padrao.clicked.connect(self._numeracao_padrao)
        linha = QHBoxLayout()
        linha.addWidget(usar)
        linha.addWidget(padrao)
        linha.addStretch()
        explica = Texto(
            "Cada tela do Windows é dividida em linhas × colunas de painéis. Os números devem seguir a ordem "
            "da parede física, da esquerda para a direita e de cima para baixo dentro de cada tela."
        )
        explica.setWordWrap(True)
        pagina = QWidget()
        caixa = QVBoxLayout(pagina)
        m = ESPACO["lg"]
        caixa.setContentsMargins(m, m, m, m)
        caixa.setSpacing(ESPACO["md"])
        caixa.addWidget(self.parede_ok, 0, Qt.AlignmentFlag.AlignLeft)
        caixa.addWidget(self.aviso_parede)
        caixa.addWidget(explica)
        caixa.addWidget(self.tabela)
        caixa.addLayout(linha)
        caixa.addStretch(1)
        return pagina

    def _recarregar_parede(self) -> None:
        atuais = monitores.listar()
        if parede_confere(self.config.parede, atuais):
            self.parede_ok.definir(f"As telas detectadas batem com a configuração ({len(atuais)} tela(s))", "sucesso")
            self.parede_ok.show()
            self.aviso_parede.hide()
        else:
            self.parede_ok.hide()
            self.aviso_parede.show()
            detectadas = "; ".join(f"{m.largura}×{m.altura} em ({m.x}, {m.y})" for m in atuais)
            self.aviso_parede.setText(
                "Atenção: as telas detectadas agora não batem com a configuração. Enquanto for assim o vigia "
                f"fica parado. Detectadas: {detectadas}"
            )
        self.tabela.blockSignals(True)
        self.tabela.setRowCount(len(self.config.parede))
        for i, m in enumerate(self.config.parede):
            r = m.retangulo
            valores = [f"Tela {i + 1}", f"{r.largura}×{r.altura} em ({r.x}, {r.y})", str(m.linhas), str(m.colunas),
                       ", ".join(map(str, m.numeros))]
            for coluna, valor in enumerate(valores):
                item = QTableWidgetItem(valor)
                if coluna < 2:
                    item.setFlags(item.flags() & ~Qt.ItemFlag.ItemIsEditable)
                self.tabela.setItem(i, coluna, item)
        self.tabela.blockSignals(False)
        altura = self.tabela.horizontalHeader().height() + sum(
            self.tabela.rowHeight(i) for i in range(self.tabela.rowCount()))
        self.tabela.setFixedHeight(altura + 2)
        self.editor.definir(self.config.parede, self._layout_atual())

    def _tabela_mudou(self, item: QTableWidgetItem) -> None:
        m = self.config.parede[item.row()]
        try:
            if item.column() == 2:
                m.linhas = max(1, int(item.text()))
            elif item.column() == 3:
                m.colunas = max(1, int(item.text()))
            elif item.column() == 4:
                m.numeros = [int(p) for p in item.text().replace(";", ",").split(",") if p.strip()]
        except ValueError:
            avisar(self, "Parede", "Use só números.", "perigo")
        self._recarregar_parede()

    def _usar_monitores_atuais(self) -> None:
        linhas = self.config.parede[0].linhas if self.config.parede else 2
        colunas = self.config.parede[0].colunas if self.config.parede else 2
        self.config.parede = parede_padrao(monitores.listar(), linhas, colunas)
        self._recarregar_parede()

    def _numeracao_padrao(self) -> None:
        if not self.config.parede:
            return
        nova = parede_padrao([m.retangulo for m in self.config.parede], self.config.parede[0].linhas, self.config.parede[0].colunas)
        self.config.parede = nova
        self._recarregar_parede()

    # ---------- aba Ajustes ----------

    def _aba_ajustes(self) -> QWidget:
        a = self.config.ajustes

        def numero(valor, minimo, maximo, sufixo):
            s = QSpinBox()
            s.setRange(minimo, maximo)
            s.setValue(valor)
            s.setSuffix(sufixo)
            return s

        self.campo_intervalo = numero(a.intervalo_vigia_s, 1, 600, " s")
        self.campo_travada = numero(a.tempo_travada_s, 10, 3600, " s")
        self.campo_recuo = numero(a.recuo_s, 0, 3600, " s")
        self.campo_manutencao = numero(a.manutencao_min, 1, 600, " min")
        self.campo_abertura = numero(a.timeout_abertura_s, 10, 600, " s")
        self.campo_atualizar = CaixaSelecao("Procurar atualizações automaticamente")
        self.campo_atualizar.setChecked(a.atualizar_automatico)
        self.campo_intervalo_atualizacao = numero(a.intervalo_atualizacao_h, 1, 168, " h")
        self.campo_atualizar.toggled.connect(self.campo_intervalo_atualizacao.setEnabled)
        self.campo_intervalo_atualizacao.setEnabled(a.atualizar_automatico)
        self.campo_navegador = CampoTexto()
        self.campo_navegador.setText(a.caminho_navegador)
        procurar = Botao("Procurar…", "secundario")
        procurar.clicked.connect(self._procurar_navegador)
        linha_nav = QHBoxLayout()
        linha_nav.addWidget(self.campo_navegador)
        linha_nav.addWidget(procurar)

        self.iniciar_windows = CaixaSelecao("Iniciar o TelaTorre junto com o Windows")
        self.iniciar_windows.setChecked(inicializacao.instalado())
        self.iniciar_windows.toggled.connect(self._alternar_inicializacao)
        trocar_senha = Botao("Trocar senha…", "secundario", icone="chave")
        trocar_senha.clicked.connect(self._trocar_senha)

        pagina = QWidget()
        externo = QVBoxLayout(pagina)
        m = ESPACO["lg"]
        externo.setContentsMargins(m, m, m, m)
        cartao = Cartao("Ajustes", "Valem depois de Salvar.")
        cartao.setMaximumWidth(900)
        f = _formulario()
        cartao.corpo.addLayout(f)
        externo.addWidget(cartao)
        externo.addStretch(1)
        f.addRow("Conferir as janelas a cada:", self.campo_intervalo)
        f.addRow("Fechar e reabrir se travada por:", self.campo_travada)
        f.addRow("Depois que alguém mover uma janela, esperar:", self.campo_recuo)
        f.addRow("Modo manutenção dura:", self.campo_manutencao)
        f.addRow("Tempo para um site/programa abrir:", self.campo_abertura)
        f.addRow("Navegador:", linha_nav)
        f.addRow("Versão instalada:", QLabel(VERSAO))
        f.addRow(self.campo_atualizar)
        f.addRow("Procurar atualização a cada:", self.campo_intervalo_atualizacao)
        f.addRow(self.iniciar_windows)
        f.addRow(trocar_senha)
        trocar_senha.setSizePolicy(QSizePolicy.Policy.Fixed, QSizePolicy.Policy.Fixed)
        return pagina

    def _procurar_navegador(self) -> None:
        caminho, _ = QFileDialog.getOpenFileName(self, "Navegador", "", "Programas (*.exe)")
        if caminho:
            self.campo_navegador.setText(str(Path(caminho)))

    def _alternar_inicializacao(self, ligado: bool) -> None:
        if ligado:
            inicializacao.instalar()
        else:
            inicializacao.desinstalar()

    def _trocar_senha(self) -> None:
        if criar_senha(self.config, lambda c: None, self, "Nova senha"):
            avisar(self, "Senha", "Senha trocada. Ela vale depois de Salvar.", "sucesso")

    def _ler_ajustes(self) -> None:
        a = self.config.ajustes
        a.intervalo_vigia_s = self.campo_intervalo.value()
        a.tempo_travada_s = self.campo_travada.value()
        a.recuo_s = self.campo_recuo.value()
        a.manutencao_min = self.campo_manutencao.value()
        a.timeout_abertura_s = self.campo_abertura.value()
        a.caminho_navegador = self.campo_navegador.text().strip()
        a.atualizar_automatico = self.campo_atualizar.isChecked()
        a.intervalo_atualizacao_h = self.campo_intervalo_atualizacao.value()

    # ---------- rodapé ----------

    def _atualizar_botao_manutencao(self) -> None:
        ligado = self.controlador.vigia.manutencao_ate is not None
        # " " antes do texto: o Botao do tcm-ui separa assim o ícone do texto
        self.botao_manutencao.setText(" Sair do modo manutenção" if ligado else " Entrar em modo manutenção")

    def _alternar_manutencao(self) -> None:
        self.controlador.alternar_manutencao(pedir=False)
        self._atualizar_botao_manutencao()

    def _salvar(self) -> None:
        self.form._gravar()
        self._ler_ajustes()
        erros = validar_config(self.config)
        if erros:
            avisar(self, "Corrija antes de salvar", "• " + "\n• ".join(erros), "perigo")
            return
        self.controlador.aplicar_config(self.config)
        self.accept()
