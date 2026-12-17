"""Modelo da configuração do TelaTorre e leitura/gravação em JSON."""

from __future__ import annotations

import json
import logging
import os
import re
from dataclasses import asdict, dataclass, field, fields
from datetime import datetime
from pathlib import Path
from urllib.parse import urlparse

log = logging.getLogger("telatorre.modelo")

NAVEGADOR_PADRAO = r"C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe"
VERSAO_CONFIG = 1


@dataclass(frozen=True)
class Retangulo:
    x: int
    y: int
    largura: int
    altura: int


@dataclass
class Site:
    url: str
    perfil: str


@dataclass
class Programa:
    executavel: str
    argumentos: list[str]
    pasta: str
    processo: str
    titulo_contem: str


@dataclass
class Midia:
    """Imagem ou vídeo do disco ou da rede, mostrado numa janela do Edge (veja telatorre/midia.py)."""

    tipo: str  # "imagem" ou "video"
    arquivo: str
    ajuste: str = "encaixar"  # "encaixar" mostra inteiro; "preencher" ocupa tudo e corta as sobras
    repetir: bool = True
    controles: bool = True
    som: bool = False


Conteudo = Site | Programa | Midia | None


@dataclass
class Zona:
    id: str
    nome: str
    paineis: list[int]
    conteudo: Conteudo = None
    sem_bordas: bool = True
    no_topo: bool = False


@dataclass
class Layout:
    nome: str
    zonas: list[Zona]


@dataclass
class MonitorParede:
    retangulo: Retangulo
    linhas: int
    colunas: int
    numeros: list[int]


@dataclass
class Ajustes:
    intervalo_vigia_s: int = 5
    tempo_travada_s: int = 60
    recuo_s: int = 120
    manutencao_min: int = 15
    timeout_abertura_s: int = 60
    caminho_navegador: str = NAVEGADOR_PADRAO
    atualizar_automatico: bool = True
    intervalo_atualizacao_h: int = 6


@dataclass
class Config:
    parede: list[MonitorParede]
    layouts: list[Layout]
    layout_ativo: str | None
    ajustes: Ajustes = field(default_factory=Ajustes)
    senha_hash: str | None = None
    versao: int = VERSAO_CONFIG

    def layout(self, nome: str | None) -> Layout | None:
        return next((l for l in self.layouts if l.nome == nome), None)


def perfil_padrao(url: str) -> str:
    dominio = urlparse(url).netloc.lower()
    if dominio.startswith("www."):
        dominio = dominio[4:]
    dominio = re.sub(r"[^a-z0-9.-]", "_", dominio)
    return dominio or "site"


def chave_conteudo(c: Conteudo) -> tuple | None:
    if isinstance(c, Site):
        return ("site", c.url, c.perfil)
    if isinstance(c, Programa):
        return ("programa", c.executavel, tuple(c.argumentos))
    if isinstance(c, Midia):
        return ("midia", c.tipo, c.arquivo, c.ajuste, c.repetir, c.controles, c.som)
    return None


def grupo_janelas(c: Site | Programa | Midia) -> tuple:
    """Conteúdos do mesmo grupo têm janelas que o Windows não distingue pelo processo."""
    if isinstance(c, Midia):
        from telatorre.midia import perfil_midia

        return ("perfil", perfil_midia(c))
    if isinstance(c, Site):
        return ("perfil", c.perfil.lower())
    return ("processo", (c.processo or Path(c.executavel).name).lower())


# ---------- JSON ----------

def _filtrar(cls, dados: dict) -> dict:
    nomes = {f.name for f in fields(cls)}
    return {k: v for k, v in dados.items() if k in nomes}


def _conteudo_para_dict(c: Conteudo) -> dict | None:
    if isinstance(c, Site):
        return {"tipo": "site", **asdict(c)}
    if isinstance(c, Programa):
        return {"tipo": "programa", **asdict(c)}
    if isinstance(c, Midia):
        dados = asdict(c)
        return {"tipo": "midia", "midia": dados.pop("tipo"), **dados}
    return None


def _conteudo_de_dict(d: dict | None) -> Conteudo:
    if not d:
        return None
    if d.get("tipo") == "site":
        return Site(**_filtrar(Site, d))
    if d.get("tipo") == "programa":
        return Programa(**_filtrar(Programa, d))
    if d.get("tipo") == "midia":
        return Midia(**{**_filtrar(Midia, d), "tipo": d.get("midia", "imagem")})
    return None


def config_para_dict(config: Config) -> dict:
    return {
        "versao": config.versao,
        "layout_ativo": config.layout_ativo,
        "senha_hash": config.senha_hash,
        "ajustes": asdict(config.ajustes),
        "parede": [
            {**asdict(m), "retangulo": asdict(m.retangulo)} for m in config.parede
        ],
        "layouts": [
            {
                "nome": l.nome,
                "zonas": [
                    {
                        "id": z.id,
                        "nome": z.nome,
                        "paineis": list(z.paineis),
                        "conteudo": _conteudo_para_dict(z.conteudo),
                        "sem_bordas": z.sem_bordas,
                        "no_topo": z.no_topo,
                    }
                    for z in l.zonas
                ],
            }
            for l in config.layouts
        ],
    }


def config_de_dict(d: dict) -> Config:
    parede = [
        MonitorParede(
            retangulo=Retangulo(**m["retangulo"]),
            linhas=m.get("linhas", 2),
            colunas=m.get("colunas", 2),
            numeros=list(m.get("numeros", [])),
        )
        for m in d.get("parede", [])
    ]
    layouts = [
        Layout(
            nome=l["nome"],
            zonas=[
                Zona(
                    id=z["id"],
                    nome=z.get("nome", ""),
                    paineis=list(z.get("paineis", [])),
                    conteudo=_conteudo_de_dict(z.get("conteudo")),
                    sem_bordas=z.get("sem_bordas", True),
                    no_topo=z.get("no_topo", False),
                )
                for z in l.get("zonas", [])
            ],
        )
        for l in d.get("layouts", [])
    ]
    return Config(
        parede=parede,
        layouts=layouts,
        layout_ativo=d.get("layout_ativo"),
        ajustes=Ajustes(**_filtrar(Ajustes, d.get("ajustes", {}))),
        senha_hash=d.get("senha_hash"),
        versao=d.get("versao", VERSAO_CONFIG),
    )


def carregar_config(caminho: Path) -> Config | None:
    if not caminho.exists():
        return None
    try:
        dados = json.loads(caminho.read_text(encoding="utf-8"))
        if not isinstance(dados, dict):
            raise ValueError("o arquivo não contém um objeto JSON")
        return config_de_dict(dados)
    except (ValueError, KeyError, TypeError, AttributeError, OSError) as erro:
        carimbo = datetime.now().strftime("%Y%m%d-%H%M%S")
        destino = caminho.with_name(f"{caminho.name}.corrompido-{carimbo}")
        try:
            os.replace(caminho, destino)
            log.error("Configuração corrompida (%s); guardada em %s", erro, destino.name)
        except OSError as erro_renomear:
            log.error("Configuração ilegível (%s) e não deu para guardá-la (%s)", erro, erro_renomear)
        return None


def salvar_config(config: Config, caminho: Path) -> None:
    caminho.parent.mkdir(parents=True, exist_ok=True)
    temporario = caminho.with_name(caminho.name + ".tmp")
    temporario.write_text(
        json.dumps(config_para_dict(config), ensure_ascii=False, indent=2), encoding="utf-8"
    )
    os.replace(temporario, caminho)
