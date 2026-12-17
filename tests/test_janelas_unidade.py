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
