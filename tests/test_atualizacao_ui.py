"""Atualização na interface, sem rede: busca/baixa/aplica são funções falsas e tudo roda na mesma thread."""

from types import SimpleNamespace

import pytest

from telatorre import VERSAO
from telatorre.atualizador import ErroAtualizacao
from telatorre.modelo import Ajustes

INFO = {"versao": "0.2.0", "url_exe": "https://github.com/exe", "url_sha": "https://github.com/sha",
        "tamanho": 10}


@pytest.fixture(scope="module")
def app():
    from PySide6.QtWidgets import QApplication

    return QApplication.instance() or QApplication([])


class Cena:
    def __init__(self, app, info=INFO, erro_busca=None, erro_baixa=None):
        from telatorre.ui import atualizacao

        self.agora = 100_000.0
        self.buscas, self.baixados, self.aplicados, self.avisos, self.saidas = [], [], [], [], []
        self.vigia = SimpleNamespace(manutencao_ate=None, config_aberta=False,
                                     config=SimpleNamespace(ajustes=Ajustes()))
        self.controlador = SimpleNamespace(vigia=self.vigia, preparar_saida=lambda: self.saidas.append(1))

        def buscar(repo, nome, versao):
            self.buscas.append(versao)
            if erro_busca:
                raise erro_busca
            return info

        def baixar(i, destino, progresso):
            progresso(5, 10)
            self.progresso_visto = (self.atu.dialogo.barra.value(), self.atu.dialogo.texto_mb.text())
            if erro_baixa:
                raise erro_baixa
            progresso(10, 10)
            self.baixados.append(destino)

        self.atu = atualizacao.Atualizacao(
            self.controlador, buscar=buscar, baixar=baixar,
            aplicar=lambda novo: self.aplicados.append(novo),
            encerrar=lambda: None, congelado=True, relogio=lambda: self.agora,
            em_segundo_plano=lambda f, *a: f(*a),
            avisar=lambda texto: self.avisos.append(texto))


def test_desligado_nao_busca(app):
    c = Cena(app)
    c.vigia.config.ajustes.atualizar_automatico = False
    c.atu.verificar_se_hora()
    assert c.buscas == []


def test_fora_do_exe_nao_busca(app):
    c = Cena(app)
    c.atu.congelado = False
    c.atu.verificar_se_hora()
    assert c.buscas == []


def test_respeita_intervalo(app):
    c = Cena(app, info=None)
    c.atu.verificar_se_hora()
    c.agora += 5 * 3600
    c.atu.verificar_se_hora()
    assert len(c.buscas) == 1
    c.agora += 3600
    c.atu.verificar_se_hora()
    assert len(c.buscas) == 2


@pytest.mark.parametrize("campo,valor", [("manutencao_ate", 123.0), ("config_aberta", True)])
def test_adia_em_manutencao_ou_com_configuracao_aberta(app, campo, valor):
    c = Cena(app)
    setattr(c.vigia, campo, valor)
    c.atu.verificar_se_hora()
    assert c.buscas == [] and c.aplicados == []
    setattr(c.vigia, campo, None if campo == "manutencao_ate" else False)
    c.atu.verificar_se_hora()  # assim que liberar, verifica sem esperar o intervalo
    assert len(c.aplicados) == 1


def test_achou_mostra_barra_baixa_e_aplica(app):
    c = Cena(app)
    c.atu.verificar_se_hora()
    assert c.progresso_visto == (50, "0,0 de 0,0 MB")
    assert c.baixados and c.aplicados == c.baixados
    assert c.saidas == [1]  # salvou o estado antes de trocar
    assert c.atu.dialogo is None


def test_falha_no_download_fecha_a_barra_sem_aviso(app):
    c = Cena(app, erro_baixa=ErroAtualizacao("sem conexão com o GitHub"))
    c.atu.verificar_se_hora()
    assert c.aplicados == [] and c.atu.dialogo is None
    assert c.avisos == []  # automático: só no log, nada parado na parede


def test_falha_no_aplicar_continua_na_versao_atual(app):
    c = Cena(app)

    def aplicar(novo):
        raise ErroAtualizacao("Sem permissão para atualizar o programa nesta pasta.")

    c.atu.aplicar = aplicar
    c.atu.procurar_agora()
    assert c.avisos and "Sem permissão" in c.avisos[-1]


def test_manual_em_dia_avisa(app):
    c = Cena(app, info=None)
    c.atu.procurar_agora()
    assert c.avisos == [f"O TelaTorre já está na versão mais nova ({VERSAO})."]


def test_manual_com_erro_avisa(app):
    c = Cena(app, erro_busca=ErroAtualizacao("sem conexão com o GitHub"))
    c.atu.procurar_agora()
    assert "sem conexão com o GitHub" in c.avisos[-1]


def test_manual_fora_do_exe_avisa(app):
    c = Cena(app)
    c.atu.congelado = False
    c.atu.procurar_agora()
    assert c.buscas == [] and "TelaTorre.exe" in c.avisos[-1]


def test_reinicio_falhou_nao_fecha_o_telatorre(app):
    c = Cena(app)
    encerrou = []

    def aplicar(novo):
        raise OSError("Popen falhou")

    c.atu.aplicar, c.atu.encerrar = aplicar, lambda: encerrou.append(1)
    c.atu.verificar_se_hora()
    assert encerrou == []
