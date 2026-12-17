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
