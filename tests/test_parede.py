from telatorre.modelo import Layout, Retangulo, Zona
from telatorre.parede import (
    conflitos,
    layout_inicial,
    localizar_painel,
    paineis_livres,
    parede_confere,
    parede_padrao,
    retangulo_da_zona,
    validar_zona,
)

MON1 = Retangulo(0, 0, 3840, 2160)
MON2 = Retangulo(3840, 0, 3840, 2160)


def test_parede_padrao_numera_como_a_torre():
    for ordem in ([MON1, MON2], [MON2, MON1]):
        parede = parede_padrao(ordem)
        assert [m.retangulo for m in parede] == [MON1, MON2]
        assert parede[0].numeros == [1, 2, 5, 6]
        assert parede[1].numeros == [3, 4, 7, 8]


def test_localizar_painel():
    parede = parede_padrao([MON1, MON2])
    assert localizar_painel(parede, 6) == (0, 1, 1)
    assert localizar_painel(parede, 3) == (1, 0, 0)


def test_retangulo_painel_unico():
    parede = parede_padrao([MON1, MON2])
    assert retangulo_da_zona(parede, [6]) == Retangulo(1920, 1080, 1920, 1080)
    assert retangulo_da_zona(parede, [3]) == Retangulo(3840, 0, 1920, 1080)


def test_retangulo_em_pe_e_bloco():
    parede = parede_padrao([MON1, MON2])
    assert retangulo_da_zona(parede, [3, 7]) == Retangulo(3840, 0, 1920, 2160)
    assert retangulo_da_zona(parede, [1, 2, 5, 6]) == MON1
    assert retangulo_da_zona(parede, [7, 8]) == Retangulo(3840, 1080, 3840, 1080)


def test_retangulo_divisao_com_resto():
    parede = parede_padrao([Retangulo(0, 0, 1001, 601)], linhas=2, colunas=2)
    assert retangulo_da_zona(parede, [1]) == Retangulo(0, 0, 500, 300)
    assert retangulo_da_zona(parede, [4]) == Retangulo(500, 300, 501, 301)


def test_validar_zona():
    parede = parede_padrao([MON1, MON2])
    assert "retângulo" in validar_zona(parede, [2, 7])
    assert "retângulo" in validar_zona(parede, [1, 6])
    assert "não existe" in validar_zona(parede, [9])
    assert "pelo menos um" in validar_zona(parede, [])
    assert validar_zona(parede, [5, 1]) is None
    assert validar_zona(parede, [1, 2, 5, 6]) is None


def test_zona_atravessa_as_duas_telas():
    parede = parede_padrao([MON1, MON2])
    assert validar_zona(parede, [2, 3, 6, 7]) is None
    assert retangulo_da_zona(parede, [2, 3, 6, 7]) == Retangulo(1920, 0, 3840, 2160)
    assert retangulo_da_zona(parede, [2, 3]) == Retangulo(1920, 0, 3840, 1080)
    assert retangulo_da_zona(parede, [1, 2, 3, 4]) == Retangulo(0, 0, 7680, 1080)


def test_zona_entre_telas_com_buraco_nao_vale():
    longe = Retangulo(5000, 0, 3840, 2160)  # sobra um vão entre as telas
    parede = parede_padrao([MON1, longe])
    assert "retângulo" in validar_zona(parede, [2, 3])
    desalinhada = Retangulo(3840, 500, 3840, 2160)
    parede = parede_padrao([MON1, desalinhada])
    assert "retângulo" in validar_zona(parede, [2, 3])


def test_monitor_com_origem_negativa():
    esquerda = Retangulo(-3840, 0, 3840, 2160)
    parede = parede_padrao([MON1, esquerda])
    assert parede[0].retangulo == esquerda
    assert parede[0].numeros == [1, 2, 5, 6]
    assert retangulo_da_zona(parede, [2]) == Retangulo(-1920, 0, 1920, 1080)


def test_parede_confere():
    parede = parede_padrao([MON1, MON2])
    assert parede_confere(parede, [MON2, MON1])
    assert not parede_confere(parede, [MON1])
    assert not parede_confere(parede, [MON1, Retangulo(3840, 0, 2560, 1440)])


def test_layout_inicial_sem_conflitos():
    parede = parede_padrao([MON1, MON2])
    layout = layout_inicial(parede)
    assert layout.nome == "Operação padrão"
    assert [z.paineis for z in layout.zonas] == [[1], [5], [2, 6], [3, 7], [4, 8]]
    assert [z.nome for z in layout.zonas] == ["A", "B", "C", "D", "E"]
    assert all(z.conteudo is None for z in layout.zonas)
    assert len({z.id for z in layout.zonas}) == 5
    assert conflitos(layout) == []
    assert paineis_livres(parede, layout) == set()


def test_conflitos_e_livres():
    parede = parede_padrao([MON1, MON2])
    layout = Layout("x", [Zona("1", "A", [1, 2]), Zona("2", "B", [2])])
    assert conflitos(layout) == [2]
    assert paineis_livres(parede, layout) == {3, 4, 5, 6, 7, 8}
