import time
from pathlib import Path

import psutil
import pytest

from telatorre import processos, sistema_windows
from telatorre.modelo import Ajustes, Config, Programa, Retangulo, Site
from telatorre.sistema import JanelaInfo


class ProcFalso:
    def __init__(self, pid, nome, cmd, negar=False):
        self.pid, self._nome, self._cmd, self._negar = pid, nome, cmd, negar

    def name(self):
        if self._negar:
            raise psutil.AccessDenied(self.pid)
        return self._nome

    def cmdline(self):
        if self._negar:
            raise psutil.AccessDenied(self.pid)
        return self._cmd


PERFIS = Path(r"C:\TelaTorre\dados\perfis")


def test_argumentos_site():
    args = processos.argumentos_site(
        Site("https://x.com", "x.com"), "msedge.exe", PERFIS, Retangulo(1920, 0, 1920, 2160)
    )
    assert args == [
        "msedge.exe",
        "--app=https://x.com",
        rf"--user-data-dir={PERFIS / 'x.com'}",
        "--no-first-run",
        "--no-default-browser-check",
        "--new-window",
        "--window-position=1920,0",
        "--window-size=1920,2160",
    ]


def test_pids_do_perfil_acha_so_o_perfil_certo():
    lista = [
        ProcFalso(1, "msedge.exe", ["msedge.exe", r"--user-data-dir=c:/telatorre/dados/perfis/x.com", "--app=a"]),
        ProcFalso(2, "msedge.exe", ["msedge.exe", r"--user-data-dir=C:\TelaTorre\dados\perfis\y.com"]),
        ProcFalso(3, "msedge.exe", ["msedge.exe"]),
        ProcFalso(4, "notepad.exe", [r"--user-data-dir=C:\TelaTorre\dados\perfis\x.com"]),
    ]
    assert processos.pids_do_perfil(PERFIS / "x.com", lista) == {1}


def test_pids_do_perfil_ignora_access_denied():
    lista = [ProcFalso(1, "msedge.exe", [], negar=True)]
    assert processos.pids_do_perfil(PERFIS / "x.com", lista) == set()


def test_pids_do_programa_sem_maiusculas():
    lista = [ProcFalso(7, "Python.EXE", []), ProcFalso(8, "pythonw.exe", []), ProcFalso(9, "x", [], negar=True)]
    p = Programa(r"C:\py\python.exe", [], "", "python.exe", "")
    assert processos.pids_do_programa(p, lista) == {7}


def _janela(hwnd, pid, titulo="Painel"):
    return JanelaInfo(hwnd, pid, titulo, Retangulo(0, 0, 10, 10), False)


@pytest.fixture
def sistema(monkeypatch):
    config = Config([], [], None, Ajustes(caminho_navegador="msedge.exe"))
    monkeypatch.setattr(sistema_windows.processos, "pids_do_programa", lambda p, processos=None: {5})
    monkeypatch.setattr(sistema_windows.processos, "pids_do_perfil", lambda pasta, processos=None: {6})
    return sistema_windows.SistemaWindows(lambda: config)


def test_encontrar_janela_ignora_ja_tomadas(sistema, monkeypatch):
    monkeypatch.setattr(sistema_windows.janelas, "listar", lambda pids=None: [_janela(10, 6), _janela(11, 6)])
    site = Site("https://x.com", "x.com")
    assert sistema.encontrar_janela(site, set()) == 10
    assert sistema.encontrar_janela(site, {10}) == 11
    assert sistema.encontrar_janela(site, {10, 11}) is None


def test_encontrar_programa_filtra_titulo(sistema, monkeypatch):
    monkeypatch.setattr(
        sistema_windows.janelas, "listar", lambda pids=None: [_janela(20, 5, "Console"), _janela(21, 5, "Meu PAINEL v2")]
    )
    p = Programa("python.exe", [], "", "python.exe", "painel")
    assert sistema.encontrar_janela(p, set()) == 21


def test_pertence(sistema, monkeypatch):
    monkeypatch.setattr(sistema_windows.janelas, "info", lambda h: _janela(h, 6 if h == 30 else 99))
    site = Site("https://x.com", "x.com")
    assert sistema.pertence(30, site)
    assert not sistema.pertence(31, site)


def test_abrir_programa_caminho_errado():
    with pytest.raises(OSError, match="não encontrado"):
        processos.abrir_programa(Programa(r"C:\nao\existe.exe", [], "", "existe.exe", ""))


def test_abrir_site_navegador_errado(sistema, monkeypatch):
    sistema._config().ajustes.caminho_navegador = r"C:\nao\existe\msedge.exe"
    with pytest.raises(OSError, match="Navegador não encontrado"):
        sistema.abrir(Site("https://x.com", "x.com"), Retangulo(0, 0, 10, 10))


@pytest.mark.windows
def test_sistema_real_com_notepad():
    from telatorre import dpi

    dpi.garantir_dpi_por_monitor()
    config = Config([], [], None)
    real = sistema_windows.SistemaWindows(lambda: config)
    p = Programa("notepad.exe", [], "", "notepad.exe", "")
    antes = {j.hwnd for j in sistema_windows.janelas.listar(processos.pids_do_programa(p))}
    real.abrir(p, Retangulo(0, 0, 10, 10))
    hwnd = None
    fim = time.time() + 10
    while hwnd is None and time.time() < fim:
        hwnd = real.encontrar_janela(p, antes)
        time.sleep(0.2)
    assert hwnd
    try:
        destino = Retangulo(120, 80, 640, 480)
        real.posicionar(hwnd, destino, sem_bordas=True, no_topo=False)
        r = real.info_janela(hwnd).retangulo
        assert abs(r.x - 120) <= 2 and abs(r.largura - 640) <= 2
        assert real.pertence(hwnd, p)
    finally:
        real.fechar(hwnd, p, forcar=True)
    fim = time.time() + 5
    while real.info_janela(hwnd) and time.time() < fim:
        time.sleep(0.2)
    assert real.info_janela(hwnd) is None


def test_ambiente_limpo_para_programas_filhos():
    env = {
        "PATH": r"C:\Temp\_MEI12345;C:\Windows;C:\Python",
        "_MEIPASS2": "x",
        "_PYI_APPLICATION_HOME_DIR": "y",
        "QT_PLUGIN_PATH": "z",
        "QML2_IMPORT_PATH": "q",
        "USERNAME": "torre",
    }
    limpo = processos.ambiente_limpo(env, r"C:\Temp\_MEI12345")
    assert limpo["PATH"] == r"C:\Windows;C:\Python"
    assert limpo["USERNAME"] == "torre"
    assert limpo["PYINSTALLER_RESET_ENVIRONMENT"] == "1"
    assert not any(k in limpo for k in ("_MEIPASS2", "_PYI_APPLICATION_HOME_DIR", "QT_PLUGIN_PATH", "QML2_IMPORT_PATH"))


def test_encontrar_programa_prefere_janela_que_nao_e_console(sistema, monkeypatch):
    console = JanelaInfo(40, 5, "C:\\py\\python.exe", Retangulo(0, 0, 10, 10), False, "ConsoleWindowClass")
    real = JanelaInfo(41, 5, "Painel", Retangulo(0, 0, 10, 10), False, "TkTopLevel")
    monkeypatch.setattr(sistema_windows.janelas, "listar", lambda pids=None: [console, real])
    p = Programa("python.exe", [], "", "python.exe", "")
    assert sistema.encontrar_janela(p, set()) == 41
    monkeypatch.setattr(sistema_windows.janelas, "listar", lambda pids=None: [console])
    assert sistema.encontrar_janela(p, set()) == 40


def test_janelas_do_grupo(sistema, monkeypatch):
    monkeypatch.setattr(sistema_windows.janelas, "listar", lambda pids=None: [_janela(10, 6), _janela(11, 6)])
    assert sistema.janelas_do_grupo(Site("https://x.com", "x.com")) == {10, 11}


def test_processo_vivo(sistema):
    import os

    assert sistema.processo_vivo(os.getpid())
    assert not sistema.processo_vivo(0x7FFFFFF)
    assert not sistema.processo_vivo(None)


def test_encerrar_arvore_quando_processo_some_no_meio(monkeypatch):
    class Some:
        def __init__(self, pid):
            self.pid = pid

        def children(self, recursive=False):
            raise psutil.NoSuchProcess(self.pid)

        def kill(self):
            raise psutil.NoSuchProcess(self.pid)

    monkeypatch.setattr(processos.psutil, "Process", Some)
    processos.encerrar_arvore(123)  # não pode lançar


def test_midia_abre_como_site_com_sua_pagina(sistema, monkeypatch, tmp_path):
    from telatorre import midia
    from telatorre.modelo import Midia

    monkeypatch.setenv("TELATORRE_DADOS", str(tmp_path))
    pastas = []
    monkeypatch.setattr(sistema_windows.processos, "pids_do_perfil", lambda pasta, processos=None: pastas.append(pasta) or {6})
    chamado = {}

    def abrir_site(site, navegador, perfis, destino, extras=()):
        chamado.update(site=site, extras=tuple(extras))
        return 42

    monkeypatch.setattr(sistema_windows.processos, "abrir_site", abrir_site)
    v = Midia("video", r"C:\v\a.mp4")
    assert sistema.abrir(v, Retangulo(0, 0, 10, 10)) == 42
    assert chamado["site"].perfil == midia.perfil_midia(v)
    assert chamado["site"].url.startswith("file:///")
    assert (tmp_path / "midia" / f"{midia.perfil_midia(v)}.html").is_file()
    assert chamado["extras"] == midia.ARGUMENTOS_EDGE

    monkeypatch.setattr(sistema_windows.janelas, "listar", lambda pids=None: [_janela(10, 6)])
    assert sistema.encontrar_janela(v, set()) == 10
    assert pastas[-1].name == midia.perfil_midia(v)


# --- script Python (.py / .pyw) direto no campo Executável ---------------------------------------


def _python_falso(tmp_path, nome):
    exe = tmp_path / "Python313" / nome
    exe.parent.mkdir(parents=True, exist_ok=True)
    exe.write_text("")
    return exe


def test_script_py_roda_com_o_python_na_pasta_do_script(tmp_path, monkeypatch):
    script = tmp_path / "volks" / "automacao.py"
    script.parent.mkdir()
    script.write_text("")
    python = _python_falso(tmp_path, "python.exe")
    monkeypatch.setattr(processos.shutil, "which", lambda nome, path=None: str(python) if nome == "python" else None)
    args, pasta = processos.comando_programa(Programa(str(script), ["--tela", "2"], "", "", ""))
    assert args == [str(python), str(script), "--tela", "2"]
    assert pasta == str(script.parent)


def test_script_pyw_usa_o_pythonw_e_respeita_a_pasta_informada(tmp_path, monkeypatch):
    script = tmp_path / "painel.pyw"
    script.write_text("")
    pythonw = _python_falso(tmp_path, "pythonw.exe")
    monkeypatch.setattr(processos.shutil, "which", lambda nome, path=None: str(pythonw) if nome == "pythonw" else None)
    args, pasta = processos.comando_programa(Programa(str(script), [], str(tmp_path), "", ""))
    assert args[0] == str(pythonw)
    assert pasta == str(tmp_path)


def test_script_prefere_o_venv_do_proprio_projeto(tmp_path, monkeypatch):
    script = tmp_path / "projeto" / "src" / "automacao.py"
    script.parent.mkdir(parents=True)
    script.write_text("")
    venv = tmp_path / "projeto" / ".venv" / "Scripts" / "python.exe"
    venv.parent.mkdir(parents=True)
    venv.write_text("")
    monkeypatch.setattr(processos.shutil, "which", lambda nome, path=None: r"C:\Python313\python.exe")
    assert processos.comando_programa(Programa(str(script), [], "", "", ""))[0][0] == str(venv)


def test_script_ignora_o_atalho_da_loja_e_usa_o_py(tmp_path, monkeypatch):
    script = tmp_path / "automacao.py"
    script.write_text("")
    loja = r"C:\Users\torre\AppData\Local\Microsoft\WindowsApps\python.exe"
    achados = {"python": loja, "py": r"C:\Windows\py.exe"}
    monkeypatch.setattr(processos.shutil, "which", lambda nome, path=None: achados.get(nome))
    assert processos.comando_programa(Programa(str(script), [], "", "", ""))[0][0] == r"C:\Windows\py.exe"


def test_script_sem_python_instalado_explica(tmp_path, monkeypatch):
    script = tmp_path / "automacao.py"
    script.write_text("")
    monkeypatch.setattr(processos.shutil, "which", lambda nome, path=None: None)
    with pytest.raises(OSError, match="Python não encontrado"):
        processos.abrir_programa(Programa(str(script), [], "", "", ""))


def test_script_que_nao_existe():
    with pytest.raises(OSError, match="Script não encontrado"):
        processos.abrir_programa(Programa(r"C:\nao\existe\automacao.py", [], "", "automacao.py", ""))


def test_pids_de_script_casam_pela_linha_de_comando():
    script = r"C:\Volks\automacao.py"
    lista = [
        ProcFalso(1, "python.exe", [r"C:\Python313\python.exe", r"c:/volks/AUTOMACAO.py"]),
        ProcFalso(2, "python.exe", [r"C:\Python313\python.exe", r"C:\outro\painel.py"]),
        ProcFalso(3, "py.exe", [r"C:\Windows\py.exe", script]),
        ProcFalso(4, "notepad.exe", ["notepad.exe", script]),
        ProcFalso(5, "pythonw.exe", [], negar=True),
    ]
    # o nome de processo "automacao.py" (sugerido pela versão antiga) não atrapalha
    p = Programa(script, [], "", "automacao.py", "")
    assert processos.pids_do_programa(p, lista) == {1, 3}
