import json

from telatorre.estado import EstadoZona, carregar_estado, salvar_estado


def test_estado_ida_e_volta_so_hwnd(tmp_path):
    caminho = tmp_path / "estado.json"
    salvar_estado({"z1": EstadoZona(hwnd=123, falhas=3), "z2": EstadoZona()}, caminho)
    assert json.loads(caminho.read_text(encoding="utf-8")) == {"versao": 1, "zonas": {"z1": {"hwnd": 123}}}
    estado = carregar_estado(caminho)
    assert estado["z1"].hwnd == 123
    assert estado["z1"].falhas == 0
    assert "z2" not in estado


def test_estado_corrompido_vazio(tmp_path):
    caminho = tmp_path / "estado.json"
    caminho.write_text("{x", encoding="utf-8")
    assert carregar_estado(caminho) == {}
    assert carregar_estado(tmp_path / "nao.json") == {}
