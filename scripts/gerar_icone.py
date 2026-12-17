"""Gera telatorre/recursos/telatorre.ico: a parede de 8 painéis com um mosaico no meio.

Uso, na pasta do projeto:  .venv\\Scripts\\python scripts\\gerar_icone.py
"""

from __future__ import annotations

import struct
import sys
from pathlib import Path

from PySide6.QtCore import QBuffer, QByteArray, QIODevice, QRectF, Qt
from PySide6.QtGui import QColor, QGuiApplication, QImage, QPainter

TAMANHOS = [16, 24, 32, 48, 64, 128, 256]
DESTINO = Path(__file__).resolve().parent.parent / "telatorre" / "recursos" / "telatorre.ico"


def desenhar(tamanho: int) -> QImage:
    img = QImage(tamanho, tamanho, QImage.Format.Format_ARGB32)
    img.fill(Qt.GlobalColor.transparent)
    p = QPainter(img)
    p.setRenderHint(QPainter.RenderHint.Antialiasing)
    p.setPen(Qt.PenStyle.NoPen)
    s = tamanho / 256
    # moldura escura da parede
    p.setBrush(QColor("#111827"))
    p.drawRoundedRect(QRectF(8 * s, 40 * s, 240 * s, 176 * s), 28 * s, 28 * s)
    vao = max(1.0, 8 * s)
    x0, y0, largura, altura = 24 * s, 56 * s, 208 * s, 144 * s
    col = (largura - 3 * vao) / 4
    lin = (altura - vao) / 2
    raio = 8 * s

    def painel(c0: int, l0: int, c1: int, l1: int, cor: str) -> None:
        x = x0 + c0 * (col + vao)
        y = y0 + l0 * (lin + vao)
        w = (c1 - c0 + 1) * col + (c1 - c0) * vao
        h = (l1 - l0 + 1) * lin + (l1 - l0) * vao
        p.setBrush(QColor(cor))
        p.drawRoundedRect(QRectF(x, y, w, h), raio, raio)

    for l in range(2):
        painel(0, l, 0, l, "#93C5FD")
        painel(3, l, 3, l, "#93C5FD")
    painel(1, 0, 2, 1, "#2563EB")  # o mosaico dos painéis 2, 3, 6 e 7
    p.end()
    return img


def png(img: QImage) -> bytes:
    dados = QByteArray()
    buffer = QBuffer(dados)
    buffer.open(QIODevice.OpenModeFlag.WriteOnly)
    img.save(buffer, "PNG")
    return bytes(dados)


def gravar_ico(imagens: list[tuple[int, bytes]], destino: Path) -> None:
    cabecalho = struct.pack("<HHH", 0, 1, len(imagens))
    deslocamento = 6 + 16 * len(imagens)
    entradas, corpo = b"", b""
    for tamanho, dados in imagens:
        lado = 0 if tamanho >= 256 else tamanho
        entradas += struct.pack("<BBBBHHII", lado, lado, 0, 0, 1, 32, len(dados), deslocamento + len(corpo))
        corpo += dados
    destino.parent.mkdir(parents=True, exist_ok=True)
    destino.write_bytes(cabecalho + entradas + corpo)


def main() -> None:
    app = QGuiApplication.instance() or QGuiApplication(sys.argv)
    gravar_ico([(t, png(desenhar(t))) for t in TAMANHOS], DESTINO)
    desenhar(256).save(str(DESTINO.with_suffix(".png")))
    del app
    print(f"Pronto: {DESTINO}")


if __name__ == "__main__":
    main()
