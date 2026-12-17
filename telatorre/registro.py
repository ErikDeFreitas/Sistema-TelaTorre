"""Log em arquivo com rotação diária (guarda 7 dias)."""

import logging
from logging.handlers import TimedRotatingFileHandler
from pathlib import Path

_raiz = logging.getLogger("telatorre")


def configurar_log(pasta: Path) -> None:
    pasta.mkdir(parents=True, exist_ok=True)
    remover_log()
    handler = TimedRotatingFileHandler(pasta / "telatorre.log", when="midnight", backupCount=7, encoding="utf-8")
    handler.setFormatter(logging.Formatter("%(asctime)s %(levelname)s %(name)s: %(message)s"))
    _raiz.addHandler(handler)
    _raiz.setLevel(logging.INFO)


def remover_log() -> None:
    for handler in list(_raiz.handlers):
        _raiz.removeHandler(handler)
        handler.close()
