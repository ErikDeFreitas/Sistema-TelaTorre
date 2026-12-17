"""Pastas de dados do TelaTorre."""

import os
import sys
from pathlib import Path


def pasta_dados() -> Path:
    if os.environ.get("TELATORRE_DADOS"):
        pasta = Path(os.environ["TELATORRE_DADOS"])
    elif getattr(sys, "frozen", False):
        pasta = Path(sys.executable).resolve().parent / "dados"
    else:
        pasta = Path(__file__).resolve().parent.parent / "dados-dev"
    pasta.mkdir(parents=True, exist_ok=True)
    return pasta


def caminho_config() -> Path:
    return pasta_dados() / "config.json"


def caminho_estado() -> Path:
    return pasta_dados() / "estado.json"


def pasta_perfis() -> Path:
    pasta = pasta_dados() / "perfis"
    pasta.mkdir(parents=True, exist_ok=True)
    return pasta


def pasta_midia() -> Path:
    """Páginas locais que mostram as imagens e os vídeos das zonas."""
    return pasta_dados() / "midia"


def pasta_logs() -> Path:
    pasta = pasta_dados() / "logs"
    pasta.mkdir(parents=True, exist_ok=True)
    return pasta
