import hashlib
import io
import json
import os

import pytest

from telatorre import atualizador as at

EXE = b"MZ" + b"\0" * (6 * 1024 * 1024)
SHA = hashlib.sha256(EXE).hexdigest()


class Resposta(io.BytesIO):
    def __init__(self, dados: bytes, url: str = "https://github.com/x", headers=None):
        super().__init__(dados)
        self._url = url
        self.headers = headers or {}

    def geturl(self):
        return self._url

    def __enter__(self):
        return self

    def __exit__(self, *a):
        self.close()


def release(tag="v0.2.0", draft=False, prerelease=False, sha=True):
    ativos = [{"name": "TelaTorre.exe", "browser_download_url": "https://github.com/exe", "size": len(EXE)}]
    if sha:
        ativos.append({"name": "TelaTorre.exe.sha256", "browser_download_url": "https://github.com/sha"})
    return {"tag_name": tag, "draft": draft, "prerelease": prerelease, "assets": ativos}


@pytest.fixture
def rede(monkeypatch):
    respostas = {}

    def abrir(url, timeout=10):
        r = respostas[url]
        if isinstance(r, Exception):
            raise r
        return r() if callable(r) else Resposta(r)

    monkeypatch.setattr(at, "_abrir", abrir)
    return respostas


API = "https://api.github.com/repos/Dono/Repo/releases/latest"


def test_versao_tupla():
    assert at.versao_tupla("v1.2.3") == (1, 2, 3)
    assert at.versao_tupla("0.2") == (0, 2, 0)


def test_busca_acha_versao_maior(rede):
    rede[API] = json.dumps(release()).encode()
    info = at.buscar_atualizacao("Dono/Repo", "TelaTorre.exe", "0.1.0")
    assert info == {"versao": "0.2.0", "url_exe": "https://github.com/exe",
                    "url_sha": "https://github.com/sha", "tamanho": len(EXE)}


@pytest.mark.parametrize("rel", [release(tag="v0.1.0"), release(tag="v0.0.9"),
                                 release(draft=True), release(prerelease=True)])
def test_busca_ignora_igual_menor_rascunho_e_prerelease(rede, rel):
    rede[API] = json.dumps(rel).encode()
    assert at.buscar_atualizacao("Dono/Repo", "TelaTorre.exe", "0.1.0") is None


def test_busca_sem_release_publicada(rede):
    rede[API] = at.ErroAtualizacao("HTTP 404")
    assert at.buscar_atualizacao("Dono/Repo", "TelaTorre.exe", "0.1.0") is None


def test_busca_release_sem_sha_e_erro(rede):
    rede[API] = json.dumps(release(sha=False)).encode()
    with pytest.raises(at.ErroAtualizacao):
        at.buscar_atualizacao("Dono/Repo", "TelaTorre.exe", "0.1.0")


def test_busca_repositorio_invalido():
    with pytest.raises(at.ErroAtualizacao):
        at.buscar_atualizacao("x/y/../z", "TelaTorre.exe", "0.1.0")


INFO = {"versao": "0.2.0", "url_exe": "https://github.com/exe", "url_sha": "https://github.com/sha",
        "tamanho": len(EXE)}


def test_baixa_confere_e_informa_progresso(rede, tmp_path):
    rede["https://github.com/sha"] = f"{SHA}  TelaTorre.exe\n".encode()
    rede["https://github.com/exe"] = EXE
    chamadas = []
    destino = tmp_path / "TelaTorre.exe.novo"
    at.baixar_e_verificar(INFO, destino, lambda lidos, total: chamadas.append((lidos, total)))
    assert destino.read_bytes() == EXE
    assert chamadas[-1] == (len(EXE), len(EXE))


@pytest.mark.parametrize("sha,exe", [
    ("0" * 64, EXE),                                              # hash errado
    (hashlib.sha256(b"MZ" + b"x" * 10).hexdigest(), b"MZ" + b"x" * 10),  # curto demais
    (hashlib.sha256(b"PK" + EXE[2:]).hexdigest(), b"PK" + EXE[2:]),      # não é exe
    ("nada", EXE),                                                # .sha256 inválido
])
def test_baixa_com_problema_apaga_arquivo(rede, tmp_path, sha, exe):
    rede["https://github.com/sha"] = sha.encode()
    rede["https://github.com/exe"] = exe
    destino = tmp_path / "TelaTorre.exe.novo"
    with pytest.raises(at.ErroAtualizacao):
        at.baixar_e_verificar(INFO, destino)
    assert not destino.exists()


def test_abrir_recusa_host_fora_da_lista():
    with pytest.raises(at.ErroAtualizacao):
        at._abrir("https://exemplo.com/TelaTorre.exe")
    with pytest.raises(at.ErroAtualizacao):
        at._abrir("http://github.com/x")


def test_aplicar_troca_o_exe(tmp_path):
    atual = tmp_path / "TelaTorre.exe"
    novo = tmp_path / "TelaTorre.exe.novo"
    atual.write_bytes(b"velho")
    novo.write_bytes(b"novo")
    at.aplicar_e_reiniciar(novo, atual, reiniciar=False)
    assert atual.read_bytes() == b"novo"
    assert (tmp_path / "TelaTorre.exe.antigo").read_bytes() == b"velho"
    assert not novo.exists()


def test_aplicar_desfaz_se_a_segunda_troca_falha(tmp_path, monkeypatch):
    atual = tmp_path / "TelaTorre.exe"
    atual.write_bytes(b"velho")
    novo = tmp_path / "nao-existe.novo"
    with pytest.raises(at.ErroAtualizacao):
        at.aplicar_e_reiniciar(novo, atual, reiniciar=False)
    assert atual.read_bytes() == b"velho"


def test_aplicar_reinicia_com_argumento(tmp_path, monkeypatch):
    atual = tmp_path / "TelaTorre.exe"
    novo = tmp_path / "TelaTorre.exe.novo"
    atual.write_bytes(b"velho")
    novo.write_bytes(b"novo")
    abertos = []
    monkeypatch.setattr(at.subprocess, "Popen", lambda args, **kw: abertos.append((args, kw)))
    at.aplicar_e_reiniciar(novo, atual)
    args, kw = abertos[0]
    assert args == [str(atual), at.ARG_APOS_ATUALIZAR]
    assert kw["env"]["PYINSTALLER_RESET_ENVIRONMENT"] == "1"
    assert kw["cwd"] == str(tmp_path)


def test_limpar_temporarios(tmp_path):
    atual = tmp_path / "TelaTorre.exe"
    for sufixo in (".antigo", ".novo"):
        (tmp_path / f"TelaTorre.exe{sufixo}").write_bytes(b"x")
    at.limpar_temporarios(atual)
    assert os.listdir(tmp_path) == []


def test_hora_de_verificar():
    h = 3600
    assert at.hora_de_verificar(100.0, None, 6)
    assert not at.hora_de_verificar(100.0 + 5 * h, 100.0, 6)
    assert at.hora_de_verificar(100.0 + 6 * h, 100.0, 6)
    assert at.hora_de_verificar(100.0 + 2 * h, 100.0, 0)  # intervalo inválido conta como 1 h
