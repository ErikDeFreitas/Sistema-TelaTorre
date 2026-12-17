"""Estado das zonas: qual janela cada zona tomou (só o hwnd vai para o disco)."""

from __future__ import annotations

import json
import os
from dataclasses import dataclass, field
from pathlib import Path


@dataclass
class EstadoZona:
    hwnd: int | None = None
    abriu_em: float | None = None
    visto_em: float | None = None
    travada_desde: float | None = None
    falhas: int = 0
    proxima_tentativa: float = 0.0
    recuo_ate: float = 0.0
    erro: str | None = None
    pid_aberto: int | None = None          # processo que o TelaTorre abriu e ainda não mostrou janela
    antes: set[int] = field(default_factory=set)  # janelas do mesmo grupo que já existiam ao abrir


def carregar_estado(caminho: Path) -> dict[str, EstadoZona]:
    try:
        dados = json.loads(caminho.read_text(encoding="utf-8"))
        return {
            zona: EstadoZona(hwnd=int(valores["hwnd"]))
            for zona, valores in dados.get("zonas", {}).items()
            if valores.get("hwnd")
        }
    except (OSError, ValueError, KeyError, TypeError, AttributeError):
        return {}


def salvar_estado(estado: dict[str, EstadoZona], caminho: Path) -> None:
    dados = {
        "versao": 1,
        "zonas": {zona: {"hwnd": e.hwnd} for zona, e in estado.items() if e.hwnd},
    }
    caminho.parent.mkdir(parents=True, exist_ok=True)
    temporario = caminho.with_name(caminho.name + ".tmp")
    temporario.write_text(json.dumps(dados), encoding="utf-8")
    os.replace(temporario, caminho)
