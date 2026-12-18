"""Abrir sites e programas e descobrir os processos de cada conteúdo."""

from __future__ import annotations

import os
import shutil
import subprocess
import sys
from pathlib import Path
from typing import Iterable

import psutil

from telatorre.modelo import Programa, Retangulo, Site

NAVEGADORES = {"msedge.exe", "chrome.exe"}


def argumentos_site(site: Site, navegador: str, pasta_perfis: Path, destino: Retangulo,
                    extras: Iterable[str] = ()) -> list[str]:
    return [
        navegador,
        f"--app={site.url}",
        f"--user-data-dir={pasta_perfis / site.perfil}",
        "--no-first-run",
        "--no-default-browser-check",
        "--new-window",
        f"--window-position={destino.x},{destino.y}",
        f"--window-size={destino.largura},{destino.altura}",
        *extras,
    ]


PREFIXOS_REMOVIDOS = ("_MEI", "_PYI", "QT_", "QML", "PYINSTALLER")


def ambiente_limpo(env: dict[str, str], pasta_mei: str | None) -> dict[str, str]:
    """Ambiente para os programas abertos, sem as variáveis do PyInstaller/Qt do próprio TelaTorre."""
    limpo = {k: v for k, v in env.items() if not k.upper().startswith(PREFIXOS_REMOVIDOS)}
    if pasta_mei:
        mei = _normalizar(pasta_mei)
        partes = [p for p in env.get("PATH", "").split(";") if p and not _normalizar(p).startswith(mei)]
        limpo["PATH"] = ";".join(partes)
    limpo["PYINSTALLER_RESET_ENVIRONMENT"] = "1"
    return limpo


def _popen(args: list[str], pasta: str | None, o_que: str) -> int:
    try:
        processo = subprocess.Popen(
            args,
            cwd=pasta or None,
            creationflags=subprocess.CREATE_NEW_PROCESS_GROUP,
            close_fds=True,
            env=ambiente_limpo(dict(os.environ), getattr(sys, "_MEIPASS", None)),
        )
        return processo.pid
    except FileNotFoundError as erro:
        raise OSError(f"{o_que} não encontrado: {args[0]}") from erro
    except NotADirectoryError as erro:
        raise OSError(f"Pasta de trabalho não encontrada: {pasta}") from erro


def abrir_site(site: Site, navegador: str, pasta_perfis: Path, destino: Retangulo,
               extras: Iterable[str] = ()) -> int:
    return _popen(argumentos_site(site, navegador, pasta_perfis, destino, extras), None, "Navegador")


EXTENSOES_PYTHON = (".py", ".pyw")
PASTAS_VENV = (".venv", "venv", "env")


def e_script_python(caminho: str) -> bool:
    return caminho.strip().strip('"').lower().endswith(EXTENSOES_PYTHON)


def interpretador_python(script: Path) -> str:
    """O Python que roda o script, como o duplo clique faria: .pyw sem a janela preta do console.

    Procura primeiro o venv do próprio projeto (na pasta do script ou até duas acima), depois o Python do
    PATH (menos o atalho da Microsoft Store, que só abre a loja) e por fim o inicializador py do Windows.
    """
    janela = script.suffix.lower() == ".pyw"
    nome = "pythonw" if janela else "python"
    for pasta in [script.parent, *list(script.parent.parents)[:2]]:
        for venv in PASTAS_VENV:
            candidato = pasta / venv / "Scripts" / f"{nome}.exe"
            if candidato.is_file():
                return str(candidato)
    caminho = ambiente_limpo(dict(os.environ), getattr(sys, "_MEIPASS", None)).get("PATH")
    achado = shutil.which(nome, path=caminho)
    if achado and "\\windowsapps\\" not in achado.lower():
        return achado
    lancador = shutil.which("pyw" if janela else "py", path=caminho)
    if lancador:
        return lancador
    raise OSError(f"Python não encontrado para rodar {script.name}: instale o Python ou informe o python.exe")


def comando_programa(p: Programa) -> tuple[list[str], str]:
    """Linha de comando e pasta de trabalho do programa; um .py/.pyw roda com o Python, na pasta do script."""
    if not e_script_python(p.executavel):
        return [p.executavel, *p.argumentos], p.pasta
    script = Path(p.executavel.strip().strip('"'))
    if not script.is_file():
        raise OSError(f"Script não encontrado: {script}")
    return [interpretador_python(script), str(script), *p.argumentos], p.pasta or str(script.parent)


def abrir_programa(p: Programa) -> int:
    if p.pasta and not Path(p.pasta).is_dir():
        raise OSError(f"Pasta de trabalho não encontrada: {p.pasta}")
    args, pasta = comando_programa(p)
    return _popen(args, pasta, "Programa")


def _normalizar(caminho: str) -> str:
    return caminho.strip().strip('"').replace("/", "\\").rstrip("\\").lower()


def _todos(processos: Iterable | None) -> Iterable:
    return psutil.process_iter() if processos is None else processos


def pids_do_perfil(pasta_perfil: Path, processos: Iterable | None = None) -> set[int]:
    alvo = "--user-data-dir=" + _normalizar(str(pasta_perfil))
    pids = set()
    for proc in _todos(processos):
        try:
            if proc.name().lower() not in NAVEGADORES:
                continue
            for arg in proc.cmdline():
                if arg.lower().startswith("--user-data-dir=") and "--user-data-dir=" + _normalizar(arg[16:]) == alvo:
                    pids.add(proc.pid)
                    break
        except (psutil.Error, OSError):
            continue
    return pids


def pids_do_programa(p: Programa, processos: Iterable | None = None) -> set[int]:
    if e_script_python(p.executavel):
        return _pids_do_script(p.executavel, processos)
    nome = (p.processo or Path(p.executavel).name).lower()
    pids = set()
    for proc in _todos(processos):
        try:
            if proc.name().lower() == nome:
                pids.add(proc.pid)
        except (psutil.Error, OSError):
            continue
    return pids


def _pids_do_script(script: str, processos: Iterable | None) -> set[int]:
    """Processos do Python (python, pythonw, py, pyw) que estão rodando exatamente este script."""
    alvo = _normalizar(script)
    pids = set()
    for proc in _todos(processos):
        try:
            if not proc.name().lower().startswith("py"):
                continue
            if any(_normalizar(arg) == alvo for arg in proc.cmdline()[1:]):
                pids.add(proc.pid)
        except (psutil.Error, OSError):
            continue
    return pids


def processo_vivo(pid: int | None) -> bool:
    if not pid:
        return False
    try:
        return psutil.Process(pid).status() != psutil.STATUS_ZOMBIE
    except (psutil.Error, OSError, ValueError, OverflowError):
        return False


def encerrar_arvore(pid: int) -> None:
    try:
        raiz = psutil.Process(pid)
    except psutil.NoSuchProcess:
        return
    try:
        filhos = raiz.children(recursive=True)
    except psutil.Error:
        filhos = []
    for filho in filhos:
        try:
            filho.kill()
        except psutil.Error:
            pass
    try:
        raiz.kill()
    except psutil.Error:
        pass
