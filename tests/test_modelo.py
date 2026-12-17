import json

from telatorre import caminhos
from telatorre.modelo import (
    Ajustes,
    Config,
    Layout,
    Midia,
    MonitorParede,
    Programa,
    Retangulo,
    Site,
    Zona,
    carregar_config,
    chave_conteudo,
    perfil_padrao,
    salvar_config,
)


def _config():
    return Config(
        parede=[MonitorParede(Retangulo(0, 0, 3840, 2160), 2, 2, [1, 2, 5, 6])],
        layouts=[
            Layout(
                "Operação padrão",
                [
                    Zona("z1", "A", [1], Site("https://x.com", "x.com")),
                    Zona(
                        "z2",
                        "B",
                        [5],
                        Programa("C:/py/python.exe", ["app.py", "-v"], "C:/app", "python.exe", "Painel"),
                        sem_bordas=False,
                        no_topo=True,
                    ),
                    Zona("z3", "C", [2, 6]),
                    Zona("z4", "D", [3], Midia("video", r"C:\v\a.mp4", "preencher", False, True, True)),
                    Zona("z5", "E", [4], Midia("imagem", r"\\srv\f\b.png")),
                ],
            )
        ],
        layout_ativo="Operação padrão",
        ajustes=Ajustes(intervalo_vigia_s=7),
        senha_hash="pbkdf2_sha256$1$aa$bb",
    )


def test_perfil_padrao():
    assert perfil_padrao("https://www.painel.exemplo.com.br/x?y=1") == "painel.exemplo.com.br"
    assert perfil_padrao("http://Sistema:8080/a") == "sistema_8080"
    assert perfil_padrao("nada") == "site"


def test_config_ida_e_volta(dados_temporarios):
    caminho = caminhos.caminho_config()
    config = _config()
    salvar_config(config, caminho)
    assert carregar_config(caminho) == config
    bruto = json.loads(caminho.read_text(encoding="utf-8"))
    assert bruto["versao"] == 1
    zonas = bruto["layouts"][0]["zonas"]
    assert zonas[0]["conteudo"]["tipo"] == "site"
    assert zonas[1]["conteudo"]["tipo"] == "programa"
    assert zonas[2]["conteudo"] is None


def test_config_inexistente_devolve_none(tmp_path):
    assert carregar_config(tmp_path / "nao_existe.json") is None


def test_config_corrompido_vira_padrao(tmp_path):
    caminho = tmp_path / "config.json"
    caminho.write_text("{quebrado", encoding="utf-8")
    assert carregar_config(caminho) is None
    assert not caminho.exists()
    sobras = list(tmp_path.glob("config.json.corrompido-*"))
    assert len(sobras) == 1
    assert sobras[0].read_text(encoding="utf-8") == "{quebrado"


def test_salvar_e_atomico(tmp_path):
    caminho = tmp_path / "config.json"
    salvar_config(_config(), caminho)
    salvar_config(_config(), caminho)
    assert caminho.exists()
    assert not (tmp_path / "config.json.tmp").exists()


def test_campos_desconhecidos_e_faltando(tmp_path):
    caminho = tmp_path / "config.json"
    caminho.write_text(
        json.dumps({"versao": 1, "parede": [], "layouts": [], "campo_novo": 1, "ajustes": {"recuo_s": 30}}),
        encoding="utf-8",
    )
    config = carregar_config(caminho)
    assert config.ajustes.recuo_s == 30
    assert config.ajustes.intervalo_vigia_s == 5
    assert config.layout_ativo is None


def test_chave_conteudo():
    a = Zona("1", "A", [1], Site("https://x.com", "x.com"))
    b = Zona("2", "B", [2], Site("https://x.com", "x.com"))
    assert chave_conteudo(a.conteudo) == chave_conteudo(b.conteudo)
    assert chave_conteudo(None) is None
    p = Programa("a.exe", ["1"], "", "a.exe", "")
    assert chave_conteudo(p) == ("programa", "a.exe", ("1",))


def test_pasta_dados_usa_variavel(dados_temporarios):
    assert caminhos.pasta_dados() == dados_temporarios
    assert dados_temporarios.is_dir()
    assert caminhos.pasta_perfis().is_dir()
    assert caminhos.pasta_logs().is_dir()


def test_config_json_que_nao_e_objeto_vira_padrao(tmp_path):
    for conteudo in ("null", "[]", '"x"', '{"parede": 5}'):
        caminho = tmp_path / "config.json"
        caminho.write_text(conteudo, encoding="utf-8")
        assert carregar_config(caminho) is None, conteudo
        assert not caminho.exists()
        for f in tmp_path.glob("config.json.corrompido-*"):
            f.unlink()


def test_config_travado_por_outro_programa_nao_derruba(tmp_path, monkeypatch):
    import os

    caminho = tmp_path / "config.json"
    caminho.write_text("{quebrado", encoding="utf-8")

    def negar(*a):
        raise PermissionError("em uso")

    monkeypatch.setattr(os, "replace", negar)
    assert carregar_config(caminho) is None


def test_ajustes_de_atualizacao_padrao_e_ida_e_volta(tmp_path):
    from telatorre.modelo import Ajustes

    caminho = tmp_path / "config.json"
    caminho.write_text(json.dumps({"versao": 1, "parede": [], "layouts": [], "layout_ativo": None,
                                   "ajustes": {"intervalo_vigia_s": 7}}), encoding="utf-8")
    config = carregar_config(caminho)
    assert config.ajustes.atualizar_automatico is True
    assert config.ajustes.intervalo_atualizacao_h == 6
    config.ajustes = Ajustes(atualizar_automatico=False, intervalo_atualizacao_h=24)
    salvar_config(config, caminho)
    lido = carregar_config(caminho)
    assert lido.ajustes.atualizar_automatico is False
    assert lido.ajustes.intervalo_atualizacao_h == 24
