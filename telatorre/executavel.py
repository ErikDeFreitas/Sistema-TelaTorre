"""Entrada do TelaTorre.exe (PyInstaller)."""

import sys

from telatorre.app import main

if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
