from telatorre.modelo import Layout, Retangulo, Zona
from telatorre.parede import parede_padrao
from telatorre.ui.editor_parede import paineis_entre, proximo_nome_zona, zona_do_painel

PAREDE = parede_padrao([Retangulo(0, 0, 3840, 2160), Retangulo(3840, 0, 3840, 2160)])


def test_paineis_entre():
    assert paineis_entre(PAREDE, 1, 6) == [1, 2, 5, 6]
    assert paineis_entre(PAREDE, 5, 1) == [1, 5]
    assert paineis_entre(PAREDE, 8, 8) == [8]
    assert paineis_entre(PAREDE, 2, 3) == [2, 3]
    assert paineis_entre(PAREDE, 7, 2) == [2, 3, 6, 7]
    assert paineis_entre(PAREDE, 1, 8) == [1, 2, 3, 4, 5, 6, 7, 8]


def test_zona_do_painel():
    layout = Layout("x", [Zona("a", "A", [1]), Zona("c", "C", [2, 6])])
    assert zona_do_painel(layout, 6).id == "c"
    assert zona_do_painel(layout, 3) is None


def test_proximo_nome_zona():
    assert proximo_nome_zona(Layout("x", [])) == "A"
    assert proximo_nome_zona(Layout("x", [Zona("1", "A", [1]), Zona("2", "C", [2])])) == "B"
    todas = [Zona(str(i), chr(65 + i), [1]) for i in range(26)]
    assert proximo_nome_zona(Layout("x", todas)) == "AA"


from telatorre.modelo import Config, Programa, Site
from telatorre.ui.janela_config import validar_config


def _cfg(zonas, ativo="L"):
    return Config(PAREDE, [Layout("L", zonas)], ativo)


def test_validar_config_ok():
    assert validar_config(_cfg([Zona("a", "A", [1], Site("https://x", "x"))])) == []


def test_validar_config_erros():
    assert any("mais de uma zona" in e for e in validar_config(_cfg([Zona("a", "A", [1]), Zona("b", "B", [1])])))
    assert any("retângulo" in e for e in validar_config(_cfg([Zona("a", "A", [2, 7])])))
    assert validar_config(_cfg([Zona("a", "A", [2, 3, 6, 7], Site("https://x", "x"))])) == []
    assert any("endereço" in e for e in validar_config(_cfg([Zona("a", "A", [1], Site("", "x"))])))
    assert any("executável" in e for e in validar_config(_cfg([Zona("a", "A", [1], Programa("", [], "", "", ""))])))
    assert any("layout ativo" in e for e in validar_config(_cfg([], ativo="outro")))


def test_validar_config_processo_bat():
    erros = validar_config(_cfg([Zona("a", "A", [1], Programa(r"C:\x\inicia.bat", [], "", "inicia.bat", ""))]))
    assert any("nome do processo" in e for e in erros)


def test_validar_config_midia():
    from telatorre.modelo import Midia
    from telatorre.ui.editor_parede import resumo_conteudo

    assert validar_config(_cfg([Zona("a", "A", [1], Midia("video", r"C:\v\a.mp4"))])) == []
    assert any("falta o arquivo" in e for e in validar_config(_cfg([Zona("a", "A", [1], Midia("video", ""))])))
    assert any("formato" in e for e in validar_config(_cfg([Zona("a", "A", [1], Midia("video", r"C:\v\a.mov"))])))
    assert resumo_conteudo(Zona("a", "A", [1], Midia("video", r"C:\v\abertura.mp4"))) == "abertura.mp4"
    assert resumo_conteudo(Zona("a", "A", [1], Midia("imagem", ""))) == "imagem"
