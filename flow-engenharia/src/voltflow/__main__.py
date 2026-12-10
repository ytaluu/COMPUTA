"""Ponto de entrada para `python -m voltflow`."""

from __future__ import annotations

import sys

from voltflow.cli import main

if __name__ == "__main__":
    raise SystemExit(main(sys.argv[1:]))
