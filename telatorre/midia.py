"""Imagem e vídeo numa zona: o TelaTorre grava uma página local e a abre no Edge, como um site.

Cada mídia tem seu próprio perfil do Edge, para o vigia achar a janela dela pelo processo, e a página
vive em dados/midia/<perfil>.html. O player é o do próprio Edge (play/pause, barra de tempo, volume).
"""

from __future__ import annotations

import hashlib
import html
from pathlib import Path, PureWindowsPath

from telatorre.modelo import Midia, Site

EXTENSOES = {
    "imagem": {".jpg", ".jpeg", ".png", ".gif", ".webp", ".bmp"},
    "video": {".mp4", ".webm", ".m4v"},
}
# autoplay-policy: o vídeo com som toca sozinho, sem ninguém clicar na página.
# disable-sync: num perfil novo o Edge entra com a conta do Windows e abre, por cima do vídeo, o aviso
# "Agora estamos sincronizando seus dados"; a mídia não precisa de conta nenhuma.
ARGUMENTOS_EDGE = ("--autoplay-policy=no-user-gesture-required", "--disable-sync")
ESPERA_NOVA_TENTATIVA_MS = 30_000


def formato_ok(m: Midia) -> bool:
    return PureWindowsPath(m.arquivo).suffix.lower() in EXTENSOES.get(m.tipo, set())


def perfil_midia(m: Midia) -> str:
    chave = "|".join(map(str, (m.tipo, m.arquivo.strip().lower())))
    return "midia-" + hashlib.sha1(chave.encode("utf-8")).hexdigest()[:12]


def _uri(arquivo: str) -> str:
    caminho = PureWindowsPath(arquivo.strip().strip('"'))
    return caminho.as_uri() if caminho.is_absolute() else ""


def pagina_html(m: Midia) -> str:
    ajuste = "cover" if m.ajuste == "preencher" else "contain"
    src = html.escape(_uri(m.arquivo), quote=True)
    nome = html.escape(m.arquivo)
    if m.tipo == "video":
        opcoes = ["autoplay", "playsinline"]
        opcoes += ["loop"] if m.repetir else []
        opcoes += ["controls"] if m.controles else []
        opcoes += [] if m.som else ["muted"]
        midia_tag = f'<video id="m" src="{src}" {" ".join(opcoes)}></video>'
    else:
        midia_tag = f'<img id="m" src="{src}" alt="">'
    return f"""<!DOCTYPE html>
<html lang="pt-BR">
<head>
<meta charset="utf-8">
<title>TelaTorre – {nome}</title>
<style>
  html, body {{ margin: 0; height: 100%; background: #000; overflow: hidden; }}
  #m {{ width: 100vw; height: 100vh; object-fit: {ajuste}; display: block; }}
  #erro {{ display: none; position: fixed; inset: 0; align-items: center; justify-content: center;
           color: #F9FAFB; font: 600 22px "Segoe UI", sans-serif; text-align: center; padding: 32px; }}
</style>
</head>
<body>
{midia_tag}
<div id="erro">Arquivo não encontrado ou formato não suportado:<br>{nome}<br><br>
O TelaTorre tenta de novo a cada {ESPERA_NOVA_TENTATIVA_MS // 1000} segundos.</div>
<script>
  const m = document.getElementById("m");
  m.addEventListener("error", () => {{
    m.style.display = "none";
    document.getElementById("erro").style.display = "flex";
    setTimeout(() => location.reload(), {ESPERA_NOVA_TENTATIVA_MS});
  }});
</script>
</body>
</html>
"""


def site_da_midia(m: Midia, pasta_paginas: Path) -> Site:
    """Grava a página da mídia e devolve o "site" que a abre."""
    perfil = perfil_midia(m)
    pasta_paginas.mkdir(parents=True, exist_ok=True)
    pagina = pasta_paginas / f"{perfil}.html"
    pagina.write_text(pagina_html(m), encoding="utf-8")
    return Site(pagina.as_uri(), perfil)
