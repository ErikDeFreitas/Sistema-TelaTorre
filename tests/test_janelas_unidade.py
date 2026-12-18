from telatorre import _win32, janelas
from telatorre.modelo import Retangulo


def test_posicionar_pula_janela_que_nao_responde(monkeypatch):
    chamadas = []
    monkeypatch.setattr(janelas, "responde", lambda hwnd: False)
    monkeypatch.setattr(_win32, "SetWindowPos", lambda *a: chamadas.append(a))
    monkeypatch.setattr(_win32, "ShowWindow", lambda *a: chamadas.append(a))
    monkeypatch.setattr(_win32, "SetWindowLongPtrW", lambda *a: chamadas.append(a))
    assert janelas.posicionar(123, Retangulo(0, 0, 10, 10), True, False) is False
    assert chamadas == []


class _JanelaQueMudaDeDpi:
    """Imita um programa ciente de DPI: ao chegar num monitor com outra escala, ele mesmo
    se redimensiona pela proporção (WM_DPICHANGED), só na primeira vez que muda de monitor."""

    def __init__(self, proporcao):
        self.proporcao = proporcao
        self.ret = (-900, 200, 1400, 900)  # x, y, largura, altura num monitor de 100%
        self.mudou = False

    def set_window_pos(self, hwnd, depois_de, x, y, largura, altura, flags):
        if not self.mudou:
            self.mudou = True
            largura, altura = int(largura * self.proporcao), int(altura * self.proporcao)
        self.ret = (x, y, largura, altura)
        return 1

    def rect(self, hwnd, ponteiro):
        x, y, largura, altura = self.ret
        r = ponteiro._obj
        r.left, r.top, r.right, r.bottom = x, y, x + largura, y + altura
        return 1


def _janela_falsa(monkeypatch, proporcao):
    jan = _JanelaQueMudaDeDpi(proporcao)
    monkeypatch.setattr(janelas, "responde", lambda hwnd: True)
    monkeypatch.setattr(_win32, "IsIconic", lambda hwnd: False)
    monkeypatch.setattr(_win32, "IsZoomed", lambda hwnd: False)
    monkeypatch.setattr(_win32, "GetWindowLongPtrW", lambda hwnd, i: 0)
    monkeypatch.setattr(_win32, "SetWindowLongPtrW", lambda *a: 0)
    monkeypatch.setattr(_win32, "SetWindowPos", jan.set_window_pos)
    monkeypatch.setattr(_win32, "GetWindowRect", jan.rect)
    monkeypatch.setattr(_win32, "DwmGetWindowAttribute", lambda hwnd, attr, ponteiro, tam: jan.rect(hwnd, ponteiro) and 0)
    return jan


def test_posicionar_sem_bordas_entre_monitores_de_escalas_diferentes(monkeypatch):
    # o programa cresce 25% ao chegar no monitor de 125%; o TelaTorre tem de reaplicar o tamanho
    jan = _janela_falsa(monkeypatch, 1.25)
    assert janelas.posicionar(1, Retangulo(100, 100, 800, 600), sem_bordas=True, no_topo=False)
    assert jan.ret == (100, 100, 800, 600)


def test_posicionar_no_mesmo_monitor_aplica_uma_vez_so(monkeypatch):
    jan = _janela_falsa(monkeypatch, 1.0)
    chamadas = []
    original = jan.set_window_pos
    monkeypatch.setattr(_win32, "SetWindowPos", lambda *a: chamadas.append(a) or original(*a))
    janelas.posicionar(1, Retangulo(100, 100, 800, 600), sem_bordas=True, no_topo=False)
    assert jan.ret == (100, 100, 800, 600)
    assert len(chamadas) == 1


class _JanelaDoEdge:
    """Imita uma janela do Edge: a página fica dentro dela, abaixo da barra que o próprio Edge desenha
    (36 px a 125%) e com 8/7 px de borda; tirar a moldura do Windows não tira essa barra."""

    PAGINA = 99
    MARGENS = (8, 36, 7, 7)  # esquerda, topo, direita, baixo

    def __init__(self, altura_maxima=None):
        self.ret = (500, 500, 300, 200)
        self.estilo = _win32.WS_CAPTION | _win32.WS_THICKFRAME
        self.recorte = None
        # o Windows não deixa a janela passar da altura das telas (+22 px), a não ser que o
        # SetWindowPos pule o aviso de mudança (WM_WINDOWPOSCHANGING), onde esse limite é aplicado
        self.altura_maxima = altura_maxima

    def set_window_pos(self, hwnd, depois_de, x, y, largura, altura, flags):
        if self.altura_maxima and not flags & _win32.SWP_NOSENDCHANGING:
            altura = min(altura, self.altura_maxima)
        self.ret = (x, y, largura, altura)
        return 1

    def _ret(self, hwnd):
        x, y, largura, altura = self.ret
        if hwnd == self.PAGINA:
            e, t, d, b = self.MARGENS
            return x + e, y + t, x + largura - d, y + altura - b
        return x, y, x + largura, y + altura

    def rect(self, hwnd, ponteiro):
        r = ponteiro._obj
        r.left, r.top, r.right, r.bottom = self._ret(hwnd)
        return 1


def _edge_falso(monkeypatch, altura_maxima=None):
    jan = _JanelaDoEdge(altura_maxima)
    monkeypatch.setattr(_win32, "IsWindow", lambda hwnd: True)
    monkeypatch.setattr(janelas, "responde", lambda hwnd: True)
    monkeypatch.setattr(_win32, "IsIconic", lambda hwnd: False)
    monkeypatch.setattr(_win32, "IsZoomed", lambda hwnd: False)
    monkeypatch.setattr(_win32, "GetWindowLongPtrW", lambda hwnd, i: jan.estilo)
    monkeypatch.setattr(_win32, "SetWindowLongPtrW", lambda hwnd, i, v: setattr(jan, "estilo", v) or 0)
    monkeypatch.setattr(_win32, "SetWindowPos", jan.set_window_pos)
    monkeypatch.setattr(_win32, "GetWindowRect", jan.rect)
    monkeypatch.setattr(_win32, "DwmGetWindowAttribute", lambda hwnd, attr, ponteiro, tam: jan.rect(hwnd, ponteiro) and 0)
    monkeypatch.setattr(_win32, "FindWindowExW", lambda pai, depois, classe, titulo: jan.PAGINA if pai == 1 else 0)
    monkeypatch.setattr(janelas, "_recorte_atual", lambda hwnd: jan.recorte)
    monkeypatch.setattr(janelas, "_definir_recorte", lambda hwnd, caixa: setattr(jan, "recorte", caixa))
    return jan


def test_edge_sem_bordas_esconde_a_barra_do_proprio_edge(monkeypatch):
    jan = _edge_falso(monkeypatch)
    destino = Retangulo(1920, 0, 1920, 1080)
    assert janelas.posicionar(1, destino, sem_bordas=True, no_topo=False)
    # a página (não a janela) ocupa a zona exata; barra e bordas ficam fora, recortadas
    assert janelas._ret_pagina(1) is not None
    pag = janelas._ret_pagina(1)
    assert (pag.left, pag.top, pag.right, pag.bottom) == (1920, 0, 3840, 1080)
    assert jan.ret == (1920 - 8, -36, 1920 + 15, 1080 + 43)
    assert jan.recorte == (8, 36, 8 + 1920, 36 + 1080)
    # o vigia passa a enxergar só a parte que aparece: a janela está no lugar
    assert janelas.info(1).retangulo == destino


def test_edge_com_bordas_fica_inteiro_e_sem_recorte(monkeypatch):
    jan = _edge_falso(monkeypatch)
    jan.recorte = (8, 36, 100, 100)  # de quando a zona era sem bordas
    destino = Retangulo(0, 0, 800, 600)
    janelas.posicionar(1, destino, sem_bordas=False, no_topo=False)
    assert jan.recorte is None
    assert jan.ret == (0, 0, 800, 600)


def test_edge_sem_bordas_da_altura_das_telas_nao_fica_cortado(monkeypatch):
    # zona das duas filas (2160 px): com a barra escondida em cima, a janela passa da altura
    # das telas; se o Windows cortar, a página fica menor e o vigia reposiciona a cada volta (pisca)
    jan = _edge_falso(monkeypatch, altura_maxima=2160 + 22)
    destino = Retangulo(0, 0, 1920, 2160)
    janelas.posicionar(1, destino, sem_bordas=True, no_topo=False)
    assert janelas.info(1).retangulo == destino
    assert jan.ret == (-8, -36, 1920 + 15, 2160 + 43)


def test_programa_comum_continua_com_o_limite_do_windows(monkeypatch):
    # só a janela do Edge pula o aviso; um programa comum decide o próprio tamanho
    jan = _edge_falso(monkeypatch, altura_maxima=1000)
    monkeypatch.setattr(_win32, "FindWindowExW", lambda *a: 0)
    janelas.posicionar(1, Retangulo(0, 0, 800, 1200), sem_bordas=True, no_topo=False)
    assert jan.ret[3] == 1000
