import pytest

from telatorre.estado import EstadoZona
from telatorre.modelo import Config, Layout, Programa, Retangulo, Site, Zona
from telatorre.parede import parede_padrao
from telatorre.vigia import StatusVigia, Vigia

from fakes import MON1, MON2, Relogio, SistemaFalso

X = Site("https://x.com", "x.com")
Y = Site("https://y.com", "y.com")
PY = Programa("python.exe", ["painel.py"], "", "python.exe", "Painel")


def montar(zonas, outros_layouts=(), estado=None):
    relogio = Relogio()
    sistema = SistemaFalso(relogio)
    config = Config(
        parede=parede_padrao([MON1, MON2]),
        layouts=[Layout("L1", zonas), *outros_layouts],
        layout_ativo="L1",
    )
    salvos = []
    vigia = Vigia(sistema, config, estado or {}, relogio, ao_mudar_estado=lambda e: salvos.append(dict(e)))
    return vigia, sistema, relogio, salvos


def avancar(vigia, relogio, segundos, passo=1):
    fim = relogio.agora + segundos
    while relogio.agora < fim:
        relogio.agora += passo
        vigia.tick()


def test_abre_o_que_falta_e_posiciona():
    vigia, sistema, relogio, salvos = montar([Zona("a", "A", [1], X), Zona("c", "C", [2, 6], PY)])
    assert vigia.tick() == StatusVigia.ATIVO
    assert [c for _, c in sistema.abertos] == [("site", X.url, X.perfil), ("programa", "python.exe", ("painel.py",))]
    relogio.agora = 1
    vigia.tick()
    destinos = {vigia.estado[z].hwnd: d for z, d in (("a", None), ("c", None))}
    assert dict(sistema.posicionados) == {
        vigia.estado["a"].hwnd: Retangulo(0, 0, 1920, 1080),
        vigia.estado["c"].hwnd: Retangulo(1920, 0, 1920, 2160),
    }
    assert salvos, "estado deveria ter sido salvo"
    assert destinos


def test_adota_janela_ja_aberta():
    vigia, sistema, relogio, _ = montar([Zona("b", "B", [5], PY)])
    hwnd = sistema.criar_janela(PY)
    vigia.tick()
    assert sistema.abertos == []
    assert vigia.estado["b"].hwnd == hwnd
    assert sistema.posicionados == [(hwnd, Retangulo(0, 1080, 1920, 1080))]


def test_nao_reabre_enquanto_abrindo():
    vigia, sistema, relogio, _ = montar([Zona("a", "A", [1], X)])
    sistema.atraso_janela = 20
    vigia.tick()
    avancar(vigia, relogio, 25, passo=5)
    assert len(sistema.abertos) == 1
    assert vigia.estado["a"].hwnd is not None


def test_reabre_depois_do_tempo_de_abertura_se_o_processo_morreu():
    vigia, sistema, relogio, _ = montar([Zona("a", "A", [1], X)])
    sistema.processo_sai = True
    vigia.tick()
    avancar(vigia, relogio, 75, passo=1)
    assert len(sistema.abertos) == 2


def test_programa_sem_janela_reconhecida_nao_duplica():
    vigia, sistema, relogio, _ = montar([Zona("b", "B", [5], PY)])
    sistema.atraso_janela = 1_000_000
    vigia.tick()
    avancar(vigia, relogio, 3600, passo=5)
    assert len(sistema.abertos) == 1
    assert "não foi reconhecida" in vigia.estado["b"].erro


def test_programa_que_sai_sem_janela_espera_cresce():
    vigia, sistema, relogio, _ = montar([Zona("b", "B", [5], PY)])
    sistema.processo_sai = True
    vigia.tick()
    avancar(vigia, relogio, 3600)
    tempos = [t for t, _ in sistema.abertos]
    intervalos = [b - a for a, b in zip(tempos, tempos[1:])]
    assert intervalos == sorted(intervalos)
    assert intervalos[-1] >= 300
    assert len(tempos) < 15


def test_travada_repetida_espera_cresce():
    vigia, sistema, relogio, _ = montar([Zona("b", "B", [5], PY)])
    sistema.travar_ao_abrir = True
    vigia.tick()
    avancar(vigia, relogio, 3600)
    tempos = [t for t, _ in sistema.abertos]
    intervalos = [b - a for a, b in zip(tempos, tempos[1:])]
    assert intervalos[-1] >= intervalos[0] + 200
    assert len(tempos) < 20


def test_mesmo_perfil_cada_zona_com_seu_site():
    x2 = Site("https://x.com/outra", "x.com")
    vigia, sistema, relogio, _ = montar([Zona("a", "A", [1], X), Zona("b", "B", [5], x2)])
    sistema.atraso_janela = 3
    for _ in range(20):
        vigia.tick()
        relogio.agora += 1
    assert len(sistema.abertos) == 2
    assert sistema.janelas[vigia.estado["a"].hwnd].chave == ("site", X.url, X.perfil)
    assert sistema.janelas[vigia.estado["b"].hwnd].chave == ("site", x2.url, x2.perfil)


def test_reabre_quando_some():
    vigia, sistema, relogio, _ = montar([Zona("a", "A", [1], X)])
    vigia.tick()
    avancar(vigia, relogio, 1)
    sistema.sumir(vigia.estado["a"].hwnd)
    avancar(vigia, relogio, 6)
    assert len(sistema.abertos) == 2


def test_backoff_cresce_quando_cai_logo():
    vigia, sistema, relogio, _ = montar([Zona("b", "B", [5], PY)])
    sistema.vida_janela = 10
    vigia.tick()
    avancar(vigia, relogio, 1500)
    tempos = [t for t, _ in sistema.abertos]
    intervalos = [b - a for a, b in zip(tempos, tempos[1:])]
    assert len(tempos) <= 14
    assert intervalos[3] >= 40
    assert intervalos[4] >= 80
    assert max(intervalos) <= 300 + 10 + 2  # espera máxima + vida da janela
    assert intervalos[-1] >= 300


def test_falha_ao_abrir_nao_derruba():
    vigia, sistema, relogio, _ = montar([Zona("b", "B", [5], PY)])
    sistema.erro_abrir = "Programa não encontrado: python.exe"
    assert vigia.tick() == StatusVigia.ATIVO
    assert "não encontrado" in vigia.estado["b"].erro
    sistema.erro_abrir = None
    avancar(vigia, relogio, 6)
    assert len(sistema.abertos) == 1
    assert vigia.estado["b"].erro is None


def test_falha_numa_zona_nao_para_a_outra():
    vigia, sistema, relogio, _ = montar([Zona("b", "B", [5], PY), Zona("a", "A", [1], X)])
    original = sistema.abrir

    def abrir(conteudo, destino):
        if conteudo is PY:
            raise OSError("falhou")
        original(conteudo, destino)

    sistema.abrir = abrir
    vigia.tick()
    assert [c[0] for _, c in sistema.abertos] == ["site"]


def test_devolve_janela_fora_do_lugar_e_minimizada():
    vigia, sistema, relogio, _ = montar([Zona("a", "A", [1], X)])
    hwnd = sistema.criar_janela(X)
    vigia.tick()
    sistema.janelas[hwnd].retangulo = Retangulo(500, 500, 100, 100)
    avancar(vigia, relogio, 1)
    assert sistema.janelas[hwnd].retangulo == Retangulo(0, 0, 1920, 1080)
    sistema.janelas[hwnd].minimizada = True
    avancar(vigia, relogio, 1)
    assert sistema.janelas[hwnd].minimizada is False
    assert len(sistema.posicionados) == 3


def test_tolerancia_2px():
    vigia, sistema, relogio, _ = montar([Zona("a", "A", [1], X)])
    hwnd = sistema.criar_janela(X)
    vigia.tick()
    sistema.janelas[hwnd].retangulo = Retangulo(1, 0, 1919, 1081)
    avancar(vigia, relogio, 1)
    assert len(sistema.posicionados) == 1


def test_recuo_apos_movimento_manual():
    vigia, sistema, relogio, _ = montar([Zona("a", "A", [1], X)])
    hwnd = sistema.criar_janela(X)
    vigia.tick()
    sistema.janelas[hwnd].retangulo = Retangulo(500, 500, 100, 100)
    vigia.registrar_movimento_manual(hwnd)
    avancar(vigia, relogio, 119)
    assert len(sistema.posicionados) == 1
    avancar(vigia, relogio, 1)
    assert len(sistema.posicionados) == 2


def test_movimento_de_janela_alheia_ignorado():
    vigia, sistema, relogio, _ = montar([Zona("a", "A", [1], X)])
    vigia.registrar_movimento_manual(999)
    assert all(e.recuo_ate == 0 for e in vigia.estado.values())


def test_travada_fecha_so_depois_do_tempo():
    vigia, sistema, relogio, _ = montar([Zona("a", "A", [1], X)])
    hwnd = sistema.criar_janela(X)
    vigia.tick()
    sistema.janelas[hwnd].travada = True
    vigia.tick()
    avancar(vigia, relogio, 55)
    assert sistema.fechados == []
    avancar(vigia, relogio, 5)
    assert sistema.fechados == [(hwnd, True)]
    avancar(vigia, relogio, 6)
    assert len(sistema.abertos) == 1


def test_destravar_limpa_contagem():
    vigia, sistema, relogio, _ = montar([Zona("a", "A", [1], X)])
    hwnd = sistema.criar_janela(X)
    vigia.tick()
    sistema.janelas[hwnd].travada = True
    avancar(vigia, relogio, 50)
    sistema.janelas[hwnd].travada = False
    avancar(vigia, relogio, 1)
    assert vigia.estado["a"].travada_desde is None
    sistema.janelas[hwnd].travada = True
    avancar(vigia, relogio, 50)
    assert sistema.fechados == []


def test_manutencao_pausa_e_volta_sozinha():
    vigia, sistema, relogio, _ = montar([Zona("a", "A", [1], X)])
    vigia.entrar_manutencao()
    assert vigia.tick() == StatusVigia.MANUTENCAO
    avancar(vigia, relogio, 15 * 60 - 1)
    assert sistema.abertos == []
    avancar(vigia, relogio, 1)
    assert vigia.status == StatusVigia.ATIVO
    assert len(sistema.abertos) == 1


def test_sair_manutencao():
    vigia, sistema, relogio, _ = montar([Zona("a", "A", [1], X)])
    vigia.entrar_manutencao()
    vigia.sair_manutencao()
    assert vigia.tick() == StatusVigia.ATIVO


def test_config_aberta_pausa():
    vigia, sistema, relogio, _ = montar([Zona("a", "A", [1], X)])
    vigia.config_aberta = True
    assert vigia.tick() == StatusVigia.CONFIG_ABERTA
    assert sistema.abertos == []


def test_sem_layout():
    vigia, sistema, relogio, _ = montar([Zona("a", "A", [1], X)])
    vigia.config.layout_ativo = None
    assert vigia.tick() == StatusVigia.SEM_LAYOUT


def test_parede_nao_confere_pausa_sem_mexer():
    vigia, sistema, relogio, _ = montar([Zona("a", "A", [1], X)])
    hwnd = sistema.criar_janela(X)
    sistema.janelas[hwnd].travada = True
    sistema.lista_monitores = [MON1]
    assert vigia.tick() == StatusVigia.PAREDE_NAO_CONFERE
    avancar(vigia, relogio, 120)
    assert (sistema.abertos, sistema.posicionados, sistema.fechados) == ([], [], [])
    sistema.lista_monitores = [MON2, MON1]
    sistema.janelas[hwnd].travada = False
    avancar(vigia, relogio, 1)
    assert vigia.status == StatusVigia.ATIVO
    assert len(sistema.posicionados) == 1


def test_ativar_layout_reaproveita_e_fecha():
    l2 = Layout("L2", [Zona("x2", "A", [3, 7], X)])
    vigia, sistema, relogio, _ = montar([Zona("x", "A", [1], X), Zona("y", "B", [2, 6], Y)], [l2])
    hx = sistema.criar_janela(X)
    hy = sistema.criar_janela(Y)
    vigia.tick()
    vigia.ativar_layout("L2")
    assert vigia.config.layout_ativo == "L2"
    assert sistema.fechados == [(hy, False)]
    avancar(vigia, relogio, 1)
    assert vigia.estado["x2"].hwnd == hx
    assert sistema.janelas[hx].retangulo == Retangulo(3840, 0, 1920, 2160)
    assert sistema.abertos == []


def test_ativar_layout_inexistente():
    vigia, *_ = montar([Zona("x", "A", [1], X)])
    with pytest.raises(ValueError):
        vigia.ativar_layout("nao existe")


def test_trocar_config_conteudo_mudou_fecha_e_abre():
    vigia, sistema, relogio, _ = montar([Zona("x", "A", [1], X)])
    hx = sistema.criar_janela(X)
    vigia.tick()
    nova = Config(
        parede=vigia.config.parede,
        layouts=[Layout("L1", [Zona("x", "A", [1], Y)])],
        layout_ativo="L1",
    )
    vigia.trocar_config(nova)
    assert sistema.fechados == [(hx, False)]
    avancar(vigia, relogio, 1)
    assert sistema.abertos[-1][1] == ("site", Y.url, Y.perfil)


def test_trocar_config_mesmo_conteudo_mantem_janela():
    vigia, sistema, relogio, _ = montar([Zona("x", "A", [1], X)])
    hx = sistema.criar_janela(X)
    vigia.tick()
    nova = Config(
        parede=vigia.config.parede,
        layouts=[Layout("L1", [Zona("x", "A", [5], X)])],
        layout_ativo="L1",
    )
    vigia.trocar_config(nova)
    avancar(vigia, relogio, 1)
    assert sistema.fechados == []
    assert sistema.janelas[hx].retangulo == Retangulo(0, 1080, 1920, 1080)


def test_mesmo_perfil_duas_janelas_distintas():
    x2 = Site("https://x.com/outra", "x.com")
    vigia, sistema, relogio, _ = montar([Zona("a", "A", [1], X), Zona("b", "B", [5], x2)])
    vigia.tick()
    avancar(vigia, relogio, 10)
    assert vigia.estado["a"].hwnd != vigia.estado["b"].hwnd
    assert None not in (vigia.estado["a"].hwnd, vigia.estado["b"].hwnd)


def test_duas_zonas_mesmo_site_nao_dividem_janela():
    vigia, sistema, relogio, _ = montar([Zona("a", "A", [1], X), Zona("b", "B", [5], X)])
    sistema.criar_janela(X)
    vigia.tick()
    avancar(vigia, relogio, 1)
    assert vigia.estado["a"].hwnd != vigia.estado["b"].hwnd
    assert len(sistema.abertos) == 1


def test_arrumar_tudo_ignora_recuo_e_sai_da_manutencao():
    vigia, sistema, relogio, _ = montar([Zona("a", "A", [1], X)])
    hwnd = sistema.criar_janela(X)
    vigia.tick()
    sistema.janelas[hwnd].retangulo = Retangulo(500, 500, 100, 100)
    vigia.registrar_movimento_manual(hwnd)
    vigia.entrar_manutencao()
    assert vigia.arrumar_tudo() == StatusVigia.ATIVO
    assert sistema.janelas[hwnd].retangulo == Retangulo(0, 0, 1920, 1080)


def test_zona_sem_conteudo_ignorada():
    vigia, sistema, relogio, _ = montar([Zona("a", "A", [1])])
    vigia.tick()
    assert sistema.abertos == []


def test_hwnd_salvo_reutilizado_nao_e_adotado():
    relogio = Relogio()
    sistema = SistemaFalso(relogio)
    alheia = sistema.criar_janela(Y)
    config = Config(parede_padrao([MON1, MON2]), [Layout("L1", [Zona("a", "A", [1], X)])], "L1")
    vigia = Vigia(sistema, config, {"a": EstadoZona(hwnd=alheia)}, relogio)
    vigia.tick()
    assert alheia not in [h for h, _ in sistema.posicionados]
    assert vigia.estado["a"].hwnd != alheia


def test_hwnd_salvo_valido_e_mantido():
    relogio = Relogio()
    sistema = SistemaFalso(relogio)
    hx = sistema.criar_janela(X)
    config = Config(parede_padrao([MON1, MON2]), [Layout("L1", [Zona("a", "A", [1], X)])], "L1")
    vigia = Vigia(sistema, config, {"a": EstadoZona(hwnd=hx)}, relogio)
    vigia.tick()
    assert vigia.estado["a"].hwnd == hx
    assert sistema.abertos == []


def _com_janelas(zonas):
    vigia, sistema, relogio, salvos = montar(zonas)
    vigia.tick()
    relogio.agora = 1
    vigia.tick()
    return vigia, sistema, relogio, salvos


def test_configuracao_aberta_solta_o_sempre_no_topo_e_devolve_ao_fechar():
    # com as janelas da parede sempre no topo, a configuração e um bloco de notas ficariam por baixo
    vigia, sistema, relogio, _ = _com_janelas([Zona("a", "A", [1], X, no_topo=True), Zona("b", "B", [5], PY)])
    a = vigia.estado["a"].hwnd
    vigia.config_aberta = True
    vigia.tick()
    assert sistema.topo == [(a, False)]  # só a zona marcada "sempre no topo"
    vigia.tick()
    assert sistema.topo == [(a, False)]  # uma vez só, não a cada volta
    vigia.config_aberta = False
    vigia.tick()
    assert sistema.topo == [(a, False), (a, True)]


def test_modo_manutencao_tambem_solta_o_topo():
    vigia, sistema, relogio, _ = _com_janelas([Zona("a", "A", [1], X, no_topo=True)])
    a = vigia.estado["a"].hwnd
    vigia.entrar_manutencao()
    vigia.tick()
    vigia.sair_manutencao()
    vigia.tick()
    assert sistema.topo == [(a, False), (a, True)]


def test_fechar_tudo_fecha_as_janelas_que_o_telatorre_cuida():
    vigia, sistema, relogio, salvos = _com_janelas([Zona("a", "A", [1], X), Zona("b", "B", [5], PY)])
    hwnds = {vigia.estado["a"].hwnd, vigia.estado["b"].hwnd}
    outra = sistema.criar_janela(Y)  # aberta por fora, não é de nenhuma zona
    vigia.fechar_tudo()
    assert {h for h, _ in sistema.fechados} == hwnds
    assert all(not forcar for _, forcar in sistema.fechados)  # pede para fechar, não mata
    assert outra in sistema.janelas
    assert vigia.estado == {}
    assert salvos[-1] == {}
