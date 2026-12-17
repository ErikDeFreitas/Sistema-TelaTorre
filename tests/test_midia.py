"""Imagem e vídeo: guardados na configuração e mostrados por uma página local no Edge."""

from pathlib import Path

from telatorre import midia, processos
from telatorre.modelo import Midia, Retangulo, Site, chave_conteudo, grupo_janelas


def test_video_padrao_toca_sem_parar_com_controles_e_sem_som():
    v = Midia("video", r"C:\videos\abertura.mp4")
    assert (v.ajuste, v.repetir, v.controles, v.som) == ("encaixar", True, True, False)


def test_pagina_do_video_tem_as_opcoes_escolhidas():
    html = midia.pagina_html(Midia("video", r"C:\videos\abertura.mp4"))
    assert "<video" in html and "autoplay" in html and "loop" in html and "controls" in html and "muted" in html
    assert "file:///C:/videos/abertura.mp4" in html
    assert "object-fit: contain" in html

    html = midia.pagina_html(Midia("video", r"C:\v.mp4", ajuste="preencher", repetir=False, controles=False, som=True))
    tag = html[html.index("<video"):html.index(">", html.index("<video"))]
    assert "loop" not in tag and "controls" not in tag and "muted" not in tag
    assert "object-fit: cover" in html


def test_pagina_da_imagem():
    html = midia.pagina_html(Midia("imagem", r"\\servidor\fotos\mapa <1>.png", ajuste="preencher"))
    assert "<img" in html and "<video" not in html
    assert "file://servidor/fotos/mapa%20%3C1%3E.png" in html
    assert "mapa <1>.png" not in html  # o nome aparece só escapado, na mensagem de erro
    assert "object-fit: cover" in html


def test_pagina_avisa_quando_o_arquivo_falta_e_tenta_de_novo():
    html = midia.pagina_html(Midia("video", r"C:\videos\sumiu.mp4"))
    assert "Arquivo não encontrado" in html
    assert "location.reload" in html


def test_cada_midia_tem_seu_perfil_e_mudar_opcao_reabre():
    a = Midia("video", r"C:\v\a.mp4")
    b = Midia("video", r"C:\v\b.mp4")
    assert midia.perfil_midia(a) == midia.perfil_midia(Midia("video", r"C:\v\a.mp4"))
    assert midia.perfil_midia(a) != midia.perfil_midia(b)
    assert midia.perfil_midia(a).startswith("midia-")
    assert grupo_janelas(a) == ("perfil", midia.perfil_midia(a))
    assert chave_conteudo(a) != chave_conteudo(Midia("video", r"C:\v\a.mp4", som=True))


def test_site_da_midia_grava_a_pagina(tmp_path):
    m = Midia("imagem", r"C:\fotos\mapa.png")
    site = midia.site_da_midia(m, tmp_path)
    pagina = tmp_path / f"{midia.perfil_midia(m)}.html"
    assert isinstance(site, Site)
    assert site.perfil == midia.perfil_midia(m)
    assert site.url == pagina.as_uri()
    assert pagina.read_text(encoding="utf-8") == midia.pagina_html(m)


def test_argumentos_da_midia_deixam_tocar_sozinho():
    site = Site("file:///C:/x.html", "midia-1")
    args = processos.argumentos_site(site, "msedge.exe", Path(r"C:\p"), Retangulo(0, 0, 10, 10),
                                     extras=midia.ARGUMENTOS_EDGE)
    assert "--autoplay-policy=no-user-gesture-required" in args
    assert "--disable-sync" in args  # sem o aviso de sincronização da conta por cima do vídeo
    assert args[1] == "--app=file:///C:/x.html"


def test_formato_suportado():
    assert midia.formato_ok(Midia("video", r"C:\a.MP4"))
    assert midia.formato_ok(Midia("imagem", r"C:\a.jpeg"))
    assert not midia.formato_ok(Midia("video", r"C:\a.mov"))
    assert not midia.formato_ok(Midia("imagem", r"C:\a.mp4"))
